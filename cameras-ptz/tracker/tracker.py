#!/usr/bin/env python3
"""Pole PTZ car tracker.

HA drives it over MQTT (topics under pole_ptz_tracker/):
  enabled    (retained, ON/OFF)  kill switch mirror of input_boolean.pole_ptz_tracker_enabled
  mower_owns (retained, ON/OFF)  mirror of input_boolean.pole_ptz_mower_owns (mower watch has priority)
  active     (non-retained ON/OFF) ANPR automation asks for a tracking session
Tracker publishes: status (retained JSON), done (JSON, HA clears the active helper), availability (LWT).
Steering: ONVIF RelativeMove in TranslationSpaceFov from Frigate frigate/events boxes for camera pole_ptz, label car.
"""
import json, logging, os, sys, threading, time
import paho.mqtt.client as mqtt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptzcam import PTZCam, load_env

CFG = {
    "camera": "pole_ptz", "label": "car", "detect_w": 1280, "detect_h": 720,
    "deadband": 0.15,          # no move if box centre within this fraction of frame from centre (each axis)
    "gain": 1.0,               # FOV translation = gain * 2 * error
    "max_step": 0.8,           # clamp per move (FOV units, 1 = half-frame)
    "tilt_enabled": True,
    "settle_s": 0.8,           # ignore detections after a move
    "min_move_interval_s": 1.0,
    "initial_settle_s": 3.0,   # camera is still swinging to preset 1 when the session starts
    "lost_s": 5.0,             # no car update for this long after the last seen car -> end
    "ended_grace_s": 3.0,      # target 'end' event and no other car for this long -> end
    "cap_s": 90.0,
    "no_car_start_s": 15.0,    # never saw any car this long into the session -> end
    "max_event_age_s": 1.5,
    "home_preset": 2, "gate_preset": 1,
    "ignore_stationary_new": True,  # don't lock onto parked cars ...
    "stationary_acquire_window_s": 10.0,  # ... except early in the session (car stopped at the gate)
    "lost_stationary_s": 12.0,     # stationary objects only update every ~5 s
    "dry_run": False,
}
CFG_PATH = "/etc/pole-ptz-tracker.json"
P = "pole_ptz_tracker/"
log = logging.getLogger("pole-ptz-tracker")


class Tracker:
    def __init__(self, cam, publish, clock=time.time, cfg=None):
        self.cam, self.publish, self.now = cam, publish, clock
        self.cfg = dict(CFG, **(cfg or {}))
        self.enabled, self.mower_owns = True, False
        self.lock = threading.RLock()
        self.session = None
        self.moves = []  # for tests

    # ---------- HA inputs ----------
    def on_flag(self, name, on, retained=False):
        with self.lock:
            if name == "enabled":
                self.enabled = on
                if not on and self.session:
                    self.end("disabled")
            elif name == "mower_owns":
                self.mower_owns = on
                if on and self.session:
                    self.end("mower_took_camera", handback=False)
            elif name == "active":
                if on and retained:
                    log.info("ignoring retained active=ON (stale)"); self._done("stale_retained"); return
                if on:
                    self.start()
                elif self.session:
                    self.end("ha_cleared", handback=False, notify=False)

    def start(self):
        if self.session:
            return
        if not self.enabled:
            self._done("disabled"); return
        if self.mower_owns:
            self._done("mower_owns"); return
        t = self.now()
        self.session = {"t0": t, "settle_until": t + self.cfg["initial_settle_s"], "last_move": 0.0,
                        "target": None, "last_seen": None, "target_ended_at": None, "moves": 0, "cars": set()}
        log.info("session start"); self._status("tracking")

    # ---------- Frigate events ----------
    def on_event(self, ev):
        c = self.cfg
        with self.lock:
            s = self.session
            if not s:
                return
            after = ev.get("after") or {}
            if after.get("camera") != c["camera"] or after.get("label") != c["label"] or after.get("false_positive"):
                return
            t = self.now()
            ft = float(after.get("frame_time") or 0)
            if ev.get("type") == "end":
                if after.get("id") == s["target"]:
                    s["target_ended_at"] = t
                return
            if ft < s["settle_until"] or t - ft > c["max_event_age_s"]:
                return
            oid = after.get("id")
            # prefer current target; otherwise take a moving car (or any car seen after settle)
            if s["target"] and oid != s["target"] and s["target_ended_at"] is None and t - (s["last_seen"] or 0) < 2.0:
                return
            if oid != s["target"]:
                if after.get("stationary") and c["ignore_stationary_new"] and t - s["t0"] > c["stationary_acquire_window_s"]:
                    return  # parked car seen later in the session: don't switch to it
                s["target"], s["target_ended_at"] = oid, None
            s["last_seen"] = t; s["cars"].add(oid); s["target_stationary"] = bool(after.get("stationary"))
            self._steer(after.get("box"), t)

    def _steer(self, box, t):
        c, s = self.cfg, self.session
        if not box or t - s["last_move"] < c["min_move_interval_s"]:
            return
        x1, y1, x2, y2 = box
        ex = (x1 + x2) / 2 / c["detect_w"] - 0.5
        ey = (y1 + y2) / 2 / c["detect_h"] - 0.5
        pan = ex * 2 * c["gain"] if abs(ex) >= c["deadband"] else 0.0
        tilt = -ey * 2 * c["gain"] if (c["tilt_enabled"] and abs(ey) >= c["deadband"]) else 0.0
        if pan == 0.0 and tilt == 0.0:
            return
        m = c["max_step"]; pan = max(-m, min(m, pan)); tilt = max(-m, min(m, tilt))
        self.moves.append((round(t - s["t0"], 2), round(pan, 3), round(tilt, 3)))
        log.info("move pan=%.3f tilt=%.3f (err %.2f,%.2f)", pan, tilt, ex, ey)
        if not c["dry_run"]:
            try:
                self.cam.relative_move_fov(pan, tilt)
            except Exception as e:
                log.warning("move failed: %s", e)
        s["last_move"] = t; s["settle_until"] = t + c["settle_s"]; s["moves"] += 1

    # ---------- timers ----------
    def tick(self):
        c = self.cfg
        with self.lock:
            s = self.session
            if not s:
                return
            t = self.now()
            if self.mower_owns:
                return self.end("mower_took_camera", handback=False)
            if t - s["t0"] >= c["cap_s"]:
                return self.end("cap")
            if s["last_seen"] is None:
                if t - s["t0"] >= c["no_car_start_s"]:
                    return self.end("no_car")
                return
            if s["target_ended_at"] and t - s["target_ended_at"] >= c["ended_grace_s"] and t - s["last_seen"] >= c["ended_grace_s"]:
                return self.end("car_left")
            if t - s["last_seen"] >= (c["lost_stationary_s"] if s.get("target_stationary") else c["lost_s"]):
                return self.end("car_lost")

    def end(self, reason, handback=True, notify=True):
        s = self.session; self.session = None
        if not s:
            return
        preset = None
        if handback:
            preset = self.cfg["gate_preset"] if self.mower_owns else self.cfg["home_preset"]
            if not self.cfg["dry_run"]:
                try:
                    self.cam.goto_preset(preset)
                except Exception as e:
                    log.warning("handback preset %s failed: %s", preset, e)
        info = {"reason": reason, "preset": preset, "moves": s["moves"], "cars": len(s["cars"]),
                "duration_s": round(self.now() - s["t0"], 1)}
        log.info("session end %s", info)
        if notify:
            self._done(reason, info)
        self._status("idle", info)

    def _done(self, reason, info=None):
        self.publish(P + "done", json.dumps(dict(info or {}, reason=reason)), False)

    def _status(self, state, info=None):
        self.publish(P + "status", json.dumps({"state": state, "ts": round(self.now()), "enabled": self.enabled,
                                               "mower_owns": self.mower_owns, "last": info}), True)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    env = load_env()
    cfg = {}
    if os.path.exists(CFG_PATH):
        cfg = json.load(open(CFG_PATH))
    cam = PTZCam(env)
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="pole-ptz-tracker")
    client.username_pw_set(env["MQTT_USER"], env["MQTT_PASS"])
    client.will_set(P + "availability", "offline", retain=True)
    tr = Tracker(cam, lambda t, p, r: client.publish(t, p, qos=0, retain=r), cfg=cfg)

    def on_connect(cl, ud, flags, rc, props=None):
        log.info("mqtt connected rc=%s", rc)
        cl.subscribe([("frigate/events", 0), (P + "enabled", 0), (P + "mower_owns", 0), (P + "active", 0)])
        cl.publish(P + "availability", "online", retain=True)
        cl.publish(P + "hello", str(int(time.time())))
        tr._status("idle")

    def on_message(cl, ud, msg):
        try:
            if msg.topic == "frigate/events":
                tr.on_event(json.loads(msg.payload))
            else:
                name = msg.topic[len(P):]
                if name in ("enabled", "mower_owns", "active"):
                    tr.on_flag(name, msg.payload.decode().strip().upper() == "ON", bool(msg.retain))
        except Exception:
            log.exception("message handling failed")

    client.on_connect, client.on_message = on_connect, on_message
    client.connect(env["MQTT_HOST"], int(env.get("MQTT_PORT", 1883)), keepalive=30)
    client.loop_start()
    while True:
        time.sleep(0.25)
        try:
            tr.tick()
        except Exception:
            log.exception("tick failed")


if __name__ == "__main__":
    main()
