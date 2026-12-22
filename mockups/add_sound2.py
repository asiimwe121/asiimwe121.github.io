# Adds a different soundtrack to each video of the second set (images/videos2/).
# Every video gets its own music style, tempo and key, plus sounds for taps,
# successes, notifications and a sound that matches its transition.
# Run from the repository folder after render_videos.py --set2:  python mockups/add_sound2.py

import os
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "images" / "videos2"
RATE = 44100
LENGTH = 14.0
SWITCH, END_AT = 5.4, 10.4      # same as common2.js


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def tone(freq, dur, kind="pluck", decay=5.0):
    t = np.arange(int(RATE * dur)) / RATE
    if kind == "pluck":       # bright and short
        w = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(4 * np.pi * freq * t) + 0.2 * np.sin(6 * np.pi * freq * t)
        env = np.exp(-decay * t)
    elif kind == "marimba":   # wooden
        w = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-30 * t)
        env = np.exp(-decay * 1.4 * t)
    elif kind == "square":    # retro game sound
        w = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5
        env = np.exp(-decay * t)
    elif kind == "pad":       # soft and long
        w = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 1.005 * t) + 0.3 * np.sin(4 * np.pi * freq * t)
        env = np.minimum(1, t / 0.35) * np.exp(-0.8 * t)
    elif kind == "piano":
        w = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(4 * np.pi * freq * t) + 0.15 * np.sin(6 * np.pi * freq * t)
        env = np.exp(-decay * 0.6 * t)
    elif kind == "saw":       # synth
        w = 2 * ((freq * t) % 1) - 1
        w = np.convolve(w, np.ones(6) / 6, mode="same")
        env = np.exp(-decay * t)
    else:                     # bass
        w = np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t)
        env = np.exp(-decay * t)
    attack = np.minimum(1, t / 0.006)
    return w * env * attack


def kick():
    t = np.arange(int(RATE * 0.35)) / RATE
    f = 45 + 90 * np.exp(-30 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-9 * t)


def noise_hit(dur, decay, seed, bright=True):
    n = np.random.default_rng(seed).uniform(-1, 1, int(RATE * dur))
    if bright:
        n = np.diff(n, prepend=0)
    return n * np.exp(-decay * np.arange(n.size) / RATE)


def add(track, sound, at, gain):
    i = int(RATE * at)
    if i >= track.size:
        return
    end = min(track.size, i + sound.size)
    track[i:end] += sound[: end - i] * gain


# Music styles: tempo, chords (MIDI roots of triads), instrument, rhythm
STYLES = {
    "01-hosting":         dict(bpm=118, key=0, prog=[(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)], inst="pluck", drums="house"),
    "02-domains":         dict(bpm=100, key=5, prog=[(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)], inst="marimba", drums="shaker"),
    "03-google-ads":      dict(bpm=124, key=-3, prog=[(0, 3, 7), (8, 12, 15), (3, 7, 10), (10, 14, 17)], inst="saw", drums="arp"),
    "04-meta-ads":        dict(bpm=116, key=2, prog=[(0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12)], inst="pluck", drums="pop"),
    "05-seo":             dict(bpm=88, key=7, prog=[(0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14)], inst="piano", drums="soft"),
    "06-google-business": dict(bpm=96, key=4, prog=[(0, 4, 7), (5, 9, 12), (7, 11, 14), (5, 9, 12)], inst="pluck", drums="offbeat"),
    "07-crm":             dict(bpm=104, key=3, prog=[(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)], inst="pad", drums="house"),
    "08-cms":             dict(bpm=80, key=-2, prog=[(0, 4, 11), (9, 12, 19), (5, 9, 16), (7, 11, 17)], inst="piano", drums="lofi"),
    "09-modern-websites": dict(bpm=110, key=0, prog=[(0, 3, 7), (5, 8, 12), (8, 12, 15), (7, 11, 14)], inst="saw", drums="funk"),
    "10-website-care":    dict(bpm=128, key=9, prog=[(0, 4, 7), (5, 9, 12), (7, 11, 14), (0, 4, 7)], inst="square", drums="chip"),
}

# Sound moments: taps, success chimes, notification dings, and the transition sound
EVENTS = {
    "01-hosting":         dict(tap=[3.6], success=[8.4], trans="whoosh"),
    "02-domains":         dict(tap=[1.3 + i * 0.09 for i in range(12)] + [4.5], ding=[6.3, 6.8, 7.3, 7.8], success=[4.6], trans="riser"),
    "03-google-ads":      dict(tap=[1.3 + i * 0.085 for i in range(13)] + [4.4], ding=[8.8], trans="pop"),
    "04-meta-ads":        dict(ding=[6.2, 6.8, 7.4, 8.0], success=[3.0], trans="swipe"),
    "05-seo":             dict(success=[8.8], trans="flip"),
    "06-google-business": dict(tap=[4.4], ding=[2.1, 8.9], trans="doors"),
    "07-crm":             dict(tap=[7.1], success=[8.4], trans="swipe"),
    "08-cms":             dict(tap=[1.4 + i * 0.08 for i in range(22)] + [3.6, 4.5], success=[7.0], trans="shimmer"),
    "09-modern-websites": dict(success=[6.4], trans="spin"),
    "10-website-care":    dict(ding=[1.4, 2.1, 2.8, 3.5], success=[6.2] + [6.9 + i * 0.4 for i in range(5)], trans="blinds"),
}


def music(style):
    beat = 60 / style["bpm"]
    track = np.zeros(int(RATE * LENGTH))
    key, inst, drums = 48 + style["key"], style["inst"], style["drums"]
    bar_len = 4 * beat
    bar = 0
    while bar * bar_len < LENGTH:
        s = bar * bar_len
        chord = style["prog"][bar % 4]
        root = key + chord[0]
        # chords
        if inst == "pad":
            for n in chord:
                add(track, tone(hz(key + 12 + n), bar_len * 1.1, "pad"), s, 0.06)
        elif drums in ("arp", "chip"):
            notes = [key + 12 + n for n in chord] + [key + 24 + chord[0]]
            for i in range(16):
                add(track, tone(hz(notes[i % 4]), beat / 2, inst, 9), s + i * beat / 4, 0.07)
        elif drums == "offbeat":
            for b in range(4):
                for n in chord:
                    add(track, tone(hz(key + 12 + n), beat / 3, inst, 14), s + b * beat + beat / 2, 0.06)
        else:
            hits = [0, 1, 2, 3] if inst != "piano" else [0, 2]
            for b in hits:
                for n in chord:
                    add(track, tone(hz(key + 12 + n), beat * 1.5, inst, 4.5), s + b * beat, 0.06)
        # bass
        pattern = {"funk": [0, 0.75, 1.5, 2.5, 3.25], "offbeat": [0, 1.5, 2, 3.5]}.get(drums, [0, 2.5])
        for b in pattern:
            add(track, tone(hz(root - 12), beat * 0.9, "bass", 4 if drums != "funk" else 9), s + b * beat, 0.22)
        # drums
        for b in range(4):
            at = s + b * beat
            if drums in ("house", "arp", "chip", "pop"):
                add(track, kick(), at, 0.35)
            if drums in ("soft", "lofi", "funk", "offbeat") and b in (0, 2):
                add(track, kick(), at + (0.06 if drums == "lofi" else 0), 0.3)
            if drums in ("pop", "lofi", "funk", "soft") and b in (1, 3):
                add(track, noise_hit(0.18, 22, bar * 4 + b, bright=False), at, 0.12 if drums != "soft" else 0.06)
            for h in (0, 0.5):
                swing = 0.08 * beat if drums == "lofi" and h else 0
                if drums != "soft":
                    add(track, noise_hit(0.05, 80, bar * 8 + b * 2 + int(h * 2)), at + h * beat + swing, 0.05)
            if drums == "shaker":
                for q in (0.25, 0.75):
                    add(track, noise_hit(0.06, 50, bar * 16 + b * 4 + int(q * 4)), at + q * beat, 0.04)
        bar += 1
    fade = np.ones(track.size)
    fade[: int(RATE * 0.3)] = np.linspace(0, 1, int(RATE * 0.3))
    fade[-int(RATE * 1.0):] = np.linspace(1, 0, int(RATE * 1.0))
    return track * fade


def sweep(dur, start, end, seed=3):
    n = int(RATE * dur)
    x = np.random.default_rng(seed).uniform(-1, 1, n)
    out = np.zeros(n)
    acc = np.cumsum(x)
    for i in range(n):
        k = int(start + (end - start) * i / n) + 1
        out[i] = (acc[i] - acc[max(0, i - k)]) / k
    return out * np.sin(np.pi * np.arange(n) / n)


def transition_sound(kind):
    if kind == "whoosh":
        return sweep(0.7, 40, 4) * 0.7
    if kind == "riser":
        t = np.arange(int(RATE * 0.7)) / RATE
        return np.sin(2 * np.pi * np.cumsum(200 + 1400 * t ** 2) / RATE) * np.minimum(1, t / 0.6) * 0.35 + sweep(0.7, 30, 3) * 0.4
    if kind == "pop":
        return tone(hz(84), 0.3, "pluck", 14) * 0.5 + sweep(0.3, 10, 2) * 0.5
    if kind == "swipe":
        return sweep(0.4, 6, 30) * 0.8
    if kind == "flip":
        return np.concatenate([sweep(0.2, 6, 2), sweep(0.2, 2, 6)]) * 0.8
    if kind == "doors":
        return sweep(0.8, 50, 20) * 0.7
    if kind == "shimmer":
        out = np.zeros(int(RATE * 0.8))
        for i, m in enumerate([84, 88, 91, 96]):
            s = tone(hz(m), 0.6, "pluck", 6) * 0.15
            a = int(RATE * i * 0.06)
            out[a:a + s.size] += s[: out.size - a]
        return out
    if kind == "spin":
        t = np.arange(int(RATE * 0.7)) / RATE
        return sweep(0.7, 30, 4) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * 0.7
    if kind == "blinds":
        out = np.zeros(int(RATE * 0.7))
        for i in range(6):
            s = noise_hit(0.05, 60, 40 + i) * 0.6
            a = int(RATE * i * 0.1)
            out[a:a + s.size] += s[: out.size - a]
        return out
    return sweep(0.6, 30, 4)


def click(seed=1):
    t = np.arange(int(RATE * 0.05)) / RATE
    return 0.4 * np.random.default_rng(seed).uniform(-1, 1, t.size) * np.exp(-100 * t) + 0.5 * np.sin(2 * np.pi * 1800 * t) * np.exp(-70 * t)


def chime(style):
    base = 72 + style["key"] % 12
    out = np.zeros(int(RATE * 1.2))
    for i, m in enumerate([base + 12, base + 19]):
        s = tone(hz(m), 0.9, "piano", 6) * 0.5
        a = int(RATE * i * 0.11)
        out[a:a + s.size] += s[: out.size - a]
    return out


def ding():
    out = np.zeros(int(RATE * 0.9))
    for i, m in enumerate([88, 83]):
        s = tone(hz(m), 0.7, "pluck", 7) * 0.4
        a = int(RATE * i * 0.14)
        out[a:a + s.size] += s[: out.size - a]
    return out


for name, style in STYLES.items():
    ev = EVENTS[name]
    track = music(style)
    swoosh = transition_sound(ev["trans"])
    add(track, sweep(0.6, 40, 4), 0.3, 0.6)          # first device rises in
    add(track, swoosh, SWITCH, 1.0)
    add(track, swoosh, END_AT, 1.0)
    add(track, chime(style), END_AT + 0.7, 0.8)      # end card
    for i, at in enumerate(ev.get("tap", [])):
        add(track, click(i), at, 0.9)
    for at in ev.get("success", []):
        add(track, chime(style), at, 0.9)
    for at in ev.get("ding", []):
        add(track, ding(), at, 0.9)
    track = (track / np.max(np.abs(track)) * 0.85 * 32767).astype(np.int16)

    video = VIDEOS / f"video2-{name}.mp4"
    audio = VIDEOS / f"_{name}.wav"
    temp = VIDEOS / f"_{name}.sound.mp4"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(track.tobytes())
    result = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
         "-shortest", "-movflags", "+faststart", str(temp)])
    audio.unlink()
    if result.returncode == 0:
        os.replace(temp, video)
        print("sound added to", video.name)
    else:
        print("failed", video.name)
