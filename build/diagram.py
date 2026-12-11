import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 640
im = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(im)


def F(s, b=False):
    name = "DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/" + name, s)


def box(x, y, w, h, title, lines, col):
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=col, outline="#222", width=3)
    d.text((x + w / 2, y + 26), title, font=F(26, True), fill="black", anchor="mm")
    for i, l in enumerate(lines):
        d.text((x + w / 2, y + 68 + i * 30), l, font=F(21), fill="#222", anchor="mm")


def head(p, q):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    s = 18
    pts = [q,
           (q[0] - s * math.cos(ang - .4), q[1] - s * math.sin(ang - .4)),
           (q[0] - s * math.cos(ang + .4), q[1] - s * math.sin(ang + .4))]
    d.polygon(pts, fill="#1f4e9c")


def arrow(a, b, label=None, lp=None, both=False):
    d.line([a, b], fill="#1f4e9c", width=5)
    head(a, b)
    if both:
        head(b, a)
    if label:
        bb = d.multiline_textbbox(lp, label, font=F(18), anchor="mm", align="center")
        d.rectangle([bb[0]-4, bb[1]-3, bb[2]+4, bb[3]+3], fill="white")
        d.multiline_text(lp, label, font=F(18), fill="#1f4e9c", anchor="mm", align="center")


box(40, 60, 360, 150, "NODE 1", ["PIR (presence)", "LDR (light)", "ESP32 + MicroPython"], "#d8ecff")
box(40, 400, 360, 170, "NODE 2", ["DHT22 (temperature)", "Relay = FAN, LED = LIGHTS", "ESP32 + MicroPython"], "#d8ecff")
box(580, 225, 340, 170, "MQTT BROKER", ["broker.hivemq.com", "port 1883 / 8884 (web)", "topics + unique prefix"], "#fff2c9")
box(1100, 60, 360, 170, "GATEWAY", ["validate - decide - reason", "AUTO / MANUAL, UNKNOWN", "ESP32 + MicroPython"], "#d7f5d7")
box(1100, 400, 360, 170, "BROWSER CLIENT", ["HiveMQ web client", "control/mode|fan|lights", "watch gateway/state"], "#f4dcf7")
arrow((400, 135), (580, 270), "publish\npresence, light", (440, 235))
arrow((400, 485), (580, 350), "publish temp, status\nreceive cmd", (440, 380), both=True)
arrow((920, 265), (1100, 120), "sensor data\n+ control", (1030, 205))
arrow((1100, 175), (920, 320), "cmd/lights, cmd/fan\ngateway/state", (1005, 300))
arrow((1100, 480), (920, 365), "control/*  ->\n<-  gateway/state", (1010, 470), both=True)
d.text((W / 2, 615), "Nodes only sense and obey. The GATEWAY decides. Everything travels through the MQTT broker.",
       font=F(22, True), fill="#222", anchor="mm")
im.save("Submission/architecture.png")
