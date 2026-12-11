# SMART CLASSROOM - NODE 2
# Temperature (DHT22) + fan relay + lights LED.
# It publishes the temperature and OBEYS gateway commands. It decides nothing.
import network, time
import dht
from machine import Pin
from umqtt.simple import MQTTClient

BROKER = "broker.hivemq.com"
P = "karim-sc-2026-k7m9"          # SAME prefix in all 3 projects
CLIENT_ID = P + "-node2"          # must be different in every project

# ---- Hardware ----
sensor = dht.DHT22(Pin(15))       # DHT22 SDA -> GPIO 15
fan = Pin(26, Pin.OUT)            # relay IN  -> GPIO 26
lights = Pin(27, Pin.OUT)         # LED       -> GPIO 27 (through 220 ohm)

# Safe start: everything OFF
fan.value(0)
lights.value(0)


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


def on_msg(topic, msg):
    """Run a command from the gateway. Only ON / OFF are accepted."""
    topic = topic.decode()
    msg = msg.decode().strip()
    if msg not in ("ON", "OFF"):                  # input validation
        print("Ignored invalid command:", msg)
        return
    if topic == P + "/cmd/fan":
        fan.value(1 if msg == "ON" else 0)
    elif topic == P + "/cmd/lights":
        lights.value(1 if msg == "ON" else 0)
    print("Command:", topic, msg)


def mqtt_connect():
    """Connect, announce online (last will = offline), subscribe to commands."""
    c = MQTTClient(CLIENT_ID, BROKER, keepalive=60)
    c.set_callback(on_msg)
    c.set_last_will(P + "/node2/status", b"offline", retain=True)
    c.connect()
    c.publish(P + "/node2/status", b"online", retain=True)
    c.subscribe(P + "/cmd/fan")
    c.subscribe(P + "/cmd/lights")
    print("MQTT connected")
    return c


def read_temp():
    """Return the temperature as text, or 'ERR' if the sensor fails."""
    try:
        sensor.measure()
        return str(sensor.temperature())
    except OSError:
        return "ERR"


# ---- Main program ----
wifi_connect()
client = mqtt_connect()
last = 0

while True:
    try:
        client.check_msg()                        # receive commands
        now = time.ticks_ms()
        if time.ticks_diff(now, last) > 2000:     # DHT22 needs >= 2 s between reads
            last = now
            t = read_temp()
            client.publish(P + "/node2/temp", t)
            print("Temperature:", t)
    except OSError:
        print("Connection lost. Reconnecting...")
        time.sleep(2)
        try:
            wifi_connect()
            client = mqtt_connect()
        except OSError:
            pass
    time.sleep(0.05)
