"""Rebuild phase-aligned PCM16 cycles from the reviewed siren intervals."""
import csv
import hashlib
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks, medfilt, savgol_filter, spectrogram

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/domestic_siren_20261201"
RATE = 16000
# Visual review on all 17 full spectrograms. The range bounds exclude
# transitions and speech; they are not used as cycle boundaries.
# source, review times, fundamental search band, minimum like-phase gap, sign
REGIONS = [(8, 3.9, 9.20, 420, 830, .20, -1), (13, 3.14, 9.19, 700, 1400, 1.70, 1)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(number, first, last, low, high, gap, sign):
    src = ROOT / f"data/raw/private/fire_alarm/kr_yt_fire_alarm_{number:02d}.mp3"
    data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1",
                                    "-ar", str(RATE), "-f", "s16le", "-"])
    pcm = np.frombuffer(data, dtype="<i2")
    first_sample, last_sample = round(first * RATE), round(last * RATE)
    section = pcm[first_sample:last_sample].astype(float)
    f, t, power = spectrogram(section, RATE, nperseg=480, noverlap=464, nfft=2048)
    band = (f > low) & (f < high)
    ridge = f[band][power[band].argmax(axis=0)]
    ridge = savgol_filter(medfilt(ridge, 17), 41, 2)
    peaks = find_peaks(sign * ridge, distance=round(gap * 1000), prominence=55)[0]
    # Refine to a common phase using the spectrogram surrounding the first
    # extremum. This avoids moving the cut within flat troughs on alarm 08.
    radius = 45
    template = np.log1p(power[band, peaks[0]-radius:peaks[0]+radius])
    def patch_score(i):
        patch = np.log1p(power[band, i-radius:i+radius])
        return np.corrcoef(template.ravel(), patch.ravel())[0, 1]
    peaks = [max(range(max(radius, i-28), min(len(t)-radius, i+29)), key=patch_score)
             for i in peaks if radius <= i < len(t)-radius]
    cuts = np.rint(t[peaks] * RATE).astype(int) + first_sample
    periods = np.diff(cuts) / RATE
    if len(periods) < 2 or np.max(abs(periods / np.median(periods) - 1)) > .08:
        raise ValueError(f"Unstable or insufficient repetition in {src.name}")
    yield from save_cycles(number, src, pcm, cuts)


def save_cycles(number, src, pcm, cuts):
    for index, (a, b) in enumerate(zip(cuts, cuts[1:]), 1):
        clip = pcm[a:b]
        frames = np.lib.stride_tricks.sliding_window_view(clip.astype(float)/32768, 320)[::160]
        min_db = 10 * np.log10((frames**2).mean(axis=1).min() + 1e-12)
        if min_db < -55:
            raise ValueError(f"Quiet frame in {src.name}, cycle {index}")
        path = OUT / "cycles" / f"fire_{number:02d}_{index:03d}.wav"
        wavfile.write(path, RATE, clip)
        yield [path.relative_to(ROOT), f"yt-fire_alarm-{number:02d}", sha(src), a, b,
               f"{(b-a)/RATE:.6f}", f"{min_db:.2f}", sha(path)]


def slow_sweep():
    src = ROOT / "data/raw/private/fire_alarm/kr_yt_fire_alarm_10.mp3"
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1",
                                   "-ar", str(RATE), "-f", "s16le", "-"])
    pcm = np.frombuffer(raw, dtype="<i2")
    start = round(2.1 * RATE)
    chunk = pcm[start:round(8.0 * RATE)].astype(float)
    f, t, power = spectrogram(chunk, RATE, nperseg=512, noverlap=496, nfft=4096)
    band = (f >= 250) & (f <= 655)
    ridge = savgol_filter(medfilt(f[band][power[band].argmax(axis=0)], 17), 61, 2)
    crossings = np.flatnonzero((ridge[:-1] < 450) & (ridge[1:] >= 450)) + 1
    if len(crossings) != 2:
        raise ValueError("Expected two rising 450 Hz crossings in the reviewed interval")
    cuts = np.rint(t[crossings] * RATE).astype(int) + start
    yield from save_cycles(10, src, pcm, cuts)


if __name__ == "__main__":
    (OUT / "cycles").mkdir(parents=True, exist_ok=True)
    rows = [row for region in REGIONS for row in extract(*region)] + list(slow_sweep())
    with (OUT / "cycles.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["path", "source_group", "source_sha256", "start_sample_16k",
                         "end_sample_exclusive_16k", "seconds", "min_20ms_dbfs", "sha256"])
        writer.writerows(rows)
