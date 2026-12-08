import sys, time, json
sys.path.insert(0, "/opt/pole-ptz-tracker")
from ptzcam import PTZCam, load_env
c = PTZCam(load_env()); out = {}
def st(tag):
    out[tag] = {"onvif": c.status(), "isapi": c.isapi_status()}
st("start"); c.snapshot("/tmp/nudge_0.jpg")
t = time.time(); c.relative_move_fov(0.3, 0.0); out["relmove_call_s"] = round(time.time()-t, 3)
for i in range(6):
    time.sleep(0.25); out[f"t+{(i+1)*0.25:.2f}"] = c.status()
time.sleep(1.0); st("after_rel_pan+0.3"); c.snapshot("/tmp/nudge_1.jpg")
c.relative_move_fov(0.0, 0.3); time.sleep(2.0); st("after_rel_tilt+0.3"); c.snapshot("/tmp/nudge_2.jpg")
c.position3d_point(0.35, 0.5); time.sleep(2.0); st("after_pos3d_left"); c.snapshot("/tmp/nudge_3.jpg")
c.goto_preset(2); time.sleep(5); st("after_preset2"); c.snapshot("/tmp/nudge_4.jpg")
print(json.dumps(out, indent=1))
