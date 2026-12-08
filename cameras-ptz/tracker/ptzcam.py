"""Pole PTZ camera control (Hikvision DS-2DE4215IW-DE). Creds come from /etc/pole-ptz-tracker.env; never logged."""
import pathlib, re, requests
from requests.auth import HTTPDigestAuth

def load_env(path="/etc/pole-ptz-tracker.env"):
    env = {}
    for line in pathlib.Path(path).read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1); env[k.strip()] = v.strip()
    return env

SOAP_HDR = {"Content-Type": "application/soap+xml; charset=utf-8"}
ENV_S = '<?xml version="1.0" encoding="UTF-8"?><s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl" xmlns:tt="http://www.onvif.org/ver10/schema"><s:Body>{}</s:Body></s:Envelope>'
FOV = "http://www.onvif.org/ver10/tptz/PanTiltSpaces/TranslationSpaceFov"

class PTZCam:
    def __init__(self, env, profile="Profile_1"):
        self.ip = env["CAM_IP"]; self.profile = profile
        self.s = requests.Session(); self.s.auth = HTTPDigestAuth(env["CAM_USER"], env["CAM_PASS"])
        self.ptz_url = f"http://{self.ip}/onvif/PTZ"

    def _soap(self, body, timeout=4):
        r = self.s.post(self.ptz_url, data=ENV_S.format(body), headers=SOAP_HDR, timeout=timeout)
        if r.status_code != 200 or "Fault" in r.text:
            raise RuntimeError(f"ONVIF HTTP {r.status_code}: {re.sub(r'<[^>]+>', ' ', r.text)[:200]}")
        return r.text

    def relative_move_fov(self, pan, tilt, speed=1.0):
        pan = max(-1.0, min(1.0, pan)); tilt = max(-1.0, min(1.0, tilt))
        body = (f'<tptz:RelativeMove><tptz:ProfileToken>{self.profile}</tptz:ProfileToken>'
                f'<tptz:Translation><tt:PanTilt x="{pan:.4f}" y="{tilt:.4f}" space="{FOV}"/></tptz:Translation>'
                f'<tptz:Speed><tt:PanTilt x="{speed:.2f}" y="{speed:.2f}" space="http://www.onvif.org/ver10/tptz/PanTiltSpaces/GenericSpeedSpace"/></tptz:Speed>'
                f'</tptz:RelativeMove>')
        return self._soap(body)

    def stop(self):
        return self._soap(f'<tptz:Stop><tptz:ProfileToken>{self.profile}</tptz:ProfileToken><tptz:PanTilt>true</tptz:PanTilt><tptz:Zoom>true</tptz:Zoom></tptz:Stop>')

    def status(self):
        t = self._soap(f'<tptz:GetStatus><tptz:ProfileToken>{self.profile}</tptz:ProfileToken></tptz:GetStatus>')
        pt = re.search(r'PanTilt[^>]*x="([-\d.]+)"[^>]*y="([-\d.]+)"', t)
        z = re.search(r'Zoom[^>]*x="([-\d.]+)"', t)
        return {"pan": float(pt.group(1)), "tilt": float(pt.group(2)), "zoom": float(z.group(1)) if z else None}

    def position3d_point(self, x, y):
        """Centre on normalised frame point (0..1, y from top) without zoom (start==end)."""
        px, py = int(round(x * 255)), int(round((1 - y) * 255))
        body = (f"<position3D><StartPoint><positionX>{px}</positionX><positionY>{py}</positionY></StartPoint>"
                f"<EndPoint><positionX>{px}</positionX><positionY>{py}</positionY></EndPoint></position3D>")
        r = self.s.put(f"http://{self.ip}/ISAPI/PTZCtrl/channels/1/position3D", data=body,
                       headers={"Content-Type": "application/xml"}, timeout=4)
        if r.status_code != 200:
            raise RuntimeError(f"position3D HTTP {r.status_code}")

    def goto_preset(self, n):
        r = self.s.put(f"http://{self.ip}/ISAPI/PTZCtrl/channels/1/presets/{int(n)}/goto", timeout=5)
        if r.status_code != 200:
            raise RuntimeError(f"preset goto HTTP {r.status_code}")

    def isapi_status(self):
        t = self.s.get(f"http://{self.ip}/ISAPI/PTZCtrl/channels/1/status", timeout=4).text
        return {k: int(re.search(f"<{k}>(-?\\d+)</{k}>", t).group(1)) for k in ("elevation", "azimuth", "absoluteZoom")}

    def snapshot(self, path):
        r = self.s.get(f"http://{self.ip}/ISAPI/Streaming/channels/101/picture", timeout=8)
        pathlib.Path(path).write_bytes(r.content); return r.status_code
