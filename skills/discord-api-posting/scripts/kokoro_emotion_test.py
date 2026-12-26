#!/usr/bin/env python3
"""
Kokoro TTS Emotion/Tonality Test Generator

Generates a suite of voice samples exploring punctuation, voice swap,
and style-vector blending for a given test phrase.

Usage:
    PYTHONPATH=~/.local/lib/python3.14/site-packages \
    /usr/bin/python3 scripts/kokoro_emotion_test.py

Outputs to /tmp/emotion_*.wav
"""
import wave
import numpy as np
from kokoro_onnx import Kokoro

K = Kokoro("/tmp/kokoro-v1.0.onnx", "/tmp/voices-v1.0.bin")
BASE = "af_heart"

# Per-sentence tuning: (text, speed, gain, pause_after_sec)
LINES = [
    ("Fine.", 0.75, 0.75, 0.70),
    ("I will sprinkle in some attitude.", 0.85, 0.90, 0.40),
    ("Happy now?", 1.15, 1.15, 0.00),
]

# User's default voice configuration (condescending/edgy)
USER_DEFAULT_BLEND = [("af_sky", 1.2), ("af_bella", 0.8), ("am_michael", -0.5)]
USER_DEFAULT_LINES = [
    ("Fine.", 0.85, 0.80, 0.40),
    ("I will sprinkle in some attitude.", 0.95, 0.95, 0.25),
    ("Happy now?", 1.05, 1.00, 0.00),
]

STYLES = {name: K.get_voice_style(name) for name in K.voices}

def multi_blend(donors):
    """donors = [(voice, alpha), ...]"""
    s = STYLES[BASE].copy()
    for donor, alpha in donors:
        d = STYLES[donor]
        s[..., 128:] += alpha * (d[..., 128:] - s[..., 128:])
    return s

def render(style_vec, lines=None):
    if lines is None:
        lines = LINES
    parts = []
    for text, speed, gain, pause in lines:
        audio, sr = K.create(text, voice=style_vec, speed=speed, lang="en-us")
        parts += [audio * gain, np.zeros(int(pause * sr), dtype=np.float32)]
    return np.concatenate(parts), sr

def save(path, audio, sr):
    audio = audio / max(1.0, np.abs(audio).max() / 0.99)
    with wave.open(path, "wb") as f:
        f.setparams((1, 2, sr, 0, "NONE", "not compressed"))
        f.writeframes((audio * 32767).astype("<i2").tobytes())
    print(f"{path}  {len(audio) / sr:.2f}s")

if __name__ == "__main__":
    # Baseline
    save("/tmp/emotion_baseline.wav", *render(STYLES[BASE]))

    # User's default voice (condescending/edgy) - quick test
    save("/tmp/emotion_user_default.wav", *render(multi_blend(USER_DEFAULT_BLEND), USER_DEFAULT_LINES))

    # Punctuation variants (baseline voice)
    punct_variants = [
        ("passive", ["Fine...", "I will sprinkle in some attitude.", "Happy now...?"]),
        ("incredulous", ["Fine!", "I will sprinkle in some attitude?", "Happy now?!" ]),
        ("dismissive", ["Fine.", "Whatever.", "Happy now."]),
        ("trailing", ["Fine.", "I suppose I will sprinkle in some attitude...", "Happy now."]),
    ]
    for name, texts in punct_variants:
        lines = [(t, 0.85, 0.90, 0.35) for t in texts]
        save(f"/tmp/emotion_punct_{name}.wav", *render(STYLES[BASE], lines))

    # Voice swaps
    for voice in ["af_bella", "af_sky", "af_nova", "af_nicole", "af_kore",
                  "am_adam", "am_onyx", "am_puck", "bf_emma"]:
        save(f"/tmp/emotion_voice_{voice}.wav", *render(STYLES[voice]))

    # Multi-donor recipes
    recipes = {
        "sarcastic": [("af_bella", 1.5), ("af_nicole", 1.2), ("am_puck", -0.5)],
        "dismissive": [("af_nova", -1.0), ("bf_emma", 0.8)],
        "bitter": [("af_kore", 1.8), ("am_adam", 1.0)],
        "condescending": [("af_sky", 1.5), ("af_bella", 1.0), ("am_michael", -0.3)],
        "condescending_user": [("af_sky", 1.2), ("af_bella", 0.8), ("am_michael", -0.5)],
        "exasperated": [("af_nicole", 2.0), ("af_river", 1.0)],
        "deadpan": [("am_onyx", 0.5), ("af_aoede", -0.5)],
    }
    for name, donors in recipes.items():
        save(f"/tmp/emotion_recipe_{name}.wav", *render(multi_blend(donors)))

    # Extreme single-donor pushes
    for donor in ["af_nicole", "af_kore", "af_bella", "af_sky", "am_puck"]:
        for alpha in [2.0, 2.5, 3.0]:
            vec = STYLES[BASE].copy()
            vec[..., 128:] += alpha * (STYLES[donor][..., 128:] - vec[..., 128:])
            save(f"/tmp/emotion_extreme_{donor}_{alpha}.wav", *render(vec))

    print("\nAll samples generated in /tmp/emotion_*.wav")
