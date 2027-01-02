---
name: iot-hardware-cron
version: 1.0.0
description: "IoT device cron patterns: bulb discovery, graceful connection handling, IP-change recovery."
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [cron, iot, smart-home, wifi, bulb, discovery]
    related_skills: [cron-scheduler]
---

## When to Use

Use for cron jobs that control physical IoT devices (WiZ bulbs, smart plugs, etc.) where the device IP can change via DHCP/subnet shifts and the device may be unreachable on any given tick.

## Finding a device whose IP changed

Smart bulbs and other IoT devices often get a new IP via DHCP or after a subnet change. Don't hardcode the IP — use the library's discovery function:

```python
from pywizlight import discovery
import asyncio
lights = await asyncio.wait_for(
    discovery.discover_lights(broadcast_space='192.168.1.255', wait_time=3),
    timeout=10
)
for l in lights:
    print(l.ip)  # e.g. 192.168.1.100
```

Update the device IP constant in the script and re-verify with a manual run.

## Graceful connection handling for hardware writes

Wrap device writes in connection-error handling so an unreachable device exits 0 instead of spraying tracebacks every tick:

```python
from pywizlight.exceptions import WizLightConnectionError

try:
    await bulb.turn_on(PilotBuilder(brightness=new_b, colortemp=new_ct, speed=100))
except WizLightConnectionError:
    print(f"Bulb {BULB_IP} unreachable — skipping write (retries next tick)")
```

## Verifying bulb reachability before control

Ping the bulb first (`ping -c 1 -W 2 <ip>`) as a cheap preflight, or rely on the connection-error catch as the safety net.