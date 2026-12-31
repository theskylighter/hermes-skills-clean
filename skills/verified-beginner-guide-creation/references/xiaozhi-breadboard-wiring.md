# Xiaozhi Breadboard Wiring Tables

Source: https://xiaozhi.dev/en/docs/usage/hardware-guide/ (verified Dec 2026)

## Microphone — INMP441

| ESP32-S3 board | INMP441 |
|---|---|
| GPIO4 | WS (word select) |
| GPIO5 | SCK (bit clock) |
| GPIO6 | SD (data out) |
| 3V3 | VDD (3.3V power — never 5V) |
| GND | GND, and short L/R (left/right channel) |

## Amplifier — MAX98357A

| ESP32-S3 board | MAX98357A |
|---|---|
| GPIO7 | DIN (digital signal) |
| GPIO15 | BCLK (bit clock) |
| GPIO16 | LRC (left/right clock) |
| 3V3 | Vin/VCC (power), and short SD |
| GND | GND (leave GAIN unconnected — 9 dB default; strapping GAIN to GND gives 12 dB) |

## OLED Display (SSD1306, I2C)

| ESP32-S3 board | OLED |
|---|---|
| GPIO41 | SDA (data) |
| GPIO42 | SCK/SCL (clock) |
| 3V3 | VCC (power) |
| GND | GND |

## Flashing

Firmware variant for breadboard + 128×64 OLED + Wi-Fi: `bread-compact-wifi-128x64`
Flash `merged-binary.bin` at address `0x0`:

```bash
pip install esptool
esptool.py -b 460800 write_flash -z 0x0 merged-binary.bin
```

## Test Before Flash (30 minutes)

Before flashing XiaoZhi firmware, run a mic/speaker test sketch on the breadboard so wiring mistakes are caught while still repairable:
1. Arduino IDE, add ESP32 board manager URL, install esp32 package (core 3.3.x).
2. Board: ESP32S3 Dev Module, Flash Size 16 MB, PSRAM OPI PSRAM.
3. Upload a sketch that plays a tone when BOOT is held and prints mic level when released (SCK GPIO5, WS GPIO4, SD GPIO6 for mic; BCLK GPIO15, LRC GPIO16, DIN GPIO7 for amp).
4. Open Serial Monitor at 115200 baud. Hold BOOT → hear a tone. Release BOOT + clap → level number jumps.
If nothing happens, fix the wiring now — ten times easier on a breadboard than on a PCB.

## Activation

1. Hotspot `Xiaozhi-XXXX` → phone joins → `192.168.4.1` → enter router credentials (2.4 GHz only)
2. Device phones server, shows and reads activation code
3. Enter code at https://xiaozhi.me to bind

## Pitfalls

- INMP441: buy pre-soldered; swap VDD↔GND burns the mic instantly; buy a spare
- MAX98357A: never connect speaker terminal to GND (bridge-tied output)
- Check GND↔3V3 short with multimeter before USB power