# SMART CLASSROOM - NODE 1
# Presence (PIR) + light (LDR). It only senses and publishes. It decides nothing.
import network, time
from machine import Pin, ADC
from umqtt.simple import MQTTClient

BROKER = "broker.hivemq.com"
P = "karim-sc-2026-k7m9"          # SAME prefix in all 3 projects
CLIENT_ID = P + "-node1"          # must be different in every project

# Calibrate: move the light slider and watch the "sent" numbers.
# If BRIGHT gives a LOWER number, set this to False.
HIGHER_IS_BRIGHTER = True

# ---- Hardware ----
pir = Pin(13, Pin.IN)             # PIR OUT -> GPIO 13
ldr = ADC(Pin(34))                # LDR module AO -> GPIO 34 (ADC1)
ldr.atten(ADC.ATTN_11DB)

# The PIR gives short pulses. We only read every 2 s, so an interrupt
# remembers any motion that happened in between.
motion_seen = False
def pir_irq(pin):
    global motion_seen
    motion_seen = True
pir.irq(trigger=Pin.IRQ_RISING, handler=pir_irq)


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


def mqtt_connect():
    """Connect to the broker and announce we are online (last will = offline)."""
    c = MQTTClient(CLIENT_ID, BROKER, keepalive=60)
    c.set_last_will(P + "/node1/status", b"offline", retain=True)
    c.connect()
    c.publish(P + "/node1/status", b"online", retain=True)
    print("MQTT connected")
    return c


def light_percent():
    """Convert the raw ADC value (0-4095) to 0-100 brightness."""
    pct = ldr.read() * 100 // 4095
    return pct if HIGHER_IS_BRIGHTER else 100 - pct


# ---- Main program ----
wifi_connect()
client = mqtt_connect()
last = 0

while True:
    now = time.ticks_ms()
    if time.ticks_diff(now, last) > 2000:         # every 2 s (limit: 1 msg/s per topic)
        last = now
        try:
            presence = 1 if (pir.value() or motion_seen) else 0
            motion_seen = False
            lp = light_percent()
            client.publish(P + "/node1/presence", str(presence))
            client.publish(P + "/node1/light", str(lp))
            print("sent presence =", presence, " light =", lp)
        except OSError:
            print("Connection lost. Reconnecting...")
            time.sleep(2)
            try:
                wifi_connect()
                client = mqtt_connect()
            except OSError:
                pass
    time.sleep(0.1)
