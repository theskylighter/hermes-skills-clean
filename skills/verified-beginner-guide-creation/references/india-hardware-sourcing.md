# India Hardware Sourcing

Source: Robu.in prices checked Dec 2026; LionCircuits pricing from lioncircuits.com; JLCPCB comparison from electronicsinfoline.com (Dec 2026).

## Parts List (India)

| Part | Source | Price |
|---|---|---|
| ESP32-S3 DevKit WROOM-1 N16R8 (16MB flash + 8MB PSRAM) | Robu.in | ₹849 |
| INMP441 I2S MEMS microphone module | Robu.in | ₹117 |
| MAX98357A I2S 3W amplifier module | Robu.in | ₹289 |
| 0.96" OLED 128×64 SSD1306 I2C | Robu.in | ₹179 |
| Speaker 8Ω 2-3W | Robu.in/local | ₹50-150 |
| 400-point breadboard ×2 | Robu.in | ₹66 |
| Jumper wires (30-pack) | Robu.in | ₹89 |
| Multimeter | local | ₹300-500 |
| **Prototype subtotal** | | **≈ ₹1,900-2,300** |
| 5 PCBs + 18% GST | LionCircuits | ≈ ₹943 |
| Headers, screw terminal, buttons | local | ≈ ₹150 |
| **Project total** | | **≈ ₹3,000-3,400** |
| Temperature-controlled iron (one-time) | local | ≈ ₹2,000-2,500 |

## PCB Fab Decision Table

| Situation | Fab | Why |
|---|---|---|
| First prototype run, India address | LionCircuits | ₹799/5 boards + GST ≈ ₹943, 5-6 days, UPI, no customs |
| PCBA assembly needed | JLCPCB | Assembly from $8, populated boards not under anti-dumping duty |
| Fine pitch < 0.15 mm tracks | JLCPCB/PCBWay | Indian fabs start at 0.15 mm track |
| Big order to spread shipping | JLCPCB | $2/5 boards headline, but duty+IGST+courier ≈ ₹3,038 landed |

## Key Numbers

- JLCPCB $2 board + $20 shipping + 30% anti-dumping duty + 18% IGST ≈ ₹3,038 landed in India
- LionCircuits ₹799 + 18% GST ≈ ₹943 for 5 boards, no customs step
- ESP32-S3 must be N16R8 config; N8R2 needs PSRAM mode + partition table + firmware rebuild
- Buy pre-soldered modules; INMP441 is hard to hand-solder and dies on VDD↔GND swap