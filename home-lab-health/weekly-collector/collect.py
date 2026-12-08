#!/usr/bin/env python3
"""Weekly read-only health collector for a small home lab.

It only reads: it never fixes, restarts or uploads anything. Output is a
report.json plus a short summary.txt that an agent (or you) can review.

What it checks
  local   uptime, load, memory, disk usage per mount, failed systemd units,
          reboot-required flag, upgradable package count (no apt refresh)
  config  optional extra checks read from a LOCAL, gitignored JSON file:
          ping targets, TCP ports, TLS certificate expiry, backup folder age,
          and other machines to run the same local checks on over SSH

The config file is never committed. Copy collector.local.example.json to
collector.local.json (or point HOMELAB_WEEKLY_CONFIG at your own file) and
fill in your own hosts there. With no config only the local checks run.

Usage: collect.py [--mode full|test] [--config PATH]
       test mode skips the SSH nodes so it is fast and fully local.
"""
import argparse, datetime, glob, json, os, shutil, socket, ssl, subprocess, sys, time

VERSION = "2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_ROOT = os.environ.get("HOMELAB_WEEKLY_OUT", "/var/lib/homelab-weekly")

ap = argparse.ArgumentParser()
ap.add_argument("--mode", default="full", choices=["full", "test"])
ap.add_argument("--config", default=os.environ.get("HOMELAB_WEEKLY_CONFIG", os.path.join(HERE, "collector.local.json")))
A = ap.parse_args()

CFG = {}
if os.path.exists(A.config):
    CFG = json.load(open(A.config))

RUN = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
OUT = os.path.join(OUT_ROOT, "reports", RUN)
os.makedirs(OUT, mode=0o700, exist_ok=True)
os.umask(0o077)


def sh(cmd, timeout=30):
    try:
        r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=timeout, errors="replace")
        return r.stdout.strip(), r.returncode
    except subprocess.TimeoutExpired:
        return "__TIMEOUT__", 124
    except Exception as e:  # report, never raise
        return "__ERR__ %s" % e, 125


def atomic(path, text):
    tmp = path + ".tmp"
    open(tmp, "w").write(text)
    os.replace(tmp, path)


# A snippet that gathers the local facts. It is run as-is on this machine and,
# piped to "python3 -", on any SSH node listed in the config.
NODE_PROBE = r'''
import json, os, re, shutil, socket, subprocess
def sh(c):
    try: return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e: return "__ERR__ %s" % e
m = dict(l.split(":", 1) for l in open("/proc/meminfo"))
kb = lambda k: int(m[k].split()[0]) // 1024
disks = {}
for line in sh("df -P -x tmpfs -x devtmpfs -x squashfs -x overlay | tail -n +2").splitlines():
    p = line.split()
    if len(p) >= 6: disks[p[5]] = int(p[4].rstrip("%"))
up = sh("apt list --upgradable 2>/dev/null | grep -c upgradable")
print(json.dumps({
    "host": socket.gethostname(),
    "uptime_d": round(float(open("/proc/uptime").read().split()[0]) / 86400, 1),
    "load": open("/proc/loadavg").read().split()[:3],
    "mem_avail_pct": round(100 * kb("MemAvailable") / max(kb("MemTotal"), 1)),
    "disk_used_pct": disks,
    "failed_units": [l.split()[0] for l in sh("systemctl --failed --no-legend --plain").splitlines() if l.strip()],
    "reboot_required": os.path.exists("/var/run/reboot-required"),
    "upgradable": int(up) if up.isdigit() else None,
}))
'''

R = {"version": VERSION, "run": RUN, "mode": A.mode, "config_loaded": bool(CFG), "checks": {}, "findings": []}


def find(level, msg):
    R["findings"].append({"level": level, "msg": msg})


def local_probe():
    o, _ = sh(["python3", "-c", NODE_PROBE], 60)
    try:
        return json.loads(o)
    except Exception:
        return {"error": o[-200:]}


def ssh_probe(target):
    opts = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=yes"]
    try:
        r = subprocess.run(["ssh"] + opts + [target, "python3 -"], input=NODE_PROBE, capture_output=True, text=True, timeout=90)
        return json.loads(r.stdout)
    except Exception as e:
        return {"error": str(e)[:200]}


def judge_node(name, d):
    if "error" in d:
        find("warn", "%s: probe failed (%s)" % (name, d["error"]))
        return
    for mount, pct in d.get("disk_used_pct", {}).items():
        if pct >= 90: find("warn", "%s: %s is %d%% full" % (name, mount, pct))
    if d.get("failed_units"): find("warn", "%s: failed units: %s" % (name, ", ".join(d["failed_units"])))
    if d.get("reboot_required"): find("info", "%s: reboot required" % name)
    if (d.get("mem_avail_pct") or 100) < 10: find("warn", "%s: low available memory" % name)
    if (d.get("upgradable") or 0) > 0: find("info", "%s: %s packages upgradable" % (name, d["upgradable"]))


def nodes():
    out = {"this-machine": local_probe()}
    judge_node("this-machine", out["this-machine"])
    if A.mode == "full":
        for t in CFG.get("ssh_nodes", []):
            out[t] = ssh_probe(t)
            judge_node(t, out[t])
    return out


def reach():
    out = {"ping": {}, "tcp": {}, "tls_days_left": {}}
    for h in CFG.get("ping", []):
        ok = sh("ping -c2 -W2 %s >/dev/null && echo y" % h, 10)[0] == "y"
        out["ping"][h] = ok
        if not ok: find("warn", "ping failed: %s" % h)
    for h, p in CFG.get("tcp", []):
        try:
            socket.create_connection((h, int(p)), timeout=5).close(); ok = True
        except Exception:
            ok = False
        out["tcp"]["%s:%s" % (h, p)] = ok
        if not ok: find("warn", "tcp closed: %s:%s" % (h, p))
    for h, p in CFG.get("tls", []):
        key = "%s:%s" % (h, p)
        try:
            ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
            with socket.create_connection((h, int(p)), timeout=6) as s, ctx.wrap_socket(s, server_hostname=h) as t:
                der = t.getpeercert(binary_form=True)
            pem = ssl.DER_cert_to_PEM_cert(der)
            end, _ = sh("echo '%s' | openssl x509 -noout -enddate" % pem, 10)
            exp = datetime.datetime.strptime(end.replace("notAfter=", ""), "%b %d %H:%M:%S %Y %Z")
            days = (exp - datetime.datetime.utcnow()).days
            out["tls_days_left"][key] = days
            if days < 21: find("warn", "certificate for %s expires in %d days" % (key, days))
        except Exception as e:
            out["tls_days_left"][key] = "error: %s" % str(e)[:80]
            find("warn", "tls check failed: %s" % key)
    return out


def backups():
    out = {}
    for b in CFG.get("backup_dirs", []):
        files = glob.glob(os.path.join(b["path"], b.get("pattern", "*")))
        if not files:
            out[b["path"]] = "no files"; find("warn", "no backups found in %s" % b["path"]); continue
        newest = max(files, key=os.path.getmtime)
        age_h = round((time.time() - os.path.getmtime(newest)) / 3600, 1)
        out[b["path"]] = {"newest": os.path.basename(newest), "age_h": age_h, "count": len(files)}
        if age_h > b.get("max_age_h", 48): find("warn", "newest backup in %s is %.0f h old" % (b["path"], age_h))
    return out


for name, fn in (("nodes", nodes), ("reach", reach), ("backups", backups)):
    atomic(os.path.join(OUT_ROOT, "status.json"), json.dumps({"state": "in_progress", "step": name, "run": RUN}))
    try:
        R[name] = fn()
    except Exception as e:
        R[name] = None; find("warn", "%s step crashed: %s" % (name, str(e)[:120]))

lines = ["homelab-weekly %s  mode=%s  config=%s" % (RUN, A.mode, "yes" if CFG else "none (local checks only)"), ""]
if not R["findings"]:
    lines.append("No findings.")
for f in R["findings"]:
    lines.append("[%s] %s" % (f["level"].upper(), f["msg"]))
atomic(os.path.join(OUT, "report.json"), json.dumps(R, indent=1))
atomic(os.path.join(OUT, "summary.txt"), "\n".join(lines) + "\n")
latest = os.path.join(OUT_ROOT, "latest")
try:
    if os.path.islink(latest): os.remove(latest)
    os.symlink(OUT, latest)
except OSError:
    pass
atomic(os.path.join(OUT_ROOT, "status.json"), json.dumps({"state": "complete", "run": RUN, "findings": len(R["findings"])}))
print("\n".join(lines))
