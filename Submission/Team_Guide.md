# Smart Classroom IoT Project: Team Guide

For every team member. After reading this you should be able to **run the project, explain it, and answer the professor's questions**. Each student is asked about the code separately (20% of the marks), so read the code files too.

Files that go with this guide (folder `Submission/`):
`links.txt`, `Project_Description.pdf`, `Test_Results.md`, `Node1/main.py`, `Node2/main.py`, `Gateway/main.py`, `architecture.png`.

---

## 1. What the project is (in one minute)

A classroom that controls its **lights** and **fan** by itself:

- Someone is inside **and** it is dark → lights ON.
- Someone is inside **and** it is hot (above 28 °C) → fan ON (OFF again at 26 °C or below).
- Nobody for 30 seconds → everything OFF.
- If a sensor breaks or goes silent → the state is **UNKNOWN** and the system acts safely.
- From a web page (the MQTT browser client) we can switch **AUTO / MANUAL** and force the fan and lights.

**What it adds to real life:** it saves electricity and removes the need for someone to remember switching things off.

It is built from **three separate simulated ESP32 boards** that talk **only through an MQTT broker**:

| Part | Wokwi project | Parts used | Job |
|---|---|---|---|
| **Node 1** | `Smart Classroom - Node 1` | PIR motion sensor, LDR light sensor | Senses and publishes |
| **Node 2** | `Smart Classroom - Node 2` | DHT22 temperature sensor, relay (fan), LED (lights) | Publishes temperature, obeys commands |
| **Gateway** | `Smart Classroom - Gateway` | ESP32 only | **The brain.** Validates, decides, publishes commands and the reason |

![architecture](architecture.png)

> **The key rule from the spec:** nodes are simple (read, publish, obey). The **gateway decides**. Only forwarding messages would fail the project.

### Project links (all public)
- Node 1: https://wokwi.com/projects/482937985142431745
- Node 2: https://wokwi.com/projects/482940845282173953
- Gateway: https://wokwi.com/projects/483032122695692289
- MQTT browser client: https://www.hivemq.com/demos/websocket-client/

---

## 2. How the project was created (tools and steps)

| Tool | What it is | Why we used it |
|---|---|---|
| **ESP32** | A small computer with Wi-Fi | The "brain" in each node and in the gateway |
| **MicroPython** | Python for microcontrollers | The language required by the spec |
| **Wokwi** (wokwi.com) | A website that simulates the ESP32 and the parts | No hardware needed (spec: simulation only) |
| **MQTT** | A light messaging protocol (publish/subscribe) | How the devices talk |
| **HiveMQ public broker** (`broker.hivemq.com`) | A free MQTT "post office" on the internet | The broker the labs used |
| **HiveMQ web client** | A web page that is an MQTT client | Our "dashboard" and remote control |

Steps we followed:

1. Read the spec, picked idea #2 **Smart Classroom**, and registered the team.
2. Learned the basics from the labs (Lab 3: pins, button, LDR/ADC; Lab 5: Wi-Fi + MQTT + remote LED).
3. Designed the **topic names** and the **rules** (see sections 5 and 6).
4. Built **Node 1**, then **Node 2**, and checked their values appear in the HiveMQ client.
5. Built the **Gateway** (the rules) and the browser commands.
6. Added bad-data handling (UNKNOWN), security checks, hysteresis, last will.
7. Ran **11 test cases** and recorded the results.
8. Wrote the description PDF, the links file, and recorded the demo video.

---

## 3. How to run it on your own PC

### Option A: just watch / present (no setup)

1. Open each Wokwi link in **its own browser window** (not hidden tabs: Chrome slows hidden tabs and the gateway then thinks the data is old).
2. Press the green **Play** button. Start in this order and wait for each one: **Gateway → Node 2 → Node 1**.
3. Open the HiveMQ web client (section 4) and subscribe to the topics.

You see the serial monitor under each simulation. You do not need an account to run a public project.

> [!IMPORTANT]
> **Only one person should run the real system at a time.** All three projects use fixed MQTT client IDs and a shared prefix. If two people run the same projects at once, they kick each other off the broker and the results look random.

### Option B: your own practice copy (recommended for studying)


1. Create a free Wokwi account and open each project link.
2. Click the project title / menu → **Save a copy** (do this for all three).
3. In **each** of the three `main.py` files change the prefix line to your own unique text:
   ```python
   P = "karim-sc-2026-k7m9"      # change to e.g. "karim-sc-2026-k7m9-ali"
   ```
   It must be **identical in all three of your copies**. The client IDs are built from it, so they become unique too.
4. Use your new prefix in the HiveMQ client (`yourprefix/#`).
5. Play the 3 projects in order: Gateway → Node 2 → Node 1.

### What you should see

| Window | Output |
|---|---|
| Gateway | `WiFi connected`, `MQTT connected`, then a line like `{'mode': 'AUTO', 'lights': 'OFF', ..., 'reason': 'room empty -> all OFF'}` every 2 s |
| Node 1 | `sent presence = 0  light = 55` every 2 s |
| Node 2 | `Temperature: 24.0` every 2 s |

---

## 4. HiveMQ web client: exactly what to type

Open https://www.hivemq.com/demos/websocket-client/

### Connection panel
| Field | Value |
|---|---|
| Host | `broker.hivemq.com` |
| Port | `8884` (the web page uses secure WebSockets) |
| ClientID | leave the generated one (it must be unique; never copy a node's ID) |
| Username / Password | leave empty (public broker) |
| Keep Alive | `60` |
| SSL | ticked |
| Clean Session | ticked |
| Last-Will fields | leave empty |

Press **Connect**. It should say **connected** (green).

> The ESP32s connect to the same broker, but over plain MQTT on port **1883** (the code does not set a port, so the default 1883 is used). The web page uses 8884 because browsers can only speak WebSockets.

### Subscribe to everything
Click **Add New Topic Subscription**, enter:
```
karim-sc-2026-k7m9/#
```
QoS 0. The `#` wildcard means "everything below this prefix". (With your own copy, use your prefix.)

### Publish box
| Field | Value |
|---|---|
| Topic | the full topic, e.g. `karim-sc-2026-k7m9/control/mode` |
| QoS | 0 |
| Retain | **unticked** (except when clearing retained messages) |
| Message | exactly the text, e.g. `MANUAL` (no spaces) |

Then click **Publish**.

### Messages to send (control the system manually)
| # | Topic | Message | Effect |
|---|---|---|---|
| 1 | `karim-sc-2026-k7m9/control/mode` | `MANUAL` | Gateway ignores the sensors |
| 2 | `karim-sc-2026-k7m9/control/lights` | `ON` or `OFF` | Lights follow you |
| 3 | `karim-sc-2026-k7m9/control/fan` | `ON` or `OFF` | Fan follows you |
| 4 | `karim-sc-2026-k7m9/control/mode` | `AUTO` | Rules take over again |

**Do not** use `cmd/...` for manual control. The `cmd/` topics are the *gateway's* orders to Node 2, and the gateway overwrites anything you publish there within 5 seconds. Always go through `control/...`.

### Topics you will see in the message list
| Topic | Example message | Who sends it |
|---|---|---|
| `.../node1/presence` | `1` | Node 1 |
| `.../node1/light` | `18` | Node 1 |
| `.../node1/status` | `online` | Node 1 (retained, last will = `offline`) |
| `.../node2/temp` | `29.5` | Node 2 |
| `.../node2/status` | `online` | Node 2 |
| `.../cmd/lights`, `.../cmd/fan` | `ON` | Gateway |
| `.../gateway/state` | `{"mode":"AUTO","lights":"ON","fan":"ON","temp":29.5,"light":18,"reason":"occupied + dark + hot","node1":"online","node2":"online"}` | Gateway |

### Clean slate (if something looks stuck)
Retained messages stay on the broker. To delete one, tick **Retain**, leave the message **empty**, and publish to `.../cmd/lights`, `.../cmd/fan`, `.../gateway/state`, `.../node1/status`, `.../node2/status`.

---

## 5. The MQTT design

| Topic (after the prefix) | Payload | Publisher | Subscriber |
|---|---|---|---|
| `node1/presence` | `0` / `1` | Node 1 | Gateway |
| `node1/light` | `0`-`100` (% brightness) | Node 1 | Gateway |
| `node1/status`, `node2/status` | `online` / `offline` (retained, last will) | Node 1, Node 2 | Gateway |
| `node2/temp` | `29.5` or `ERR` | Node 2 | Gateway |
| `cmd/lights`, `cmd/fan` | `ON` / `OFF` (retained) | Gateway | Node 2 |
| `control/mode` | `AUTO` / `MANUAL` | Browser | Gateway |
| `control/lights`, `control/fan` | `ON` / `OFF` | Browser | Gateway |
| `gateway/state` | JSON with the reason | Gateway | Browser |

Every message is sent at most once every 2 seconds per topic (the spec limit is 1 per second).

---

## 6. How the logic works (walk through the code)

### Node 1 (`Node1/main.py`)
1. `wifi_connect()` joins `Wokwi-GUEST` (retries up to 3 times).
2. `mqtt_connect()` connects to HiveMQ and sets a **last will** (`offline`) so everybody knows if it dies.
3. A pin **interrupt** (`pir.irq`) remembers any PIR pulse, because we only read every 2 s.
4. Every 2 s: read PIR, convert the LDR reading (ADC 0-4095) to 0-100 %, **publish** both.

### Node 2 (`Node2/main.py`)
1. Same Wi-Fi and MQTT setup. It **subscribes** to `cmd/fan` and `cmd/lights`.
2. `on_msg()` runs when a command arrives. It accepts only `ON` / `OFF` (validation) and switches the relay or LED.
3. Every 2 s it reads the DHT22 and publishes the temperature (or `ERR` if the sensor fails).

### Gateway (`Gateway/main.py`)
1. `on_msg()` receives every message, **validates** it (ranges, allowed words, length) and stores the value with its arrival time.
2. `decide(now)` is the brain. In order:
   - MANUAL mode → use the browser's values.
   - Presence data older than 15 s → **UNKNOWN**, everything OFF.
   - No motion in the last 30 s → room empty, everything OFF.
   - Lights ON if dark (brightness < 30 %), OFF if bright; unknown light → lights ON (safe for people).
   - Fan ON above 28 °C, OFF at 26 °C or lower, **hold the previous state in between (hysteresis)**; unknown temperature → fan OFF.
   - It returns the decision **and a text reason**.
3. The main loop calls `decide()` every 2 s, publishes `cmd/lights` and `cmd/fan` on change (and every 5 s), and publishes `gateway/state` as JSON.

The tuning numbers are constants at the top: `STALE_MS`, `EMPTY_MS`, `DARK_PCT`, `FAN_ON_C`, `FAN_OFF_C`.

---

## 7. IoT concepts the professor may ask about

**IoT basics:** physical objects with sensors and network connections that sense → connect → process → act with little human help. Layers: perception (sensors/actuators) → network (Wi-Fi, MQTT) → processing (gateway) → application (dashboard). Challenges: security, privacy, data volume, interoperability.

| Term | Meaning (and where it is in our project) |
|---|---|
| Sensor | Measures the world. PIR (motion), LDR (light), DHT22 (temperature) |
| Actuator | Does something. Relay (fan), LED (lights) |
| ESP32 | Microcontroller with Wi-Fi. Runs MicroPython |
| Node | Sensor/actuator + microcontroller + radio. Node 1 and Node 2 |
| Gateway | Collects data, processes, decides. Our third ESP32 |
| Broker | Receives all messages and passes them on. `broker.hivemq.com` |
| Publish / subscribe | A client **publishes** to a topic; clients **subscribed** to it receive it. Devices never talk directly |
| Topic | The "address" of a message: `prefix/node2/temp`. Wildcards when subscribing: `+` one level, `#` everything below |
| Payload | The message content (`29.5`, `ON`, JSON) |
| QoS 0/1/2 | At most once / at least once / exactly once. We use 0 |
| Retain | The broker keeps the last message of a topic and gives it to new subscribers (we use it for status and commands) |
| Last will (LWT) | A message the broker sends if a client disappears (`offline`). One of our bonus features |
| Keepalive | A promise to talk regularly, so the broker can detect dead clients (we use 60 s) |
| Client ID | Must be unique per client; a duplicate kicks the other client off |
| GPIO / Pin | A leg of the ESP32. `Pin(26, Pin.OUT)` = output, `Pin(13, Pin.IN)` = input |
| ADC | Converts an analog voltage into a number 0-4095 (the LDR). Use ADC1 pins (like GPIO 34) when Wi-Fi is on |
| PIR | Motion sensor, 1 when it sees movement, stays 1 for a few seconds |
| DHT22 | Temperature and humidity sensor, needs 2 s between reads |
| Relay | An electric switch driven by a small signal. It stands for the fan |
| Hysteresis | Two thresholds (28 ON / 26 OFF) so the fan does not flicker |
| UNKNOWN / stale data | A reading that is invalid or older than 15 s; the system reacts safely instead of guessing |
| `ticks_ms` / `ticks_diff` | Non-blocking timing; used instead of long `sleep` so MQTT messages are still received |
| Edge vs cloud | Our gateway decides locally (edge) |

**Value chain / business model (Section 4 of the labs):** chip and sensor makers → device makers → connectivity (campus Wi-Fi) → platform (broker + dashboard) → system integrator (installs it) → customer (school). Money: device sales, installation, monthly platform fee; the customer saves on electricity.

### Real-deployment network (asked in the description)
- **Our choice:** Wi-Fi + MQTT (existing infrastructure, light protocol).
- **Alternative:** Zigbee (low-power mesh) or LoRaWAN (long range for a campus).

### Security
- **Measures:** unique long topic prefix; whitelist of commands (`AUTO`/`MANUAL`, `ON`/`OFF`); range and length validation of every value; nodes obey only `ON`/`OFF`; safe UNKNOWN states.
- **Remaining risk:** the public broker has **no login and no encryption**. Anyone who knows the prefix can read data or publish fake readings and even command Node 2 directly. In production: private broker, TLS (port 8883), username/password, per-client ACLs.

---

## 8. Likely questions (practise answering each in your own words)

1. Why do we need a gateway? Why don't the nodes decide? (One place for the rules, nodes stay cheap and replaceable, the spec requires the gateway to decide.)
2. Walk me through what happens from the PIR trigger to the LED. (PIR → Node 1 publishes `node1/presence` → broker → gateway `on_msg` stores it → `decide()` → gateway publishes `cmd/lights` → broker → Node 2 `on_msg` → LED.)
3. Explain publish/subscribe, topics, wildcards, QoS, retain, last will.
4. What is hysteresis and why do you use it?
5. How do you detect missing or invalid data? What does the system do? Why is "fan OFF" the safe choice for an unknown temperature?
6. Why `check_msg()` in a loop and not a long `sleep()`? Why `ticks_diff`?
7. Why is there a 30 s window for "occupied" instead of using the PIR value directly?
8. What is the security measure and what risk remains? How would you fix it in production?
9. Why can't two people run the same project at the same time? (Duplicate client IDs.)
10. Why ADC1 and not ADC2? What does `ATTN_11DB` do? (ADC2 is unavailable with Wi-Fi; 11 dB attenuation lets the ADC read the full 0-3.3 V range.)
11. Which network would you use in a real classroom and what is an alternative?
12. What would you improve? (TLS and authentication, history/dashboard, more rooms, a display, a third node.)

## 9. Demo order (5-10 min)
1. 30 s on the idea and the architecture picture.
2. Show the 3 Wokwi windows and the HiveMQ client subscribed to `prefix/#`.
3. Motion + dark → lights ON; hot → fan ON; read the **reason** in `gateway/state`.
4. Show hysteresis (27 °C keeps the fan ON, 25 °C turns it OFF).
5. No motion for 30 s → all OFF.
6. Browser: `MANUAL`, force the fan, then `AUTO`.
7. Break data: stop a node or publish `ERR` as the temperature → UNKNOWN.
8. Invalid command → ignored (security). Mention the remaining risk.
9. Show the test table.

## 10. Study checklist
- [ ] I can explain the story of one message from sensor to actuator.
- [ ] I can explain every function in the gateway.
- [ ] I can say what each topic carries and who publishes it.
- [ ] I can run the system on my PC and use the HiveMQ client.
- [ ] I can answer the 12 questions above without reading.
