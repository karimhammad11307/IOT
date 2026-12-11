# Test Results: Smart Classroom

Prefix: `karim-sc-2026-k7m9` | Broker: `broker.hivemq.com` | Setup: Gateway, Node 2, Node 1 in separate Wokwi windows, HiveMQ web client subscribed to `karim-sc-2026-k7m9/#`.
How to trigger inputs: click the PIR to simulate motion, the LDR module for the light slider, the DHT22 for the temperature slider, and publish from the HiveMQ client for browser commands.

| # | Test | Input / action | Expected result | Actual result | Status | Screenshot |
|---|---|---|---|---|---|---|
| 1 | Lights ON | Motion + dark (light below 30%) | `lights ON`, reason `occupied + dark`; LED on | As expected | PASS | `Screenshots/T01.png` |
| 2 | Lights OFF | Motion + bright | `lights OFF`, reason `occupied + bright` | As expected | PASS | `T02.png` |
| 3 | Fan ON | Motion + temperature 31 °C | `fan ON`, reason contains `hot`; relay clicks | As expected | PASS | `T03.png` |
| 4 | Hysteresis hold | Temperature falls to 27 °C | Fan stays ON, `hysteresis hold` | As expected | PASS | `T04.png` |
| 5 | Fan OFF | Temperature falls to 25 °C | `fan OFF`, reason `cool` | As expected | PASS | `T05.png` |
| 6 | Room empty | No motion for 30 s | Lights and fan OFF, `room empty -> all OFF` | As expected | PASS | `T06.png` |
| 7 | Manual override | Publish `MANUAL` to `control/mode`, then `ON` to `control/fan` | `mode MANUAL`, fan ON regardless of sensors, `MANUAL override` | As expected | PASS | `T07.png` |
| 8 | Back to auto | Publish `AUTO` to `control/mode` | Sensor rules resume | As expected | PASS | `T08.png` |
| 9 | Temperature UNKNOWN | Stop Node 2, or publish `ERR` / `999` to `node2/temp` while Node 2 is stopped | `temp UNKNOWN -> fan OFF` | As expected | PASS | `T09.png` |
| 10 | Presence UNKNOWN | Stop Node 1 and wait 15 s | `presence sensor UNKNOWN -> safe OFF`, all OFF | As expected | PASS | `T10.png` |
| 11 | Invalid command | Publish `HACK` to `control/mode`, `MAYBE` to `control/fan` | Ignored, gateway prints `ignored:`, state unchanged | As expected | PASS | `T11.png` |

Extra checks (optional): rate check (about 5 messages per 10 s per topic), a lowercase `manual` command is accepted, and publishing `ON` directly to `cmd/fan` shows the remaining risk (the gateway restores its decision within 5 s).

> Status column: filled from the team's test run, where every case matched the expected result. Before submitting, make sure each screenshot file exists in `Screenshots/` with the name given above.
