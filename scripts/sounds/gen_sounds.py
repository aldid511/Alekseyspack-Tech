#!/usr/bin/env python3
"""Synthesizes the prestige mod's sounds and writes them with sounds.json into the mod.

Every sound is computed here from sine waves and noise, so it is original work with no licence to track.
Needs numpy and ffmpeg. Usage: python3 scripts/sounds/gen_sounds.py [name ...]   (no names = all)
"""
import json
import pathlib
import subprocess
import sys
import zlib

import numpy as np

RATE = 44100
OUT = pathlib.Path(__file__).resolve().parents[2] / "custom-mods/alekseysprestige/src/main/resources/assets/alekseysprestige"


# ---------------------------------------------------------------- building blocks
def t(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def sine(freq, seconds, phase=0.0):
    """freq is a number or one value per sample."""
    f = np.broadcast_to(np.asarray(freq, float), (int(seconds * RATE),))
    return np.sin(2 * np.pi * np.cumsum(f) / RATE + phase)


def noise(rng, seconds, low, high):
    """Noise with everything outside low..high Hz rolled off."""
    n = int(seconds * RATE)
    spectrum = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    spectrum *= 1 / (1 + (low / np.maximum(f, 1)) ** 4) / (1 + (f / high) ** 4)
    x = np.fft.irfft(spectrum, n)
    return x / np.abs(x).max()


def fade(x, start=0.01, end=0.05):
    a, b = int(start * RATE), int(end * RATE)
    x = x.copy()
    if a:
        x[:a] *= np.linspace(0, 1, a) ** 2
    if b:
        x[-b:] *= np.linspace(1, 0, b) ** 2
    return x


def mix(seconds, *parts):
    """parts: (signal, start in seconds, gain)."""
    out = np.zeros(int(seconds * RATE))
    for x, start, gain in parts:
        i = int(start * RATE)
        x = x[: max(0, len(out) - i)]
        out[i:i + len(x)] += x * gain
    return out


def hall(rng, x, tail=2.0, wet=0.4, bright=3500):
    """A stone hall: the sound smeared over decaying noise."""
    impulse = noise(rng, tail, 120, bright) * np.exp(-t(tail) * 6.9 / tail)
    n = len(x) + len(impulse)
    echo = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(impulse, n), n)
    echo *= np.abs(x).max() / np.abs(echo).max()
    return np.pad(x, (0, len(impulse))) * (1 - wet) + echo * wet


def bell(freq, seconds, partials=((.5, .5, 1), (1, 1, .8), (1.19, .6, .55), (1.5, .35, .45), (2, .5, .35), (2.74, .25, .2), (3.76, .12, .12))):
    """Church bell partials: (ratio, loudness, how long it rings)."""
    x = sum(a * sine(freq * r, seconds, i) * np.exp(-t(seconds) * 5 / (seconds * d))
            for i, (r, a, d) in enumerate(partials))
    return fade(x / np.abs(x).max(), .003, .4)


def whisper(rng, pitch, seconds, vowels, rough):
    """A mask speaking without words: a buzzing throat pushed through moving vowel formants."""
    n = int(seconds * RATE)
    drift = 1 + .03 * np.sin(2 * np.pi * 4.3 * t(seconds)) + .02 * np.interp(t(seconds), np.linspace(0, seconds, 9), rng.standard_normal(9))
    throat = sum(sine(pitch * drift * k, seconds, k) / k for k in range(1, 40)) + rough * noise(rng, seconds, 200, 5000) * 2
    size, hop = 2048, 512
    window = np.hanning(size)
    f = np.fft.rfftfreq(size, 1 / RATE)
    out = np.zeros(n + size)
    for i in range(0, n - size, hop):
        at = i / n * (len(vowels) - 1)
        k = min(int(at), len(vowels) - 2)
        formants = np.array(vowels[k]) * (1 - at + k) + np.array(vowels[k + 1]) * (at - k)
        shape = sum(g * np.exp(-((f - c) / w) ** 2) for c, g, w in zip(formants, (1, .6, .25), (110, 150, 220)))
        out[i:i + size] += np.fft.irfft(np.fft.rfft(throat[i:i + size] * window) * shape, size) * window
    x = out[:n]
    # syllables: the voice swells and closes a few times
    beats = len(vowels) - 1
    x *= .25 + .75 * np.abs(np.sin(np.pi * beats * t(seconds) / seconds)) ** .7
    return fade(x / np.abs(x).max(), .05, .2)


AH, OH, OO, EH, EE = (730, 1090, 2440), (570, 840, 2410), (300, 870, 2240), (530, 1840, 2480), (270, 2290, 3010)


# ---------------------------------------------------------------- the sounds
def judgement_fall(rng):
    """The run ends: a rising rush of air sucked into a deep drop."""
    s = 2.4
    swell = np.linspace(0, 1, int(s * RATE)) ** 3
    rush = noise(rng, s, 300, 3000) * swell
    drop = sine(np.geomspace(110, 27, int(2.2 * RATE)), 2.2) * np.exp(-t(2.2) * 1.6)
    return hall(rng, mix(4.4, (fade(rush, .01, .03), 0, .5), (sine(np.geomspace(60, 240, int(s * RATE)), s) * swell, 0, .25),
                         (fade(drop, .004, .3), s, 1), (bell(65, 2), s, .5)), 2.5, .35)


def judgement_drone(rng):
    """The empty tribunal under the lines: beating low strings and breath. Loops."""
    s = 12.0
    x = np.zeros(int(s * RATE))
    for f, a in ((55, 1), (55.25, .8), (82.5, .5), (82.75, .4), (110, .3), (130.75, .22), (164.75, .12)):
        x += a * sine(f, s) * (.75 + .25 * np.sin(2 * np.pi * t(s) * round(f) % 5 / s))
    # breath that joins up with its own beginning
    b = noise(rng, s + 2, 150, 900)
    n, k = int(s * RATE), int(2 * RATE)
    ramp = np.linspace(0, 1, k)
    b[:k] = b[:k] * np.sqrt(ramp) + b[n:n + k] * np.sqrt(1 - ramp)
    return x / np.abs(x).max() + .18 * b[:n] * (.6 + .4 * np.sin(2 * np.pi * 2 * t(s) / s))


def voice(pitch, vowels, rough, seconds):
    def make(rng):
        x = whisper(rng, pitch, seconds, vowels, rough) + .5 * whisper(rng, pitch * 1.498, seconds, vowels, rough)
        return hall(rng, mix(seconds, (x, 0, .8), (bell(pitch, seconds), 0, .35)), 2.2, .5)
    return make


def verdict(rng):
    """The judgement is over: three gavel strikes and a great bell."""
    def strike():
        return mix(.5, (noise(rng, .5, 80, 1800) * np.exp(-t(.5) * 45), 0, .8), (sine(np.geomspace(140, 60, int(.5 * RATE)), .5) * np.exp(-t(.5) * 16), 0, 1))
    return hall(rng, mix(4.5, (strike(), 0, .8), (strike(), .38, .8), (strike(), .76, 1), (bell(98, 3.6), .78, .8), (bell(147, 3), .8, .3)), 2.5, .4)


def gate_travel(rng):
    """Through a gate: a glassy sweep up, then the other side."""
    s = 1.6
    sweep = sum(sine(np.geomspace(f, f * 3, int(s * RATE)), s, f) for f in (220, 277, 330, 415))
    air = noise(rng, s, 800, 9000)
    shape = np.sin(np.pi * t(s) / s) ** 2
    chime = mix(2, *((bell(f, 1.6), i * .07, .5) for i, f in enumerate((880, 1109, 1319, 1661))))
    return hall(rng, mix(3.2, (sweep / 4 * shape, 0, .6), (air * shape, 0, .5), (chime, 1.15, .5)), 1.8, .4, 7000)


def gate_hum(rng):
    """A standing gate, heard close by."""
    s = 4.0
    x = sum(a * sine(f, s) * (.6 + .4 * np.sin(2 * np.pi * r * t(s))) for f, a, r in ((110, 1, .5), (165.2, .6, .7), (220.6, .4, 1.1), (554, .1, 1.7), (831, .06, 2.3)))
    return fade(x / np.abs(x).max() + .12 * noise(rng, s, 500, 3000), 1.2, 1.4)


def forge_strike(rng):
    """The World Forge's hammer: a mountain of metal, with the hit felt before it rings."""
    thud = sine(np.geomspace(120, 32, int(1.2 * RATE)), 1.2) * np.exp(-t(1.2) * 5)
    clang = bell(174, 3.5, ((1, 1, .5), (1.58, .8, .45), (2.24, .7, .35), (2.92, .5, .3), (4.1, .4, .2), (5.43, .3, .12), (7.2, .2, .08)))
    crack = noise(rng, .3, 600, 9000) * np.exp(-t(.3) * 40)
    sparks = noise(rng, 1.5, 3500, 12000) * np.exp(-t(1.5) * 4) * (rng.random(int(1.5 * RATE)) > .995)
    return hall(rng, mix(4, (fade(thud, .002, .1), 0, 1), (clang, .004, .55), (crack, 0, .6), (sparks, .05, 1)), 2.2, .3)


def forge_rumble(rng):
    """The hearth's furnace breath."""
    s = 5.0
    breath = np.sin(np.pi * t(s) / s) ** 1.5
    return fade((noise(rng, s, 40, 260) + .3 * noise(rng, s, 400, 1800) + .4 * sine(43, s)) * breath, .5, .8)


def key_bought(rng):
    """A key turns in an old lock, and something far off answers."""
    def click(f):
        return (noise(rng, .06, f, f * 4) + sine(f, .06)) * np.exp(-t(.06) * 90)
    chord = mix(2, *((bell(f, 1.9), i * .06, .5) for i, f in enumerate((392, 494, 587, 784))))
    return hall(rng, mix(2.2, (click(1800), 0, .7), (click(1300), .09, .8), (click(700), .2, 1), (chord, .24, .55)), 1.6, .35, 6000)


def shop_closed(rng):
    """The offer is withdrawn: a stone door."""
    grind = noise(rng, 1.1, 60, 700) * (.6 + .4 * np.sin(2 * np.pi * 13 * t(1.1)))
    thud = sine(np.geomspace(95, 35, int(.9 * RATE)), .9) * np.exp(-t(.9) * 7)
    return hall(rng, mix(2.2, (fade(grind, .15, .02), 0, .5), (thud, 1.1, 1), (noise(rng, .3, 80, 1500) * np.exp(-t(.3) * 30), 1.1, .6)), 1.8, .35)


def points_earned(rng):
    """Prestige points for the team: two small bells and a shimmer."""
    return hall(rng, mix(1.6, (bell(659, 1.3), 0, .6), (bell(988, 1.4), .11, .6), (noise(rng, .8, 5000, 11000) * np.exp(-t(.8) * 6), .1, .08)), 1.2, .3, 7000)


def ending_returned(rng):
    """Forgiven: a slow minor choir that settles on the note it started from."""
    chords = ((110, 131, 165), (87, 131, 175), (98, 123, 147), (110, 131, 165))
    parts = [(fade(sum(whisper(rng, f, 2.4, (OO, OH, OO), .05) for f in chord) / 3, .5, .8), i * 1.7, .8) for i, chord in enumerate(chords)]
    return hall(rng, mix(8, *parts, (bell(55, 5), 5.1, .5)), 3, .5)


def ending_replaced(rng):
    """The far lights turn violet: low brass climbing into a full major chord, with great bells."""
    def horn(f, s):
        env = np.minimum(1, t(s) / .25) * np.exp(-t(s) * .35)
        return fade(sum(sine(f * k * (1 + .002 * np.sin(2 * np.pi * 5 * t(s))), s, k) / k ** (2.2 - 1.1 * k / 12) for k in range(1, 12)) * env, .02, .6)
    steps = ((73.4, 110), (87.3, 131), (98, 147), (110, 165))
    parts = [(horn(f, 1.6), i * .85, .28) for i, pair in enumerate(steps) for f in pair]
    parts += [(horn(f, 5), 3.4, .24) for f in (73.4, 110, 146.8, 185, 220, 293.7)]
    parts += [(bell(f, 4), 3.4 + i * .5, .3) for i, f in enumerate((146.8, 220, 293.7, 370))]
    return hall(rng, mix(9, *parts), 3, .4, 6000)


# name: (function, loudness 0..1, subtitle, attenuation distance in blocks or None)
SOUNDS = {
    "judgement.fall": (judgement_fall, .95, "The world fades", None),
    "judgement.drone": (judgement_drone, .45, None, None),
    "judgement.voice1": (voice(98, (OH, AH, OO, AH, OH), .10, 2.2), .8, "A voice speaks", None),
    "judgement.voice2": (voice(131, (EH, EE, AH, EE), .22, 1.8), .8, "A voice speaks", None),
    "judgement.voice3": (voice(73, (OO, OH, AH, OO), .15, 2.6), .85, "A voice speaks", None),
    "judgement.verdict": (verdict, .95, "The verdict falls", None),
    "ending.envoy": (voice(165, (EE, EH, AH, EH, EE), .02, 2.0), .75, "The envoy speaks", None),
    "ending.returned": (ending_returned, .85, "A choir settles", None),
    "ending.replaced": (ending_replaced, .95, "Horns and great bells", None),
    "gate.travel": (gate_travel, .8, "Gate opens", 16),
    "gate.hum": (gate_hum, .5, "Gate hums", 12),
    "forge.strike": (forge_strike, .95, "World Forge strikes", 64),
    "forge.rumble": (forge_rumble, .6, "World Forge breathes", 24),
    "shop.key": (key_bought, .8, "Key turns", None),
    "shop.closed": (shop_closed, .85, "Stone door shuts", None),
    "points.earned": (points_earned, .6, "Prestige points earned", None),
}
LOOPS = {"judgement.drone"}


def write(name, x, loud):
    if name not in LOOPS:
        x = fade(x, 0, .25)
    x = np.tanh(x / np.abs(x).max() * 1.2)
    x = x / np.abs(x).max() * loud * .9
    path = OUT / "sounds" / (name.replace(".", "/") + ".ogg")
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-map_metadata", "-1",
                    "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", "libvorbis", "-q:a", "4", str(path)],
                   input=(x * 32767).astype("<i2").tobytes(), check=True)      # mono, or the game can't place it in the world
    return path


def main():
    wanted = sys.argv[1:] or list(SOUNDS)
    index, subtitles = {}, {}
    for name, (make, loud, subtitle, distance) in SOUNDS.items():
        entry = {"name": "alekseysprestige:" + name.replace(".", "/")}
        if distance:
            entry["attenuation_distance"] = distance
        index[name] = {"sounds": [entry]}
        if subtitle:
            index[name]["subtitle"] = "subtitles.alekseysprestige." + name
            subtitles["subtitles.alekseysprestige." + name] = subtitle
        if name in wanted:
            x = make(np.random.default_rng(zlib.crc32(name.encode())))
            path = write(name, x, loud)
            print(f"{name:18} {len(x) / RATE:4.1f}s {path.stat().st_size // 1024:4d} KB")
    (OUT / "sounds.json").write_text(json.dumps(index, indent=2) + "\n")
    lang = OUT / "lang/en_us.json"
    text = {k: v for k, v in json.loads(lang.read_text(encoding="utf-8")).items() if not k.startswith("subtitles.")}
    lang.write_text(json.dumps({**text, **subtitles}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
