# Voxtype Local Transcription Pipeline

## Overview

`voxtype` is a CLI wrapper around `whisper.cpp` for fully offline speech-to-text. Installed at `/usr/bin/voxtype`.

## Discord Voice Message Pipeline

When the user sends a Discord voice message (Opus/OGG in an `.ogg` container):

```bash
# 1. Convert Discord OGG (Opus, 48kHz) → WAV 16kHz mono
ffmpeg -i input.ogg -ar 16000 -ac 1 /tmp/voice.wav

# 2. Transcribe with voxtype (local whisper.cpp, GPU-isolated)
voxtype transcribe /tmp/voice.wav
```

## Key Points

- **Input**: Discord voice messages are Opus audio in OGG container
- **Conversion**: `ffmpeg` handles Opus→PCM, resample to 16kHz mono (whisper.cpp requirement)
- **Model**: Uses whisper.cpp's default model (tiny/base/small depending on build)
- **GPU isolation**: `voxtype` runs whisper in subprocess with `gpu_isolation=true` — avoids OOM on low-VRAM GPUs (GTX 1650 4GB)
- **Output**: Plain text transcript printed to stdout
- **No network**: Fully offline, no API calls

## Common Issues

| Issue | Cause | Fix |
|-------|-------|-----|
| `Ill-formed WAVE file: no RIFF tag` | Passed OGG directly to voxtype | Convert with ffmpeg first |
| Empty transcript | Audio too quiet/short | Check `file /tmp/voice.wav` has duration >0.5s |
| `ModuleNotFoundError` on import | voxtype is a binary, not Python module | Use `/usr/bin/voxtype` directly |
| Slow transcription | Large model or CPU only | Expected; whisper.cpp is optimized but not real-time |

## Integration with Hermes

When a Discord message has a voice attachment:
1. Hermes saves it to `~/.hermes/cache/documents/native-inputs/<hash>/audio_<hash>.ogg`
2. Run the pipeline above on that file
3. Use transcript as user input for the current turn

## Example from This Session

```bash
ffmpeg -i ~/.hermes/cache/documents/native-inputs/34aca62aeb524e3162ba4a6e497d0819d8b99b20b8c92e73a4f34cd650864ab4/audio_4b66bff83b2c.wav -ar 16000 -ac 1 /tmp/user_voice.wav
voxtype transcribe /tmp/user_voice.wav
# Output: "Fine, I will sprinkle in some attitude. Happy now."
```