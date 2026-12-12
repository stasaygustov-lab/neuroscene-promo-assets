import math
import random
import wave
from array import array

SR = 48000
DURATION = 36.0
N = int(SR * DURATION)
mix = [0.0] * N
random.seed(19)

def add_sweep(start, length, f0, f1, gain, noise_mix=0.0):
    i0 = int(start * SR)
    count = int(length * SR)
    phase = 0.0
    for j in range(count):
        t = j / SR
        p = j / max(1, count - 1)
        freq = f0 * ((f1 / f0) ** p)
        phase += 2.0 * math.pi * freq / SR
        env = math.sin(math.pi * p) ** 1.6
        tone = math.sin(phase)
        noise = (random.random() * 2.0 - 1.0)
        value = gain * env * ((1.0 - noise_mix) * tone + noise_mix * noise)
        idx = i0 + j
        if idx < N:
            mix[idx] += value

def add_hit(start, length, freq, gain):
    i0 = int(start * SR)
    count = int(length * SR)
    phase = 0.0
    for j in range(count):
        t = j / SR
        phase += 2.0 * math.pi * (freq * math.exp(-t * 18.0)) / SR
        env = math.exp(-t * 15.0)
        value = gain * env * math.sin(phase)
        idx = i0 + j
        if idx < N:
            mix[idx] += value

# Intro identity hit and transition whooshes, aligned to the five visual chapters.
add_hit(0.18, 0.75, 92, 0.34)
for t in (7.05, 14.10, 21.15, 28.20):
    add_sweep(t - 0.42, 0.92, 180, 1250, 0.22, 0.58)
    add_hit(t, 0.48, 74, 0.25)
# Small interface ticks and a final sonic logo.
for t in (2.1, 4.3, 9.2, 11.4, 16.1, 18.5, 23.2, 25.4, 31.4):
    add_hit(t, 0.12, 1250, 0.075)
add_sweep(32.1, 1.1, 420, 1700, 0.12, 0.18)
add_hit(33.0, 1.0, 58, 0.18)

peak = max(1e-9, max(abs(x) for x in mix))
scale = min(1.0, 0.88 / peak)
frames = array("h")
for x in mix:
    v = max(-0.98, min(0.98, x * scale))
    q = int(v * 32767)
    frames.append(q)
    frames.append(q)

with wave.open("neuroscene_sfx.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(frames.tobytes())
print("Created original 36-second stereo procedural sound design.")
