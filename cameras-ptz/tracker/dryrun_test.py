import json, sys
import types
paho=types.ModuleType('paho'); m=types.ModuleType('paho.mqtt'); c=types.ModuleType('paho.mqtt.client'); m.client=c; paho.mqtt=m
sys.modules.update({'paho':paho,'paho.mqtt':m,'paho.mqtt.client':c})
import tracker as T
class Clock:
    t = 1000.0
    def __call__(self): return self.t
class Cam:
    def __init__(s): s.calls = []
    def relative_move_fov(s, p, t): s.calls.append(("rel", round(p,3), round(t,3)))
    def goto_preset(s, n): s.calls.append(("preset", n))
def mk():
    clk, cam, pubs = Clock(), Cam(), []
    tr = T.Tracker(cam, lambda t, p, r: pubs.append((t, json.loads(p))), clock=clk)
    return tr, clk, cam, pubs
def ev(clk, oid, cx, cy=360, typ="update", w=200, h=120, stationary=False, cam="pole_ptz", label="car"):
    return {"type": typ, "after": {"id": oid, "camera": cam, "label": label, "frame_time": clk.t - 0.2,
            "box": [cx - w/2, cy - h/2, cx + w/2, cy + h/2], "stationary": stationary, "false_positive": False}}
def run(tr, clk, secs, step=0.25, f=None):
    n = int(secs/step)
    for i in range(n):
        clk.t += step
        if f: f(i)
        tr.tick()
res = {}
# 1. car crosses frame left->right, then leaves
tr, clk, cam, pubs = mk(); tr.on_flag("active", True)
xs = iter([150 + 60*i for i in range(40)])
def feed(i):
    if i % 1 == 0 and tr.session and i < 40:
        x = next(xs, None)
        if x is not None and x < 1250: tr.on_event(ev(clk, "car1", x))
run(tr, clk, 3.0)            # initial settle: events ignored
run(tr, clk, 10.0, f=feed)
tr.on_event(ev(clk, "car1", 1200, typ="end"))
run(tr, clk, 6.0)
res["crossing"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 2. mower takes camera mid-session -> stop, no handback move
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 3.5)
tr.on_event(ev(clk, "c", 1000)); clk.t += 0.5; tr.on_flag("mower_owns", True); run(tr, clk, 3, f=lambda i: tr.on_event(ev(clk,"c",1100)))
res["mower_takeover"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 3. mower owns before start -> refuses
tr, clk, cam, pubs = mk(); tr.on_flag("mower_owns", True); tr.on_flag("active", True); run(tr, clk, 5)
res["mower_owns_at_start"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 4. kill switch off mid-session -> handback preset 2
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 4); tr.on_flag("enabled", False)
res["disabled_mid"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 5. no car at all -> end after 15 s, preset 2
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 20)
res["no_car"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 6. 90 s cap with a car hovering off-centre forever
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 100, f=lambda i: tr.on_event(ev(clk,"c",900)))
d=[p for t,p in pubs if t.endswith("done")]; res["cap"] = {"moves": len([c for c in cam.calls if c[0]=="rel"]), "last": cam.calls[-1], "done": d}
# 7. retained stale active ignored; other camera / label / centred car ignored; mower owns at handback -> preset 1
tr, clk, cam, pubs = mk(); tr.on_flag("active", True, retained=True)
res["stale_retained"] = {"session": tr.session is not None, "done": [p for t,p in pubs if t.endswith("done")]}
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 3.5)
tr.on_event(ev(clk,"x",1100,cam="plate_cam")); tr.on_event(ev(clk,"y",1100,label="person")); tr.on_event(ev(clk,"z",660))
res["filters_and_deadband"] = {"cam": cam.calls}
tr.mower_owns = True; tr.end("test_handback")
res["handback_when_mower_owns"] = {"cam": cam.calls}
# 8. parked (stationary) cars appearing after the 10 s acquire window -> never steer, end no_car with preset 2
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 10.5); run(tr, clk, 10, f=lambda i: tr.on_event(ev(clk,"parked",1100,stationary=True)))
res["parked_only"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 9. parked car + moving car after the acquire window -> tracks moving car only
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 10.5)
def f9(i):
    tr.on_event(ev(clk,"parked",100,stationary=True))
    if i < 16: tr.on_event(ev(clk,"mover",700+30*i))
run(tr, clk, 12, f=f9)
res["parked_plus_moving"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 11. car already stopped at gate when session starts -> acquired, held while waiting, ends ~12 s after last seen
tr, clk, cam, pubs = mk(); tr.on_flag("active", True); run(tr, clk, 3.5)
run(tr, clk, 45, f=lambda i: tr.on_event(ev(clk,"waiting",700,stationary=True)) if i % 20 == 0 and i < 100 else None)
res["stopped_at_gate"] = {"cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
# 10. replay real recorded events (house view, parked cars) with clock = rx time
import os
if os.path.exists("sniff1.jsonl"):
    lines=[json.loads(l) for l in open("sniff1.jsonl")]
    evs=[l for l in lines if "after" in l]
    tr, clk, cam, pubs = mk(); clk.t = lines[0]["rx"]; tr.on_flag("active", True)
    for l in sorted(evs, key=lambda l: l["rx"]):
        while clk.t < l["rx"] and tr.session: clk.t += 0.25; tr.tick()
        tr.on_event({"type": l["type"], "after": l["after"]})
    run(tr, clk, 20)
    res["replay_real"] = {"events": len(evs), "cam": cam.calls, "done": [p for t,p in pubs if t.endswith("done")]}
print(json.dumps(res, indent=1))
