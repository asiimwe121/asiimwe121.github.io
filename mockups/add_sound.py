# Adds sound to the advert videos: light background music plus a click on every tap,
# a chime when something succeeds, a ding for notifications and a swoosh for the
# phone coming in and the end card.
# Run from the repository folder after render_videos.py:  python mockups/add_sound.py
# The timings below match the scene times in mockups/videos/*.html.

import os
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "images" / "videos"
RATE = 44100
LENGTH = 14.0
END_CARD = 10.6

# Sound moments for each video, in seconds
EVENTS = {
    "01-online-shop": {"tap": [3.4, 4.6, 5.8, 7.6], "success": [8.4]},
    "02-food-ordering": {"tap": [2.6, 3.6, 4.4, 5.6], "success": [6.0], "ding": [8.0]},
    "03-sales-dashboard": {"ding": [6.6, 9.0], "success": [4.0]},
    "04-school-fees": {"tap": [2.8, 5.4] + [3.6 + i * 0.09 for i in range(14)], "success": [7.2]},
    "05-salon-booking": {"tap": [2.4, 3.8, 4.8, 6.0], "success": [6.4], "ding": [7.8]},
    "06-delivery-tracking": {"ding": [5.0], "success": [9.2]},
    "07-business-website": {"tap": [7.4], "ding": [8.3, 9.4]},
    "08-hotel-booking": {"tap": [5.2, 6.2, 7.4], "swipe": [1.8, 2.9, 3.9], "success": [7.8]},
    "09-event-tickets": {"tap": [2.8, 3.5, 5.0], "success": [8.0]},
    "10-savings-group": {"tap": [3.3, 4.3, 4.65, 5.0, 5.35, 6.4], "success": [7.0], "ding": [8.4]},
}


def note(freq, dur, decay=6.0, harmonics=(1.0, 0.4, 0.15)):
    t = np.arange(int(RATE * dur)) / RATE
    wave_ = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harmonics))
    attack = np.minimum(1, t / 0.01)
    return wave_ * attack * np.exp(-decay * t)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---------- sound effects ----------
def click():
    t = np.arange(int(RATE * 0.06)) / RATE
    noise = np.random.default_rng(1).uniform(-1, 1, t.size) * np.exp(-90 * t)
    return 0.5 * noise + 0.6 * np.sin(2 * np.pi * 1700 * t) * np.exp(-60 * t)


def chime():
    a = note(hz(84), 0.9, 5)           # C6
    b = note(hz(91), 1.1, 4)           # G6
    out = np.zeros(int(RATE * 1.3))
    out[:a.size] += a
    s = int(RATE * 0.12)
    out[s:s + b.size] += b[: out.size - s]
    return 0.5 * out


def ding():
    a = note(hz(88), 0.7, 6)           # E6
    b = note(hz(83), 0.9, 5)           # B5
    out = np.zeros(int(RATE * 1.1))
    out[:a.size] += a
    s = int(RATE * 0.16)
    out[s:s + b.size] += b[: out.size - s]
    return 0.4 * out


def swoosh(dur=0.5, rising=True):
    n = int(RATE * dur)
    noise = np.random.default_rng(2).uniform(-1, 1, n)
    # simple moving-average low pass whose width changes over time gives the sweep
    out = np.zeros(n)
    acc = np.cumsum(noise)
    for i in range(n):
        k = int(40 - 34 * (i / n if rising else 1 - i / n)) + 1
        j = max(0, i - k)
        out[i] = (acc[i] - acc[j]) / k
    env = np.sin(np.pi * np.arange(n) / n)
    return 0.6 * out * env


# ---------- background music ----------
def music():
    bpm = 112
    beat = 60 / bpm
    total = np.zeros(int(RATE * LENGTH))
    chords = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]   # C  G  Am  F
    bass = [48, 43, 45, 41]
    t_bar = 4 * beat
    bar = 0
    while bar * t_bar < LENGTH:
        start = bar * t_bar
        chord = chords[bar % 4]
        for b in range(4):                                  # soft plucked chord on every beat
            at = int(RATE * (start + b * beat))
            for m in chord:
                s = note(hz(m + 12), beat * 1.2, 4.5, (1.0, 0.3)) * 0.07
                end = min(total.size, at + s.size)
                total[at:end] += s[: max(0, end - at)]
        for b in (0, 2.5):                                  # bass
            at = int(RATE * (start + b * beat))
            s = note(hz(bass[bar % 4]), beat * 1.5, 3, (1.0, 0.5, 0.2)) * 0.22
            end = min(total.size, at + s.size)
            total[at:end] += s[: max(0, end - at)]
        for b in range(8):                                  # light shaker on every half beat
            at = int(RATE * (start + b * beat / 2))
            n = int(RATE * 0.05)
            s = np.random.default_rng(bar * 8 + b).uniform(-1, 1, n) * np.exp(-70 * np.arange(n) / RATE) * 0.05
            end = min(total.size, at + n)
            total[at:end] += s[: max(0, end - at)]
        bar += 1
    fade = np.ones(total.size)
    tail = int(RATE * 1.0)
    fade[-tail:] = np.linspace(1, 0, tail)
    fade[: int(RATE * 0.3)] = np.linspace(0, 1, int(RATE * 0.3))
    return total * fade


def place(track, sound, at, gain=1.0):
    i = int(RATE * at)
    end = min(track.size, i + sound.size)
    if i < track.size:
        track[i:end] += sound[: end - i] * gain


def soundtrack(events):
    track = music()
    place(track, swoosh(0.6), 0.3, 0.8)          # phone slides in
    place(track, swoosh(0.6), END_CARD, 0.9)     # end card slides in
    place(track, chime(), END_CARD + 0.6, 0.7)
    for at in events.get("tap", []):
        place(track, click(), at)
    for at in events.get("swipe", []):
        place(track, swoosh(0.3), at - 0.05, 0.6)
    for at in events.get("success", []):
        place(track, chime(), at)
    for at in events.get("ding", []):
        place(track, ding(), at)
    peak = np.max(np.abs(track))
    track = track / peak * 0.85
    return (track * 32767).astype(np.int16)


for name, events in EVENTS.items():
    video = VIDEOS / f"video-{name}.mp4"
    audio = VIDEOS / f"_{name}.wav"
    temp = VIDEOS / f"_{name}.sound.mp4"
    with wave.open(str(audio), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(soundtrack(events).tobytes())
    # keep the picture as it is, only add the sound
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
