---
name: oom-gpu-memory-guard
description: "Use when a system freeze/OOM occurs on a low-VRAM GPU."
version: "1.0.0"
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [gpu, memory, oom, nvidia, troubleshooting, devops, ollama]
    related_skills: [hermes-agent, systematic-debugging]
---

# OOM / GPU Memory Guard

## When to Use

When the system freezes, becomes unresponsive, or logs show OOM-killer activity after loading a model onto a GPU with limited VRAM (<= 6GB). Also use proactively before loading any model larger than 7B parameters to verify VRAM headroom.

## Problem

Loading large LLMs onto a GPU with limited VRAM (e.g. GTX 1650 4GB) exhausts device memory, hangs the NVIDIA driver, and cascades into a system-wide freeze where the OOM killer fires but cannot recover (GPU driver is wedged).

## Environment Constraint

- GPU: GTX 1650 - 4096 MiB total VRAM (~3.2 GiB usable per ollama)
- System RAM: 14.5 GiB total, 4 GiB swap

## Symptoms

- nvidia-smi shows CUDA OOM: NV_ERR_NO_MEMORY (0x51) at mem_desc.c:1336 or nv_gpu_ops.c:4976
- Kernel: NVRM GPU0 Out of memory, context reset requested
- After OOM: systemd-oomd fires, GNOME Shell SIGKILL'd, processes report suspected_oom=True
- System unresponsive (GUI freeze, input lag)

## Investigation checklist

```bash
nvidia-smi
dmesg --time-format iso | grep -i oom\|killed\|memory
journalctl --since "20:05" --no-pager -k | grep -i nvrm\|oom\|cuda
free -h
```

## Recovery after freeze

If the system unfreezes but GPU is wedged:
```bash
sudo nvidia-smi -r          # reset GPU
sudo systemctl restart ollama  # clear CUDA contexts
```

## Prevention rules

1. Always check nvidia-smi before loading. If used VRAM > 2800 MiB, do NOT load another.
2. Serialize model loads - never start a second ollama run while one is in progress.
3. Use quantized models - only GGUF Q4_K_M or smaller is safe on this GPU.
4. Set GPU layer limits: --gpu-layers 0 (CPU) or small numbers for partial offload.
5. On OOM, recover driver before killing: sudo nvidia-smi -r; sudo systemctl restart ollama
6. Keep earlyoom installed (sudo apt install earlyoom) for automatic low-memory protection before swap exhaustion.

## Mitigation installed

- earlyoom 1.9.0 (systemd service active) — kills the largest memory consumer when free RAM drops below threshold, preventing the freeze before the OOM killer has to fire.

## Root cause pattern

Two model loads collide on a GPU with insufficient headroom. CUDA context exhausts VRAM, NVIDIA driver hangs (error 4), GPU scheduler disables. OOM killer fires on system RAM but cannot free GPU memory - system freezes because the driver is wedged, not just out of RAM.
