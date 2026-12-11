# SMART CLASSROOM - GATEWAY
# Collects node data, validates it, DECIDES, commands Node 2, obeys browser commands.
import network, time, json
from umqtt.simple import MQTTClient

BROKER = "broker.hivemq.com"
P = "karim-sc-2026-k7m9"          # SAME prefix in all 3 projects
CLIENT_ID = P + "-gateway"        # must be different in every project

# ---- Rule parameters (easy to tune and explain) ----
STALE_MS = 15000       # a reading older than this is UNKNOWN
EMPTY_MS = 30000       # no motion for this long = room empty (real life: ~5 min)
DARK_PCT = 30          # brightness below this = dark
FAN_ON_C = 28          # fan ON above this temperature
FAN_OFF_C = 26         # fan OFF at or below this (hysteresis)

# ---- Latest readings (None = never received) ----
d = {"light": None, "temp": None,
     "t_pres": None, "t_light": None, "t_temp": None, "last_motion": None}
mode = "AUTO"                          # AUTO or MANUAL (set from the browser)
manual = {"lights": "OFF", "fan": "OFF"}
cur = {"lights": "OFF", "fan": "OFF"}  # what the gateway currently commands
node_status = {"node1": "unknown", "node2": "unknown"}


def wifi_connect():
    """Join Wokwi WiFi, with up to 3 attempts."""
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    if sta.isconnected():
        return
    for attempt in range(1, 4):
        print("WiFi attempt", attempt)
        sta.disconnect()
        time.sleep(0.5)
        try:
            sta.connect("Wokwi-GUEST", "", channel=6)
        except TypeError:
            sta.connect("Wokwi-GUEST", "")
        for _ in range(150):                      # wait up to 15 s
            if sta.isconnected():
                print("WiFi connected", sta.ifconfig()[0])
                return
            time.sleep(0.1)
    raise OSError("WiFi failed after 3 attempts")


def fresh(t, now):
    """True if the reading exists and is not older than STALE_MS."""
    return t is not None and time.ticks_diff(now, t) < STALE_MS


def to_float(text):
    """Validate a temperature. Return a float, or None if invalid / out of range."""
    try:
        v = float(text)
    except ValueError:
        return None
    return v if -40 <= v <= 80 else None          # DHT22 range


def on_msg(topic, msg):
    """Handle every incoming message, with validation (security + bad data)."""
    global mode
    topic = topic.decode()
    msg = msg.decode().strip()
    if len(msg) > 20:                              # reject oversized payloads
        print("ignored (too long):", topic)
        return
    now = time.ticks_ms()

    # ---- sensor data from the nodes ----
    if topic == P + "/node1/presence" and msg in ("0", "1"):
        d["t_pres"] = now
        if msg == "1":
            d["last_motion"] = now
    elif topic == P + "/node1/light":
        try:
            v = int(msg)
            if 0 <= v <= 100:
                d["light"] = v
                d["t_light"] = now
            else:
                print("ignored (light out of range):", msg)
        except ValueError:
            print("ignored (bad light):", msg)
    elif topic == P + "/node2/temp":
        d["temp"] = to_float(msg)                  # 'ERR' or junk becomes None = UNKNOWN
        d["t_temp"] = now
        if d["temp"] is None:
            print("bad temperature:", msg)
    elif topic == P + "/node1/status":
        node_status["node1"] = msg
    elif topic == P + "/node2/status":
        node_status["node2"] = msg

    # ---- browser commands (whitelist, not case sensitive) ----
    elif topic == P + "/control/mode" and msg.upper() in ("AUTO", "MANUAL"):
        mode = msg.upper()
        print("MODE ->", mode)
    elif topic == P + "/control/lights" and msg.upper() in ("ON", "OFF"):
        manual["lights"] = msg.upper()
        print("MANUAL lights ->", manual["lights"])
    elif topic == P + "/control/fan" and msg.upper() in ("ON", "OFF"):
        manual["fan"] = msg.upper()
        print("MANUAL fan ->", manual["fan"])
    else:
        print("ignored:", topic, msg)               # unknown topic or invalid command


def decide(now):
    """The brain. Returns (lights, fan, reason)."""
    # Browser override
    if mode == "MANUAL":
        return manual["lights"], manual["fan"], "MANUAL override"

    # No fresh presence data -> we cannot trust anything -> safe OFF
    if not fresh(d["t_pres"], now):
        return "OFF", "OFF", "presence sensor UNKNOWN -> safe OFF"

    # Occupied = motion seen within the last EMPTY_MS
    occupied = d["last_motion"] is not None and \
               time.ticks_diff(now, d["last_motion"]) < EMPTY_MS
    if not occupied:
        return "OFF", "OFF", "room empty -> all OFF"

    why = ["occupied"]

    # Rule 1: lights ON if occupied and dark
    if fresh(d["t_light"], now):
        if d["light"] < DARK_PCT:
            lights = "ON"
            why.append("dark")
        else:
            lights = "OFF"
            why.append("bright")
    else:
        lights = "ON"                              # unknown light: stay safe, keep lights ON
        why.append("light UNKNOWN -> lights ON (safe)")

    # Rule 2: fan ON if occupied and hot, with hysteresis
    t = d["temp"]
    if t is None or not fresh(d["t_temp"], now):
        fan = "OFF"
        why.append("temp UNKNOWN -> fan OFF")
    elif t > FAN_ON_C:
        fan = "ON"
        why.append("hot")
    elif t <= FAN_OFF_C:
        fan = "OFF"
        why.append("cool")
    else:
        fan = cur["fan"]                           # between 26 and 28: keep previous state
        why.append("hysteresis hold")

    return lights, fan, " + ".join(why)


def mqtt_connect():
    """Connect, set last will, subscribe to every topic the gateway needs."""
    c = MQTTClient(CLIENT_ID, BROKER, keepalive=60)
    c.set_callback(on_msg)
    c.set_last_will(P + "/gateway/state", b'{"gateway":"offline"}', retain=True)
    c.connect()
    for t in ("node1/presence", "node1/light", "node1/status",
              "node2/temp", "node2/status",
              "control/mode", "control/lights", "control/fan"):
        c.subscribe(P + "/" + t)
    print("MQTT connected")
    return c


# ---- Main program ----
wifi_connect()
client = mqtt_connect()
last_decide = 0
last_cmd = 0

while True:
    try:
        client.check_msg()                         # receive sensor data and browser commands
        now = time.ticks_ms()

        if time.ticks_diff(now, last_decide) > 2000:
            last_decide = now
            lights, fan, reason = decide(now)

            # Send commands when they change, and refresh every 5 s
            changed = (lights != cur["lights"]) or (fan != cur["fan"])
            if changed:
                print("CHANGE -> lights:", lights, " fan:", fan, "|", reason)
            cur["lights"], cur["fan"] = lights, fan
            if changed or time.ticks_diff(now, last_cmd) > 5000:
                last_cmd = now
                client.publish(P + "/cmd/lights", lights, retain=True)
                client.publish(P + "/cmd/fan", fan, retain=True)

            # Publish the full state with the reason (for the browser / demo)
            state = {"mode": mode, "lights": lights, "fan": fan,
                     "temp": d["temp"], "light": d["light"], "reason": reason,
                     "node1": node_status["node1"], "node2": node_status["node2"]}
            client.publish(P + "/gateway/state", json.dumps(state), retain=True)
            print(state)
    except OSError:
        print("Connection lost. Reconnecting...")
        time.sleep(2)
        try:
            wifi_connect()
            client = mqtt_connect()
        except OSError:
            pass
    time.sleep(0.05)
