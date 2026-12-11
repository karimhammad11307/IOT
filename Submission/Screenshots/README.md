# Screenshots to capture

Save the images in this folder with these exact names (they match `Test_Results.md`). Each screenshot should show **the HiveMQ message list (with `gateway/state`) and the relevant Wokwi window or serial monitor**.

| File | What to show |
|---|---|
| `T00_all_running.png` | The 3 Wokwi windows running + HiveMQ client "connected" and subscribed |
| `T01.png` | Motion + dark: `lights ON`, reason `occupied + dark`, LED lit in Node 2 |
| `T02.png` | Motion + bright: `lights OFF` |
| `T03.png` | 31 °C: `fan ON`, `hot`, relay active |
| `T04.png` | 27 °C: `hysteresis hold`, fan still ON |
| `T05.png` | 25 °C: `fan OFF`, `cool` |
| `T06.png` | After 30 s without motion: `room empty -> all OFF` |
| `T07.png` | `MANUAL` + fan ON from the browser: `MANUAL override` |
| `T08.png` | `AUTO` again |
| `T09.png` | Node 2 stopped or `ERR` sent: `temp UNKNOWN -> fan OFF` |
| `T10.png` | Node 1 stopped: `presence sensor UNKNOWN -> safe OFF` |
| `T11.png` | `HACK` sent: gateway serial shows `ignored: ...` |
| `wiring_node1.png`, `wiring_node2.png`, `wiring_gateway.png` | The Wokwi diagram of each project |

Tip: Ctrl+Shift+S (screenshot tool) or the Print Screen key. Keep the file names exactly as above.
