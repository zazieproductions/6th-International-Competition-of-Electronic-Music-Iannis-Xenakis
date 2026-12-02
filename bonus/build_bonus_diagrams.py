#!/usr/bin/env python3
"""Build anonymous two-page supplementary technical diagrams for Cavitation.

Evidence classes are kept distinct throughout:
  MEASURED       selected delivered master (Cavitation.wav), analysed directly
  PLACEMENT      documented Logic region objects (not detected onsets/offsets)
  ORIGINAL STEM  documented generative methods, subsequently edited/processed
  INTERPRETATION programme-note landmarks and listening-oriented descriptions

Usage
  python bonus/build_bonus_diagrams.py --audio part1.flac part2.flac
  python bonus/build_bonus_diagrams.py                 # reuse cached analysis

The selected master is 129,124,868 bytes, too large for the 100 MiB workspace
transfer limit. Supply either the WAV or sample-aligned lossless chunks. The
script verifies 44.1 kHz / stereo / 21,520,800 frames per channel (488.000 s)
and independently reproduces the documented QC figures before drawing any
measured panel.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BONUS = ROOT / "bonus"
CACHE = BONUS / "analysis"
FIGDIR = CACHE / "figures"
MASTER_NAME = "Cavitation.wav"
MASTER_BYTES = 129_124_868
MASTER_MD5 = "d9dc161ab0ef5dc57053a3a4f133b273"
SR = 44_100
DURATION = 488.0
NFRAMES = 21_520_800

# Documented selected-master QC (submission/Cavitation_Program_and_Technical_Notes.pdf)
DOC_SAMPLE_PEAK = -1.71       # dBFS
DOC_TRUE_PEAK = -1.5          # dBTP
DOC_INTEGRATED = -23.6        # LUFS
DOC_LRA = 13.2                # LU

# Palette matched to the existing two-page draft.
BG = "#0a111a"
PANEL = "#101c29"
BORDER = "#293848"
GRID = "#263747"
TEXT = "#edf4f3"
MUTED = "#a7bbc4"
TEAL = "#69dfdc"
BLUE = "#85aafa"
PEACH = "#f6b783"
PURPLE = "#ba9ffb"
GREEN = "#8fe0a4"
RED = "#f28b82"

PAGE_W, PAGE_H = 1190.551025390625, 841.8897705078125  # A3 landscape
MARGIN = 38.0
CONTENT_R = PAGE_W - MARGIN


# ----------------------------------------------------------------------------
# Audio analysis
# ----------------------------------------------------------------------------

def _db(v: float) -> float:
    return float(20.0 * np.log10(max(float(v), 1e-15)))


def _power_db(v: np.ndarray) -> np.ndarray:
    return 10.0 * np.log10(np.maximum(np.asarray(v), 1e-15))


def load_master(paths: list[Path]) -> tuple[np.ndarray, list[dict]]:
    """Load sample-aligned lossless chunks and return float64 L/R plus metadata."""
    import soundfile as sf

    chunks, meta = [], []
    total = 0
    for p in paths:
        info = sf.info(str(p))
        if info.samplerate != SR or info.channels != 2:
            raise ValueError(f"{p}: expected 44.1 kHz stereo, got {info.samplerate} Hz / {info.channels} ch")
        if info.subtype not in {"PCM_24", "PCM_32"}:
            raise ValueError(f"{p}: expected lossless 24-bit PCM (or 24-bit in 32-bit), got {info.subtype}")
        x, sr = sf.read(str(p), dtype="float64", always_2d=True)
        if sr != SR or x.shape[1] != 2:
            raise ValueError(f"{p}: decoded format mismatch")
        chunks.append(x)
        total += len(x)
        meta.append({
            "file": p.name, "container": info.format, "subtype": info.subtype,
            "sample_rate": info.samplerate, "channels": info.channels,
            "frames": len(x), "start_frame": total - len(x), "end_frame": total,
            "start_seconds": (total - len(x)) / SR, "end_seconds": total / SR,
        })
    if total != NFRAMES:
        raise ValueError(
            f"Concatenated audio has {total} frames/channel ({total/SR:.6f} s); "
            f"selected master must have exactly {NFRAMES} ({DURATION:.3f} s).")
    x = np.concatenate(chunks, axis=0)
    del chunks
    # libsndfile maps signed 24-bit PCM to [-1, 1) with an exact 2^23 divisor.
    return x, meta


def sample_peak(x: np.ndarray) -> tuple[float, int, int]:
    flat = int(np.argmax(np.abs(x)))
    idx, ch = np.unravel_index(flat, x.shape)
    return _db(abs(float(x[idx, ch]))), int(idx), int(ch)


def true_peak_4x(x: np.ndarray) -> float:
    from scipy.signal import resample_poly
    peak = 0.0
    for ch in range(2):
        y = resample_poly(x[:, ch], 4, 1, window=("kaiser", 8.0))
        peak = max(peak, float(np.max(np.abs(y))))
    return _db(peak)


def k_weight(x: np.ndarray, sr: int = SR) -> np.ndarray:
    """BS.1770 K-weighting using the same filter family as pyloudnorm."""
    import pyloudnorm as pyln
    meter = pyln.Meter(sr)
    y = x.copy()
    for stage in meter._filters.values():
        for ch in range(y.shape[1]):
            y[:, ch] = stage.apply_filter(y[:, ch])
    return y


def block_loudness(y: np.ndarray, sr: int, block_s: float, hop_s: float,
                   append_silence_s: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
    """Return block-start times and BS.1770 loudness from K-weighted audio."""
    if append_silence_s:
        y = np.vstack([y, np.zeros((int(round(append_silence_s * sr)), y.shape[1]))])
    n, hop = int(round(block_s * sr)), int(round(hop_s * sr))
    count = 1 + (len(y) - n) // hop
    starts = np.arange(count) * hop
    cs = np.vstack([np.zeros((1, y.shape[1])), np.cumsum(y * y, axis=0, dtype=np.float64)])
    z = (cs[starts + n] - cs[starts]) / n
    loud = -0.691 + 10.0 * np.log10(np.maximum(np.sum(z, axis=1), 1e-15))
    return starts / sr, loud


def loudness_range_from_short_term(loud: np.ndarray):
    """EBU Tech 3342 LRA from 3 s short-term values (10 Hz update)."""
    abs_gated = loud[loud >= -70.0]
    if not len(abs_gated):
        return float("nan"), float("nan"), float("nan"), abs_gated
    stl_power = np.mean(10.0 ** (abs_gated / 10.0))
    rel_threshold = 10.0 * np.log10(max(stl_power, 1e-15)) - 20.0
    gated = abs_gated[abs_gated >= rel_threshold]
    if not len(gated):
        return float("nan"), float("nan"), float("nan"), gated
    p10, p95 = np.percentile(gated, [10, 95])
    return float(p95 - p10), float(p10), float(p95), gated


def waveform_envelope(x: np.ndarray, bins: int, start: int = 0, end: int | None = None):
    end = len(x) if end is None else end
    seg = x[start:end]
    edges = np.linspace(0, len(seg), bins + 1, dtype=np.int64)
    out = np.zeros((bins, 2, 3), dtype=np.float32)  # min, max, rms
    for i in range(bins):
        a, b = edges[i], edges[i + 1]
        if b <= a:
            b = min(a + 1, len(seg))
        block = seg[a:b]
        out[i, :, 0] = np.min(block, axis=0)
        out[i, :, 1] = np.max(block, axis=0)
        out[i, :, 2] = np.sqrt(np.mean(block * block, axis=0))
    times = (edges[:-1] + edges[1:]) * 0.5 / SR + start / SR
    return times, out


def log_frequency_spectrogram(x: np.ndarray, nfft: int = 4096, hop: int = 1024,
                              time_cols: int = 1400, log_rows: int = 620,
                              fmin: float = 20.0, fmax: float = 20000.0):
    """Mono windowed-FFT amplitude spectrogram, averaged in power for display."""
    from scipy.interpolate import interp1d

    mono = np.mean(x, axis=1)
    window = np.hanning(nfft).astype(np.float64)
    coherent_gain = np.sum(window)
    nframes = 1 + (len(mono) - nfft) // hop
    freq = np.fft.rfftfreq(nfft, 1.0 / SR)
    amp2 = np.empty((nframes, len(freq)), dtype=np.float32)
    for first in range(0, nframes, 128):
        last = min(first + 128, nframes)
        offsets = first * hop + hop * np.arange(last - first)[:, None] + np.arange(nfft)[None, :]
        spec = np.fft.rfft(mono[offsets] * window[None, :], axis=1)
        amp2[first:last] = ((np.abs(spec) * (2.0 / coherent_gain)) ** 2).astype(np.float32)
    edges = np.linspace(0, nframes, time_cols + 1, dtype=np.int64)
    small = np.empty((time_cols, amp2.shape[1]), dtype=np.float32)
    for i in range(time_cols):
        a, b = edges[i], edges[i + 1]
        if b <= a:
            b = a + 1
        small[i] = np.mean(amp2[a:b], axis=0)
    del amp2
    logf = np.linspace(np.log(fmin), np.log(fmax), log_rows)
    interp = interp1d(freq, np.sqrt(small).T, kind="linear", axis=0,
                      bounds_error=False, fill_value=0.0, assume_sorted=True)
    rows = interp(np.exp(logf)).T
    spec_db = 20.0 * np.log10(np.maximum(rows, 1e-7))
    times = (np.arange(time_cols) + 0.5) * DURATION / time_cols
    return times, np.exp(logf), spec_db.astype(np.float32), {
        "nfft": nfft, "hop": hop, "window": "Hann",
        "window_ms": nfft / SR * 1000.0, "hop_ms": hop / SR * 1000.0,
        "time_columns": time_cols, "log_frequency_rows": log_rows,
        "frequency_range_hz": [fmin, fmax],
    }


def third_octave_edges(center: float) -> tuple[float, float]:
    return center * 2.0 ** (-1.0 / 6.0), center * 2.0 ** (1.0 / 6.0)


THIRD_OCT = np.array([
    25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630,
    800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000,
    10000, 12500, 16000, 20000,
], dtype=float)

# Arrangement-informed display windows: analysis partitions, not detected
# section boundaries and not inherited measurements from an older master.
LTAS_WINDOWS = [
    ("W1", 0.0, 88.0, "opening cloud"),
    ("W2", 88.0, 208.0, "pointillism placement"),
    ("W3", 208.0, 336.0, "middle field"),
    ("W4", 336.0, 405.0, "study / spectral layers"),
    ("W5", 405.0, 488.0, "after programme-note turn"),
]


def welch_band_spectrum(x: np.ndarray, nperseg: int = 8192):
    from scipy.signal import welch
    mono = np.mean(x, axis=1)
    f, p = welch(mono, fs=SR, window="hann", nperseg=nperseg,
                 noverlap=nperseg // 2, detrend=False, scaling="density")
    df = f[1] - f[0]
    bands = []
    for fc in THIRD_OCT:
        lo, hi = third_octave_edges(fc)
        mask = (f >= lo) & (f < hi)
        bands.append(float(np.sum(p[mask]) * df) if np.any(mask) else np.nan)
    return f, p, np.array(bands)


def ltas_by_window(x: np.ndarray):
    curves = []
    for label, start, end, note in LTAS_WINDOWS:
        _, _, bands = welch_band_spectrum(x[int(start * SR):int(end * SR)])
        curves.append({"label": label, "start": start, "end": end, "note": note,
                       "band_power_db": _power_db(bands).tolist()})
    _, _, full = welch_band_spectrum(x)
    return curves, _power_db(full)


def windowed_features(x: np.ndarray, win_s: float = 15.0):
    """Non-overlapping full-band features for the spectral-reversal display."""
    from scipy.signal import welch
    rows, n = [], int(win_s * SR)
    for start in range(0, len(x), n):
        seg = x[start:start + n]
        if len(seg) < SR:
            continue
        mono = np.mean(seg, axis=1)
        f, p = welch(mono, fs=SR, window="hann", nperseg=min(8192, len(seg)),
                     noverlap=min(4096, len(seg) // 2), detrend=False, scaling="density")
        df = f[1] - f[0]
        total = float(np.sum(p) * df)
        low = float(np.sum(p[f < 120.0]) * df)
        centroid = float(np.sum(f * p) / max(np.sum(p), 1e-15))
        rms = float(np.sqrt(np.mean(mono * mono)))
        l, r = seg[:, 0], seg[:, 1]
        lc, rc = l - np.mean(l), r - np.mean(r)
        denom = float(np.sqrt(np.sum(lc * lc) * np.sum(rc * rc)))
        corr = float(np.sum(lc * rc) / denom) if denom > 0 else float("nan")
        rows.append({
            "start": start / SR, "end": (start + len(seg)) / SR,
            "rms_dbfs": _db(rms), "low120_percent": 100.0 * low / max(total, 1e-15),
            "centroid_hz": centroid, "correlation": corr,
        })
    return rows


def sliding_correlation(x: np.ndarray, win_s: float = 1.5, hop_s: float = 0.1):
    """Full-band Pearson r(L,R), 1.5 s rectangular windows, 100 ms hop."""
    n, hop = int(round(win_s * SR)), int(round(hop_s * SR))
    count = 1 + (len(x) - n) // hop
    starts = np.arange(count) * hop
    cs = np.vstack([np.zeros((1, 2)), np.cumsum(x, axis=0, dtype=np.float64)])
    cs2 = np.vstack([np.zeros((1, 2)), np.cumsum(x * x, axis=0, dtype=np.float64)])
    cslr = np.concatenate([np.zeros(1), np.cumsum(x[:, 0] * x[:, 1], dtype=np.float64)])
    s, s2 = cs[starts + n] - cs[starts], cs2[starts + n] - cs2[starts]
    slr = cslr[starts + n] - cslr[starts]
    mean = s / n
    var = s2 / n - mean * mean
    cov = slr / n - mean[:, 0] * mean[:, 1]
    denom = np.sqrt(np.maximum(var[:, 0], 0) * np.maximum(var[:, 1], 0))
    r = np.divide(cov, denom, out=np.full_like(cov, np.nan), where=denom > 1e-14)
    rms = np.sqrt(np.maximum((s2[:, 0] + s2[:, 1]) / (2 * n), 0))
    r[rms < 10 ** (-80 / 20)] = np.nan
    return starts / SR + win_s / 2.0, r


def goniometer_snapshots(x: np.ndarray, centers=(60.0, 270.0, 360.0, 410.0), win_s: float = 1.5):
    out, n = [], int(win_s * SR)
    for t in centers:
        mid = int(t * SR)
        a = max(0, mid - n // 2)
        seg = x[a:min(len(x), a + n)][::12]
        m = (seg[:, 0] + seg[:, 1]) / np.sqrt(2.0)
        s = (seg[:, 0] - seg[:, 1]) / np.sqrt(2.0)
        out.append({"center": t, "M": m.astype(np.float32), "S": s.astype(np.float32)})
    return out


def ffmpeg_ebur128(paths: list[Path]) -> dict | None:
    """Optional independent FFmpeg EBU R128 / true-peak cross-check."""
    try:
        import imageio_ffmpeg
    except Exception:
        return None
    import re
    import subprocess
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [exe, "-hide_banner", "-nostats"]
    for p in paths:
        cmd += ["-i", str(p)]
    chain = f"concat=n={len(paths)}:v=0:a=1," if len(paths) > 1 else ""
    cmd += ["-filter_complex", chain + "ebur128=peak=true", "-f", "null", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    summary = proc.stderr.rsplit("Summary:", 1)[-1]
    def grab(pattern):
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None
    result = {
        "integrated_lufs": grab(r"I:\s*(-?[0-9.]+)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*(-?[0-9.]+)\s*LU"),
        "true_peak_dbtp": grab(r"Peak:\s*(-?[0-9.]+)\s*dBFS"),
        "engine": "FFmpeg ebur128 (BS.1770 / EBU R128), decoded from the same supplied chunks",
    }
    return result if all(result[k] is not None for k in ("integrated_lufs", "lra_lu", "true_peak_dbtp")) else None


def analyse(paths: list[Path]) -> dict:
    import pyloudnorm as pyln

    x, chunk_meta = load_master(paths)
    print(f"Loaded {len(x)/SR:.3f} s from {len(paths)} file(s)", flush=True)
    sp_db, sp_idx, sp_ch = sample_peak(x)
    tp_db = true_peak_4x(x)
    print(f"Sample peak {sp_db:.3f} dBFS; 4x true peak {tp_db:.3f} dBTP", flush=True)
    integrated = float(pyln.Meter(SR).integrated_loudness(x))
    print(f"Integrated loudness {integrated:.3f} LUFS", flush=True)

    yk = k_weight(x)
    st_t, st_l = block_loudness(yk, SR, 3.0, 0.1)
    lra, p10, p95, lra_gated = loudness_range_from_short_term(st_l)
    _, st_l_pad = block_loudness(yk, SR, 3.0, 0.1, append_silence_s=1.5)
    lra_pad, p10_pad, p95_pad, _ = loudness_range_from_short_term(st_l_pad)
    print(f"Short-term LRA {lra:.3f} LU; with 1.5 s tail {lra_pad:.3f} LU", flush=True)
    del yk

    wt, we = waveform_envelope(x, 2400)
    z0, z1 = 395.0, 415.0  # 6:35–6:55, around the programme-note turn
    zt, ze = waveform_envelope(x, 1600, int(z0 * SR), int(z1 * SR))
    print("Spectrogram…", flush=True)
    spec_t, spec_f, spec_db, st_method = log_frequency_spectrogram(x)
    print("LTAS and 15 s features…", flush=True)
    ltas, ltas_full = ltas_by_window(x)
    features = windowed_features(x)
    print("Stereo correlation and goniometers…", flush=True)
    ct, cr = sliding_correlation(x)
    gons = goniometer_snapshots(x)
    ffmpeg_qc = ffmpeg_ebur128(paths)
    if ffmpeg_qc:
        print(f"FFmpeg cross-check: {ffmpeg_qc['integrated_lufs']:.1f} LUFS-I, "
              f"{ffmpeg_qc['lra_lu']:.1f} LU LRA, {ffmpeg_qc['true_peak_dbtp']:.1f} dBTP", flush=True)

    return {
        "identity": {
            "selected_master": MASTER_NAME, "drive_md5": MASTER_MD5,
            "drive_bytes": MASTER_BYTES, "chunks": chunk_meta,
            "frames_per_channel": len(x), "sample_rate": SR, "channels": 2,
            "duration_seconds": len(x) / SR,
            "pcm_float64_sha256": hashlib.sha256(np.ascontiguousarray(x).view(np.uint8)).hexdigest(),
            "pcm_note": "lossless libsndfile float64 decode; 24-bit PCM scaled by exact 2^23 divisor",
        },
        "measured": {
            "sample_peak_dbfs": sp_db, "sample_peak_frame": sp_idx,
            "sample_peak_channel": sp_ch, "sample_peak_seconds": sp_idx / SR,
            "true_peak_dbtp_4x": tp_db, "integrated_lufs": integrated,
            "short_term_lra_lu": lra, "short_term_lra_with_tail_lu": lra_pad,
            "lra_p10_lufs": p10, "lra_p95_lufs": p95,
            "lra_p10_with_tail_lufs": p10_pad, "lra_p95_with_tail_lufs": p95_pad,
            "short_term_count": len(st_l), "lra_gated_count": len(lra_gated),
            "ffmpeg_cross_check": ffmpeg_qc,
        },
        "documented": {
            "sample_peak_dbfs": DOC_SAMPLE_PEAK, "true_peak_dbtp": DOC_TRUE_PEAK,
            "integrated_lufs": DOC_INTEGRATED, "lra_lu": DOC_LRA,
        },
        "methods": {
            "waveform": "Per-bin sample min/max/RMS; 2400 bins full length; 1600 bins over 6:35–6:55.",
            "spectrogram": st_method,
            "loudness": "ITU-R BS.1770-4 K-weighting; 3.0 s blocks, 0.1 s hop; LRA per EBU Tech 3342 (absolute gate −70 LUFS, relative gate −20 LU, P10–P95).",
            "true_peak": "4× polyphase oversampling, Kaiser-window FIR (β = 8), maximum absolute value over both channels.",
            "ltas": "Welch PSD of arithmetic mono mix; 8192-sample Hann (185.8 ms), 50% overlap; integrated in 30 preferred 1/3-octave bands, 25 Hz–20 kHz.",
            "features": "Consecutive non-overlapping 15 s windows (final window retained if ≥1 s); Welch PSD, 8192-sample Hann at 44.1 kHz, 50% overlap; <120 Hz power share of arithmetic mono mix; power-weighted centroid; Pearson r(L,R).",
            "correlation": "Full-band Pearson r(L,R), 1.5 s rectangular windows, 0.1 s hop; windows with stereo RMS below −80 dBFS masked.",
            "goniometer": "1.5 s snapshots of all L/R samples, displayed every 12th sample; M = (L+R)/√2, S = (L−R)/√2.",
            "ltas_windows": LTAS_WINDOWS,
        },
        "arrays": {
            "wave_t": wt.astype(np.float32), "wave_env": we,
            "zoom_t": zt.astype(np.float32), "zoom_env": ze,
            "spec_t": spec_t.astype(np.float32), "spec_f": spec_f.astype(np.float32),
            "spec_db": spec_db,
            "short_term_t": st_t.astype(np.float32), "short_term_lufs": st_l.astype(np.float32),
            "short_term_lufs_with_tail": st_l_pad.astype(np.float32),
            "ltas_band_power_db": np.array([c["band_power_db"] for c in ltas], dtype=np.float32),
            "ltas_full_band_power_db": ltas_full.astype(np.float32),
            "corr_t": ct.astype(np.float32), "corr_r": cr.astype(np.float32),
            "gonio_M": np.array([g["M"] for g in gons], dtype=object),
            "gonio_S": np.array([g["S"] for g in gons], dtype=object),
            "gonio_centers": np.array([g["center"] for g in gons], dtype=np.float32),
        },
        "features": features,
        "ltas_windows": ltas,
    }


def save_cache(data: dict):
    CACHE.mkdir(parents=True, exist_ok=True)
    arrays = data.pop("arrays")
    with open(CACHE / "selected_master_analysis.json", "w") as f:
        json.dump(data, f, indent=2)
    np.savez_compressed(CACHE / "selected_master_arrays.npz", **arrays)
    data["arrays"] = arrays


def load_cache() -> dict:
    with open(CACHE / "selected_master_analysis.json") as f:
        data = json.load(f)
    z = np.load(CACHE / "selected_master_arrays.npz", allow_pickle=True)
    data["arrays"] = {k: z[k] for k in z.files}
    return data


def check_against_documented(data: dict) -> list[str]:
    m = data["measured"]
    ff = m.get("ffmpeg_cross_check") or {}
    checks = [
        ("duration", data["identity"]["duration_seconds"], DURATION, 0.0005, "s"),
        ("sample peak", m["sample_peak_dbfs"], DOC_SAMPLE_PEAK, 0.06, "dBFS"),
        ("true peak", ff.get("true_peak_dbtp", m["true_peak_dbtp_4x"]), DOC_TRUE_PEAK,
         0.06 if ff else 0.25, "dBTP"),
        ("integrated loudness", ff.get("integrated_lufs", m["integrated_lufs"]), DOC_INTEGRATED,
         0.06 if ff else 0.11, "LUFS"),
        ("loudness range", ff.get("lra_lu", m["short_term_lra_with_tail_lu"]), DOC_LRA,
         0.11 if ff else 0.35, "LU"),
    ]
    lines, ok = [], True
    for name, got, want, tol, unit in checks:
        delta = got - want
        passed = abs(delta) <= tol
        ok &= passed
        lines.append(f"{'PASS' if passed else 'FAIL'}  {name:20s} measured {got:9.3f} {unit:4s}  "
                     f"documented {want:8.3f}  Δ {delta:+.3f}")
    if not ok:
        raise ValueError("Audio does not reproduce the selected-master QC figures:\n" + "\n".join(lines))
    return lines

# ----------------------------------------------------------------------------
# Measured figures
# ----------------------------------------------------------------------------

def _mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "text.color": TEXT,
        "axes.labelcolor": MUTED, "axes.edgecolor": BORDER,
        "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.titlecolor": MUTED, "axes.titlesize": 7.4,
        "axes.labelsize": 6.8, "xtick.labelsize": 6.3, "ytick.labelsize": 6.3,
        "axes.linewidth": 0.55, "grid.color": GRID, "grid.linewidth": 0.45,
        "figure.facecolor": PANEL, "axes.facecolor": PANEL,
        "savefig.facecolor": PANEL, "legend.frameon": False,
    })
    return plt


def _clock(seconds, _pos=None):
    seconds = float(seconds)
    return f"{int(seconds // 60)}:{int(round(seconds % 60)):02d}"


def _style_time_axis(ax, step=60, ygrid=True):
    from matplotlib.ticker import FuncFormatter, MultipleLocator
    ax.xaxis.set_major_locator(MultipleLocator(step))
    ax.xaxis.set_major_formatter(FuncFormatter(_clock))
    ax.set_xlim(0, DURATION)
    if ygrid:
        ax.grid(axis="y", alpha=0.65)
    ax.tick_params(length=2.2, width=0.5, pad=1.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def _turn_line(ax, label=False):
    ax.axvline(405.0, color=PEACH, linewidth=0.7, linestyle=(0, (3, 2)), alpha=0.9)
    if label:
        ax.text(405.0 - 4, 0.955, "6:45 programme-note turn", transform=ax.get_xaxis_transform(),
                ha="right", va="top", fontsize=5.7, color=PEACH,
                bbox=dict(facecolor=BG, edgecolor="none", alpha=0.68, pad=0.7))


def _new_fig(w, h):
    plt = _mpl()
    return plt.figure(figsize=(w / 72.0, h / 72.0), dpi=220, facecolor=PANEL)


def _save(fig, name):
    FIGDIR.mkdir(parents=True, exist_ok=True)
    path = FIGDIR / name
    fig.savefig(path, dpi=220, facecolor=PANEL, transparent=False)
    _mpl().close(fig)
    return path


def waveform_figure(d, w, h):
    plt = _mpl()
    a = d["arrays"]
    fig = _new_fig(w, h)
    gs = fig.add_gridspec(2, 1, height_ratios=[2.15, 1.0], hspace=0.16,
                          left=0.048, right=0.991, top=0.875, bottom=0.13)
    ax = fig.add_subplot(gs[0])
    t, env = a["wave_t"], a["wave_env"]
    for ch, color, lab in ((0, TEAL, "Left"), (1, BLUE, "Right")):
        ax.fill_between(t, env[:, ch, 0], env[:, ch, 1], color=color, alpha=0.48,
                        linewidth=0, rasterized=True, label=lab)
        ax.plot(t, env[:, ch, 2], color=color, linewidth=0.35, alpha=0.85)
    _style_time_axis(ax)
    ax.set_ylim(-1.06, 1.06)
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    ax.set_ylabel("sample amplitude (FS)")
    ax.set_title("FULL MASTER  /  L/R sample min/max envelope + RMS  /  2,400 display bins",
                 loc="left", pad=3, fontweight="bold")
    _turn_line(ax, True)
    m = d["measured"]
    ax.axhline(10 ** (m["sample_peak_dbfs"] / 20), color=PEACH, linewidth=0.5, alpha=0.6)
    ax.axhline(-10 ** (m["sample_peak_dbfs"] / 20), color=PEACH, linewidth=0.5, alpha=0.6)
    ax.plot([m["sample_peak_seconds"]], [10 ** (m["sample_peak_dbfs"] / 20)], marker="v",
            markersize=3.2, color=PEACH, clip_on=False)
    ax.annotate(f"sample peak {m['sample_peak_dbfs']:.2f} dBFS @ {_clock(m['sample_peak_seconds'])}",
                xy=(m["sample_peak_seconds"], 10 ** (m["sample_peak_dbfs"] / 20)),
                xytext=(8, -2), textcoords="offset points", fontsize=5.8, color=PEACH)
    ax.legend(loc="upper right", fontsize=5.8, ncol=2, handlelength=1.2,
              bbox_to_anchor=(1.0, 1.16), borderaxespad=0)
    ax.tick_params(labelbottom=False)

    ax2 = fig.add_subplot(gs[1])
    zt, ze = a["zoom_t"], a["zoom_env"]
    for ch, color in ((0, TEAL), (1, BLUE)):
        ax2.fill_between(zt, ze[:, ch, 0], ze[:, ch, 1], color=color, alpha=0.5,
                         linewidth=0, rasterized=True)
        ax2.plot(zt, ze[:, ch, 2], color=color, linewidth=0.35, alpha=0.85)
    ax2.set_xlim(395, 415)
    ax2.set_ylim(-1.06, 1.06)
    ax2.set_yticks([-1, 0, 1])
    from matplotlib.ticker import FuncFormatter, MultipleLocator
    ax2.xaxis.set_major_locator(MultipleLocator(5))
    ax2.xaxis.set_major_formatter(FuncFormatter(_clock))
    ax2.grid(axis="y", alpha=0.65)
    ax2.tick_params(length=2.2, width=0.5, pad=1.5)
    for side in ("top", "right"):
        ax2.spines[side].set_visible(False)
    ax2.set_ylabel("FS")
    ax2.set_xlabel("zoom: 6:35–6:55 (mm:ss)  /  1,600 display bins")
    ax2.axvline(405.0, color=PEACH, linewidth=0.7, linestyle=(0, (3, 2)))
    ax2.set_title("TRANSIENT DETAIL AROUND THE PROGRAMME-NOTE TURN",
                  loc="left", pad=2, fontweight="bold")
    return _save(fig, "01_waveform.png")


def spectrogram_figure(d, w, h):
    plt = _mpl()
    a = d["arrays"]
    fig = _new_fig(w, h)
    ax = fig.add_axes([0.052, 0.145, 0.878, 0.70])
    im = ax.imshow(a["spec_db"], origin="lower", aspect="auto", extent=[0, DURATION, 0, 1],
                   cmap="magma", vmin=-85, vmax=0, interpolation="bilinear", rasterized=True)
    f = a["spec_f"]
    ticks = [20, 50, 100, 120, 200, 500, 1000, 2000, 5000, 10000, 20000]
    pos = [np.log(v / f[0]) / np.log(f[-1] / f[0]) for v in ticks]
    ax.set_yticks(pos)
    ax.set_yticklabels(["20", "50", "100", "120", "200", "500", "1k", "2k", "5k", "10k", "20k"])
    _style_time_axis(ax, ygrid=False)
    ax.set_ylabel("frequency (Hz, log)")
    ax.set_xlabel("time (mm:ss)")
    ax.set_title("LOG-FREQUENCY SPECTROGRAM  /  arithmetic mono  /  Hann 4,096 (92.9 ms), hop 1,024 (23.2 ms)",
                 loc="left", pad=3, fontweight="bold")
    _turn_line(ax, True)
    y120 = np.log(120 / f[0]) / np.log(f[-1] / f[0])
    ax.axhline(y120, color=TEAL, linewidth=0.55, linestyle=(0, (2, 2)), alpha=0.8)
    ax.text(4, y120 + 0.018, "120 Hz analysis boundary", fontsize=5.5, color=TEAL)
    cb = fig.colorbar(im, ax=ax, fraction=0.022, pad=0.008, ticks=[-80, -60, -40, -20, 0])
    cb.ax.tick_params(labelsize=5.6, length=1.8, width=0.45, pad=1)
    cb.set_label("windowed FFT amplitude (dBFS)", fontsize=6.0, color=MUTED, labelpad=2)
    cb.outline.set_linewidth(0.4)
    return _save(fig, "02_spectrogram.png")


def loudness_figure(d, w, h):
    plt = _mpl()
    a, m = d["arrays"], d["measured"]
    fig = _new_fig(w, h)
    gs = fig.add_gridspec(2, 1, height_ratios=[2.0, 1.0], hspace=0.55,
                          left=0.105, right=0.975, top=0.86, bottom=0.14)
    ax = fig.add_subplot(gs[0])
    t = a["short_term_t"] + 1.5
    loud = a["short_term_lufs"]
    shown = np.where(loud >= -70, loud, np.nan)
    ax.plot(t, shown, color=TEAL, linewidth=0.75)
    ax.fill_between(t, -70, shown, color=TEAL, alpha=0.13, linewidth=0)
    ax.axhline(DOC_INTEGRATED, color=PEACH, linewidth=0.75, linestyle=(0, (3, 2)))
    ax.text(5, DOC_INTEGRATED + 1.4, f"integrated {DOC_INTEGRATED:.1f} LUFS", fontsize=5.8, color=PEACH)
    _turn_line(ax)
    _style_time_axis(ax)
    ax.set_ylim(-70, 0)
    ax.set_yticks([-60, -40, -20, 0])
    ax.set_ylabel("short-term loudness (LUFS)")
    ax.set_title("3 s SHORT-TERM LOUDNESS  /  K-weighted, 0.1 s hop", loc="left", pad=3, fontweight="bold")
    ax.tick_params(labelbottom=False)

    ax2 = fig.add_subplot(gs[1])
    loud_for_lra = a["short_term_lufs_with_tail"]
    gated = loud_for_lra[loud_for_lra >= -70]
    stl_power = np.mean(10 ** (gated / 10))
    rel = 10 * np.log10(stl_power) - 20
    gated = gated[gated >= rel]
    bins = np.arange(-60, 1, 2)
    ax2.hist(gated, bins=bins, color=BLUE, alpha=0.75, edgecolor=PANEL, linewidth=0.25)
    p10, p95 = m["lra_p10_with_tail_lufs"], m["lra_p95_with_tail_lufs"]
    ax2.axvline(p10, color=PEACH, linewidth=0.75, linestyle=(0, (3, 2)))
    ax2.axvline(p95, color=PEACH, linewidth=0.75, linestyle=(0, (3, 2)))
    ax2.text(p10 - 0.6, 0.94, f"P10 {p10:.1f}", transform=ax2.get_xaxis_transform(),
             ha="right", va="top", fontsize=5.5, color=PEACH)
    ax2.text(p95 + 0.6, 0.94, f"P95 {p95:.1f}", transform=ax2.get_xaxis_transform(),
             ha="left", va="top", fontsize=5.5, color=PEACH)
    ax2.set_xlim(-60, 0)
    ax2.set_yticks([])
    ax2.set_xlabel("gated 3 s loudness distribution (LUFS)  /  LRA = P95 − P10")
    ax2.tick_params(length=2.0, width=0.5, pad=1.2)
    for side in ("top", "right", "left"):
        ax2.spines[side].set_visible(False)
    return _save(fig, "03_loudness.png")


def rate_laws_figure(w, h):
    plt = _mpl()
    fig = _new_fig(w, h)
    ax = fig.add_axes([0.12, 0.17, 0.83, 0.65])
    e = np.linspace(0, 1, 200)
    ax.plot(e, 2 + 14 * e, color=TEAL, linewidth=1.2, label="05  2 + 14E")
    ax.plot(e, 0.7 + 7 * e, color=BLUE, linewidth=1.2, label="08  0.7 + 7E")
    ax.plot(e, 0.45 + 2.4 * (1 - e), color=PEACH, linewidth=1.2, label="09  0.45 + 2.4(1−E)")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 16)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_yticks([0, 4, 8, 12, 16])
    ax.grid(alpha=0.6)
    ax.tick_params(length=2.0, width=0.5, pad=1.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("normalized source energy  E(t)")
    ax.set_ylabel("events / second")
    ax.set_title("ORIGINAL EVENT-RATE LAWS", loc="left", pad=3, fontweight="bold")
    ax.legend(loc="upper left", fontsize=5.5, handlelength=1.3, borderaxespad=0.1)
    return _save(fig, "04_rate_laws.png")


def random_walk_figure(w, h):
    plt = _mpl()
    fig = _new_fig(w, h)
    gs = fig.add_gridspec(1, 2, wspace=0.28, left=0.07, right=0.985, top=0.77, bottom=0.20)
    rng = np.random.default_rng(20261106)
    n = 200
    for col, (title, start, sigma, lo, hi, color, fmt) in enumerate([
        ("PLAYBACK-RATE WALK", 1.0, 0.065, 0.55, 1.70, BLUE, "%.2f×"),
        ("STEREO-PAN WALK", 0.0, 0.16, -0.95, 0.95, PURPLE, "%+.2f"),
    ]):
        ax = fig.add_subplot(gs[col])
        for k in range(3):
            steps = rng.normal(0, sigma, n)
            path = np.clip(start + np.cumsum(steps), lo, hi)
            ax.plot(np.arange(n), path, linewidth=0.65, alpha=0.9 - 0.18 * k, color=color)
        ax.axhline(lo, color=MUTED, linewidth=0.5, linestyle=(0, (2, 2)))
        ax.axhline(hi, color=MUTED, linewidth=0.5, linestyle=(0, (2, 2)))
        ax.set_xlim(0, n - 1)
        ax.set_ylim(lo - 0.12 * (hi - lo), hi + 0.12 * (hi - lo))
        ax.set_yticks([lo, start, hi])
        ax.set_yticklabels([fmt % lo, fmt % start, fmt % hi])
        ax.set_xticks([0, 100, 200])
        ax.grid(alpha=0.45)
        ax.tick_params(length=1.8, width=0.45, pad=1.2)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_title(title, loc="left", pad=2, fontweight="bold", fontsize=6.5)
        ax.set_xlabel("grain index  k")
    fig.text(0.07, 0.94, "ILLUSTRATIVE REALIZATIONS  /  documented step laws and bounds  /  seed 20261106",
             fontsize=6.7, color=MUTED, fontweight="bold")
    fig.text(0.07, 0.075,
             "x[k+1] = clip(x[k] + ε[k], bounds),  ε ~ Normal(0, σ²)  •  rate σ = 0.065  •  pan σ = 0.16  •  not the original render’s control data",
             fontsize=5.7, color=MUTED)
    return _save(fig, "05_random_walks.png")


def ltas_figure(d, w, h):
    plt = _mpl()
    fig = _new_fig(w, h)
    ax = fig.add_axes([0.075, 0.19, 0.90, 0.62])
    colors = [TEAL, BLUE, PURPLE, PEACH, RED]
    curves = d["ltas_windows"]
    arr = d["arrays"]["ltas_band_power_db"]
    ax.axvspan(20, 120, color=TEAL, alpha=0.045, linewidth=0)
    for c, color in zip(curves, colors):
        ax.plot(THIRD_OCT, c["band_power_db"], color=color, linewidth=0.85,
                label=f"{c['label']}  {_clock(c['start'])}–{_clock(c['end'])}")
    ax.plot(THIRD_OCT, d["arrays"]["ltas_full_band_power_db"], color=TEXT,
            linewidth=1.0, linestyle=(0, (3, 2)), label="FULL MASTER")
    ax.axvline(120, color=TEAL, linewidth=0.6, linestyle=(0, (2, 2)))
    ax.text(120, 0.98, " 120 Hz", transform=ax.get_xaxis_transform(), fontsize=5.6,
            color=TEAL, va="top")
    ax.set_xscale("log")
    ax.set_xlim(22, 22000)
    ax.set_ylim(-90, -5)
    ax.set_yticks([-80, -60, -40, -20])
    from matplotlib.ticker import FuncFormatter
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:g}k" if v >= 1000 else f"{v:g}"))
    ax.grid(alpha=0.55, which="both")
    ax.tick_params(length=2.0, width=0.45, pad=1.3)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("preferred 1/3-octave band center (Hz, log)")
    ax.set_ylabel("band power (dB re. full scale)")
    ax.set_title("LONG-TERM AVERAGE SPECTRUM  /  Welch 8,192-sample Hann (185.8 ms), 50% overlap",
                 loc="left", pad=3, fontweight="bold")
    ax.legend(loc="lower left", fontsize=5.1, ncol=3, handlelength=1.2,
              columnspacing=0.9, borderaxespad=0.1)
    return _save(fig, "06_ltas.png")


def spectral_features_figure(d, w, h):
    plt = _mpl()
    rows = d["features"]
    t = np.array([(r["start"] + r["end"]) / 2 for r in rows])
    low = np.array([r["low120_percent"] for r in rows])
    cent = np.array([r["centroid_hz"] for r in rows])
    fig = _new_fig(w, h)
    gs = fig.add_gridspec(2, 1, hspace=0.16, left=0.075, right=0.985, top=0.84, bottom=0.17)
    ax = fig.add_subplot(gs[0])
    ax.plot(t, low, color=TEAL, linewidth=0.9)
    ax.fill_between(t, 0, low, color=TEAL, alpha=0.16, linewidth=0)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 50, 100])
    ax.set_ylabel("<120 Hz power (%)")
    _style_time_axis(ax)
    _turn_line(ax, True)
    ax.tick_params(labelbottom=False)
    ax.set_title("15 s WINDOW FEATURES  /  measured on the selected master  /  final 8 s window retained",
                 loc="left", pad=3, fontweight="bold")
    ax2 = fig.add_subplot(gs[1])
    ax2.plot(t, cent, color=PEACH, linewidth=0.9)
    ax2.set_yscale("log")
    ax2.set_ylim(50, 10000)
    ax2.set_yticks([100, 1000, 10000])
    ax2.set_yticklabels(["100", "1k", "10k"])
    ax2.set_ylabel("centroid (Hz, log)")
    ax2.set_xlabel("window centre (mm:ss)")
    _style_time_axis(ax2)
    _turn_line(ax2)
    return _save(fig, "07_spectral_features.png")


def correlation_figure(d, w, h):
    plt = _mpl()
    a = d["arrays"]
    fig = _new_fig(w, h)
    ax = fig.add_axes([0.065, 0.22, 0.92, 0.57])
    t, r = a["corr_t"], a["corr_r"]
    ax.plot(t, r, color=BLUE, linewidth=0.55)
    ax.axhline(0, color=MUTED, linewidth=0.45, alpha=0.7)
    ax.set_ylim(-1.05, 1.05)
    ax.set_yticks([-1, 0, 1])
    ax.set_ylabel("Pearson r(L,R)")
    _style_time_axis(ax)
    _turn_line(ax)
    ax.set_title("SLIDING INTERCHANNEL CORRELATION  /  full band  /  1.5 s rectangular windows, 0.1 s hop",
                 loc="left", pad=3, fontweight="bold")
    return _save(fig, "08_correlation.png")


def goniometer_figure(d, w, h):
    plt = _mpl()
    a = d["arrays"]
    fig = _new_fig(w, h)
    centers = a["gonio_centers"]
    colors = [TEAL, BLUE, PURPLE, PEACH]
    for i, (center, color) in enumerate(zip(centers, colors)):
        ax = fig.add_axes([0.035 + i * 0.247, 0.17, 0.20, 0.60])
        m, s = a["gonio_M"][i], a["gonio_S"][i]
        norm = max(float(np.max(np.abs(m))), float(np.max(np.abs(s))), 1e-9)
        ax.scatter(s / norm, m / norm, s=0.35, color=color, alpha=0.22,
                   linewidths=0, rasterized=True)
        theta = np.linspace(0, 2 * np.pi, 200)
        ax.plot(np.cos(theta), np.sin(theta), color=BORDER, linewidth=0.5)
        ax.plot([-1, 1], [-1, 1], color=BORDER, linewidth=0.35, alpha=0.7)
        ax.plot([-1, 1], [1, -1], color=BORDER, linewidth=0.35, alpha=0.7)
        ax.text(0.72, 0.72, "R", fontsize=4.8, color=MUTED)
        ax.text(-0.78, 0.72, "L", fontsize=4.8, color=MUTED)
        ax.text(0.02, 0.90, "+M", fontsize=4.5, color=MUTED)
        ax.text(0.86, -0.06, "+S", fontsize=4.5, color=MUTED)
        ax.set_xlim(-1.12, 1.12)
        ax.set_ylim(-1.12, 1.12)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        ax.set_title(_clock(center), fontsize=6.3, color=color, pad=1.5, fontweight="bold")
    fig.text(0.035, 0.94, "GONIOMETER SNAPSHOTS  /  1.5 s  /  M vertical, S horizontal  /  each normalized to its own maximum",
             fontsize=6.5, color=MUTED, fontweight="bold")
    return _save(fig, "09_goniometers.png")


def build_figures(d) -> dict:
    return {
        "waveform": waveform_figure(d, 1114.55, 140),
        "spectrogram": spectrogram_figure(d, 732, 190),
        "loudness": loudness_figure(d, 366.55, 190),
        "rate_laws": rate_laws_figure(262, 150),
        "random_walks": random_walk_figure(562, 100),
        "ltas": ltas_figure(d, 532, 150),
        "features": spectral_features_figure(d, 532, 100),
        "correlation": correlation_figure(d, 532, 70),
        "goniometers": goniometer_figure(d, 532, 65),
    }


# ----------------------------------------------------------------------------
# Two-page PDF composition (A3 landscape)
# ----------------------------------------------------------------------------

class BonusPDF:
    def __init__(self, path: Path):
        from reportlab.pdfgen import canvas as rl_canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        font_dir = Path("/usr/share/fonts/truetype/dejavu")
        if not font_dir.exists():
            import matplotlib
            font_dir = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
        for name, file in [
            ("DVS", "DejaVuSans.ttf"), ("DVS-B", "DejaVuSans-Bold.ttf"),
            ("DVS-M", "DejaVuSansMono.ttf"), ("DVS-MB", "DejaVuSansMono-Bold.ttf"),
        ]:
            pdfmetrics.registerFont(TTFont(name, str(font_dir / file)))
        self.c = rl_canvas.Canvas(str(path), pagesize=(PAGE_W, PAGE_H), pageCompression=1)
        self.c.setTitle("Cavitation | Technical diagrams — supplementary bonus")
        self.c.setAuthor("Anonymous")
        self.c.setSubject("Supplementary bonus technical diagrams: measured selected-master analysis, arrangement placements and original stem methods")
        self.c.setKeywords("anonymous, supplementary bonus, fixed media, stereo, stochastic, Xenakis competition")
        self.c.setCreator("Anonymous")

    @staticmethod
    def y(top):
        return PAGE_H - top

    def text(self, x, top, value, size=9, color=TEXT, font="DVS", align="left"):
        c = self.c
        c.setFont(font, size)
        c.setFillColor(color)
        baseline = PAGE_H - top - size * 0.82
        if align == "right":
            c.drawRightString(x, baseline, value)
        elif align == "center":
            c.drawCentredString(x, baseline, value)
        else:
            c.drawString(x, baseline, value)

    def wrap(self, x, top, value, max_width, size=9, color=TEXT, font="DVS",
             leading=None, max_lines=None):
        from reportlab.pdfbase import pdfmetrics
        words = value.split()
        lines, current = [], ""
        for word in words:
            trial = word if not current else current + " " + word
            if pdfmetrics.stringWidth(trial, font, size) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        if max_lines:
            lines = lines[:max_lines]
        leading = leading or size * 1.28
        for i, line in enumerate(lines):
            self.text(x, top + i * leading, line, size, color, font)
        return len(lines) * leading

    def rect(self, x, top, w, h, fill=PANEL, stroke=BORDER, radius=2.0, line_width=0.6):
        c = self.c
        c.setLineWidth(line_width)
        c.setStrokeColor(stroke)
        c.setFillColor(fill)
        if radius:
            c.roundRect(x, PAGE_H - top - h, w, h, radius, stroke=1, fill=1)
        else:
            c.rect(x, PAGE_H - top - h, w, h, stroke=1, fill=1)

    def line(self, x1, top1, x2, top2, color=BORDER, width=0.6, dash=None):
        c = self.c
        c.setStrokeColor(color)
        c.setLineWidth(width)
        c.setDash(dash or [])
        c.line(x1, PAGE_H - top1, x2, PAGE_H - top2)
        c.setDash([])

    def image(self, path, x, top, w, h):
        self.c.drawImage(str(path), x, PAGE_H - top - h, width=w, height=h,
                         preserveAspectRatio=False, mask="auto")

    def background(self):
        self.c.setFillColor(BG)
        self.c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)

    def header(self, page_no, title, subtitle):
        self.text(38, 27.5, "CAVITATION", 23, TEXT, "DVS-B")
        self.text(39, 57.9, "TECHNICAL DIAGRAMS  /  SUPPLEMENTARY BONUS  •  ANONYMOUS  •  NOT A REQUIRED SUBMISSION DOCUMENT",
                  8, TEAL, "DVS-B")
        self.text(1152.5, 34.6, f"{page_no:02d}  /  02", 11, TEAL, "DVS-M", "right")
        self.text(38, 97.6, title, 19, TEXT, "DVS-B")
        self.text(38, 125.2, subtitle, 9, MUTED)
        self.line(38, 145, CONTENT_R, 145, BORDER, 0.6)

    def footer(self, page_no, source_line):
        self.line(38, 808, CONTENT_R, 808, BORDER, 0.55)
        self.text(38, 816.6, source_line, 6.3, MUTED)
        self.text(1152.5, 816.6, f"{page_no:02d} / 02", 7, MUTED, "DVS-M", "right")

    def section(self, number, title, top, right=None, left=38):
        self.text(left, top, f"{number}  /  {title}", 11, TEXT, "DVS-B")
        if right:
            self.text(CONTENT_R, top + 1.5, right, 7.2, MUTED, "DVS-B", "right")

    def kpi_cards(self, top=155, h=64):
        labels = [
            ("DURATION", "08:08.000", "488 s • within 7–15 min rule"),
            ("FORMAT", "44.1 kHz / 24-bit", "stereo signed PCM WAV"),
            ("SAMPLE PEAK", "−1.71 dBFS", "selected master"),
            ("TRUE PEAK", "−1.5 dBTP", "4× oversampled QC"),
            ("INTEGRATED", "−23.6 LUFS", "ITU-R BS.1770-4"),
            ("RANGE", "13.2 LU", "EBU Tech 3342 LRA"),
        ]
        gap = 12.0
        w = (CONTENT_R - MARGIN - gap * (len(labels) - 1)) / len(labels)
        for i, (label, value, note) in enumerate(labels):
            x = MARGIN + i * (w + gap)
            self.rect(x, top, w, h, PANEL, BORDER)
            self.text(x + 11, top + 9, label, 7.2, MUTED, "DVS-B")
            self.text(x + 11, top + 25.5, value, 14.2, TEAL if i < 2 else TEXT, "DVS-B")
            self.text(x + 11, top + 46, note, 6.6, MUTED)

    def arrangement_timeline(self, top=666, h=120):
        self.rect(MARGIN, top, CONTENT_R - MARGIN, h, PANEL, BORDER)
        x0, x1 = 250.0, 1140.0
        t0, t1 = top + 8, top + 94

        def tx(t):
            return x0 + (x1 - x0) * t / DURATION

        lanes = [
            ("Source-derived granular cloud", [(6, 62, TEAL, "0:06–1:02")]),
            ("Brownian-labeled drift", [(68, 157, BLUE, "1:08–2:37")]),
            ("Inverse-density pointillism", [(88, 208, PURPLE, "1:28–3:28")]),
            ("Markov-labeled mutation", [(208, 240, PEACH, "3:28–4:00")]),
            ("Underlying through-layer", [(108, 269, MUTED, "1:48–4:29")]),
            ("Toy + waterphone gestures", [(244, 276, GREEN, "4:04–4:36")]),
            ("Stochastic study + spectral layer", [(336, 372, BLUE, "5:36–6:12"),
                                                   (352, 420, PURPLE, "5:52–7:00")]),
            ("Discharge / composite / late waterphone", [(408, 444, PEACH, "6:48–7:24"),
                                                          (438, 478, MUTED, "7:18–7:58"),
                                                          (468, 482, TEAL, "7:48–8:02")]),
        ]
        lane_h = 10.6
        for i, (label, segments) in enumerate(lanes):
            y = t0 + i * lane_h
            self.text(49, y + 0.7, label, 7.0, TEXT)
            for start, end, color, time_label in segments:
                xa, xb = tx(start), tx(end)
                self.c.setFillColor(color)
                self.c.setFillAlpha(0.30)
                self.c.setStrokeColor(color)
                self.c.setStrokeAlpha(0.95)
                self.c.setLineWidth(0.65)
                self.c.roundRect(xa, PAGE_H - y - 7.3, max(xb - xa, 1.5), 7.3, 1.4, stroke=1, fill=1)
                self.c.setFillAlpha(1)
                self.c.setStrokeAlpha(1)
                if xb - xa > 53:
                    self.text((xa + xb) / 2, y + 1.25, time_label, 5.6, TEXT, "DVS-M", "center")
            if i == 2:
                xjoin = tx(95)  # two contiguous clips joined at 1:35
                self.line(xjoin, y - 0.4, xjoin, y + 7.6, TEXT, 0.55, [1.5, 1.5])
        # Programme-note landmark; not a detected onset.
        xt = tx(405)
        self.line(xt, t0 - 3, xt, top + 96, PEACH, 0.8, [3, 2])
        self.text(xt - 4, t0 - 4.0, "~6:45 PROGRAMME-NOTE TURN", 5.9, PEACH, "DVS-B", "right")
        # Time axis.
        self.line(x0, top + 101, x1, top + 101, BORDER, 0.6)
        for tick in [0, 60, 120, 180, 240, 300, 360, 420, 488]:
            x = tx(tick)
            self.line(x, top + 99.5, x, top + 103, MUTED, 0.5)
            self.text(x, top + 106.5, _clock(tick), 6.1, MUTED, "DVS-M", "center")
        self.text(x0, top + 115.2, "bars = documented region-object placement; labels preserve source precision and anonymity",
                  5.9, MUTED)

    def flow_block(self, x, top, w, h, kicker, title, lines, color):
        self.rect(x, top, w, h, PANEL, BORDER)
        self.c.setFillColor(color)
        self.c.rect(x, PAGE_H - top - 3, w, 3, stroke=0, fill=1)
        self.text(x + 10, top + 11, kicker, 6.6, color, "DVS-B")
        self.text(x + 10, top + 25, title, 8.4, TEXT, "DVS-B")
        for i, line in enumerate(lines):
            self.text(x + 10, top + 40 + i * 10.1, line, 6.4, MUTED)

    def arrow(self, x1, x2, top):
        self.line(x1 + 3, top, x2 - 5, top, MUTED, 0.8)
        c = self.c
        c.setFillColor(MUTED)
        y = PAGE_H - top
        path = c.beginPath()
        path.moveTo(x2, y)
        path.lineTo(x2 - 6, y + 3)
        path.lineTo(x2 - 6, y - 3)
        path.close()
        c.drawPath(path, stroke=0, fill=1)

    def parameter_card(self, x, top, w, h, title, law, details, color):
        self.rect(x, top, w, h, PANEL, BORDER)
        self.c.setFillColor(color)
        self.c.rect(x, PAGE_H - top - h, 2.5, h, stroke=0, fill=1)
        self.text(x + 10, top + 7, title, 7.0, color, "DVS-B")
        self.text(x + 10, top + 19.5, law, 7.6, TEXT, "DVS-M")
        for i, line in enumerate(details):
            self.text(x + 10, top + 32 + i * 8.3, line, 5.9, MUTED)

    def evidence_panel(self, x, top, w, h, measured):
        self.rect(x, top, w, h, PANEL, BORDER)
        ff = measured.get("ffmpeg_cross_check")
        if ff:
            qc = (f"FFmpeg EBU R128 cross-check gives {ff['integrated_lufs']:.1f} LUFS-I, "
                  f"{ff['lra_lu']:.1f} LU LRA and {ff['true_peak_dbtp']:.1f} dBTP")
        else:
            qc = (f"independent analysis gives {measured['integrated_lufs']:.2f} LUFS-I, "
                  f"{measured['short_term_lra_with_tail_lu']:.2f} LU LRA and a 4× true-peak estimate "
                  f"of {measured['true_peak_dbtp_4x']:.2f} dBTP")
        rows = [
            ("MEASURED", TEAL,
             f"All measured panels use the selected delivered master (Drive md5 {MASTER_MD5[:8]}…, {MASTER_BYTES:,} bytes). "
             f"Identity gate: exact 488.000 s / {NFRAMES:,} frames per channel / 44.1 kHz stereo; "
             f"sample peak {measured['sample_peak_dbfs']:.2f} dBFS. {qc}. KPI row retains the documented QC values."),
            ("PLACEMENT", BLUE,
             "Page 1 bars are documented Logic region objects, not detected onsets or a complete mix inventory. Fades, automation, source silence and processing can move audible boundaries. The stochastic-study label does not establish dynamic stochastic synthesis."),
            ("ORIGINAL STEM", PURPLE,
             "Rate laws, grain/event counts, seeds and random-walk bounds describe the original generated stems, not final in-mix event rates. Later editing, Backmask / Stride FX variation, layering and mix automation are not reconstructed; no GENDYN implementation is claimed."),
            ("INTERPRETATION", PEACH,
             "The ~6:45 turn is a programme-note landmark, not a detected threshold. Morphological language is interpretive. The LTAS windows W1–W5 are arrangement-informed display partitions, not asserted formal boundaries or measurements inherited from an older master."),
        ]
        row_top = top + 8
        for label, color, body in rows:
            self.c.setFillColor(color)
            self.c.roundRect(x + 10, PAGE_H - row_top - 11, 75, 11, 2, stroke=0, fill=1)
            self.text(x + 47.5, row_top + 1.0, label, 6.0, BG, "DVS-B", "center")
            used = self.wrap(x + 96, row_top, body, w - 108, size=6.25, color=MUTED, leading=7.75)
            row_top += max(used + 4.5, 29)
        self.text(x + 10, top + h - 23,
                  "PLAYBACK  •  full-range discrete L/R  •  no mono summing  •  no normalization, compression or added processing",
                  5.9, MUTED, "DVS-B")
        self.text(x + 10, top + h - 13,
                  "BONUS ONLY  •  Does not replace the required program note, checklist or submission form  •  no artist, prior-work or source-library identifiers",
                  5.9, TEAL, "DVS-B")

    def save(self):
        self.c.showPage()
        self.c.save()


def render_pdf(d, figs, out_path: Path):
    pdf = BonusPDF(out_path)

    # ---------------------------------------------------------------- page 1
    pdf.background()
    pdf.header(1, "The work in time",
               "Measured selected master, documented arrangement placements and verified delivery facts  /  08:08 fixed-media stereo")
    pdf.kpi_cards()
    pdf.section("01", "MEASURED MASTER / WAVEFORM + LEVEL", 240,
                "MEASURED  •  44.1 kHz  •  SIGNED 24-BIT  •  LINEAR AMPLITUDE")
    pdf.rect(MARGIN, 260, CONTENT_R - MARGIN, 140, PANEL, BORDER)
    pdf.image(figs["waveform"], MARGIN, 260, CONTENT_R - MARGIN, 140)
    pdf.section("02", "SPECTRUM + LOUDNESS", 418,
                "MEASURED  •  WINDOW / HOP / UNITS SHOWN IN EACH PANEL")
    pdf.rect(MARGIN, 438, 732, 190, PANEL, BORDER)
    pdf.image(figs["spectrogram"], MARGIN, 438, 732, 190)
    pdf.rect(786, 438, CONTENT_R - 786, 190, PANEL, BORDER)
    pdf.image(figs["loudness"], 786, 438, CONTENT_R - 786, 190)
    pdf.section("03", "ARRANGEMENT PLACEMENT", 646,
                "REGION OBJECTS ≠ AUDIBLE DURATION  •  ~6:45 = PROGRAMME-NOTE LANDMARK")
    pdf.arrangement_timeline()
    pdf.footer(1, "Sources: selected Cavitation.wav; Logic session audit, 29 Nov 2026; current program & technical notes. "
                  "Measured curves are not schematic; placements are not detected onsets.")

    # ---------------------------------------------------------------- page 2
    pdf.c.showPage()
    pdf.background()
    pdf.header(2, "From source energy to sound",
               "Original generative systems  /  measured spectral & stereo evidence  /  original stems subsequently edited & processed")
    pdf.section("01", "ORIGINAL GENERATIVE MATERIALS", 155,
                "ORIGINAL STEM PARAMETERS  •  SUBSEQUENTLY EDITED", left=38)
    top, h = 175, 98
    pdf.rect(MARGIN, top, CONTENT_R - MARGIN, h, PANEL, BORDER)
    blocks = [
        (38, 250, "SOURCE / ANALYSIS", "Original recording", [
            "mono downmix • RMS in 100 ms frames",
            "Gaussian smoothing σ = 3 frames",
            "percentile-normalized per stem"], TEAL),
        (306, 200, "CONTROL ENVELOPE", "E(t) ∈ [0,1]", [
            "05: Q10 / Q93 • 08: Q10 / Q94",
            "clip + linear interpolation",
            "shared concept, different normalization"], BLUE),
        (524, 360, "ORIGINAL GENERATIVE ENGINES", "05 grains • 08 drift • 09 pointillism", [
            "inhomogeneous Poisson-style waiting times",
            "bounded Gaussian walks in playback rate and pan",
            "inverse-energy resonant events"], PURPLE),
        (902, 250, "LATER ARTISTIC WORK", "Placement • editing • processing • mix", [
            "region placement documented separately",
            "Backmask / Stride FX on pointillism variant",
            "final chain not reconstructed from the WAV"], PEACH),
    ]
    for x, w, kicker, title, lines, color in blocks:
        pdf.flow_block(x, 187, w, 74, kicker, title, lines, color)
    for xa, xb in [(288, 306), (506, 524), (884, 902)]:
        pdf.arrow(xa, xb, 224)

    pdf.section("02", "ORIGINAL EVENT-RATE LAWS", 293,
                "DOCUMENTED SOURCE-STEM MODELS  •  NOT MASTER EVENT COUNTS", left=38)
    pdf.section("03", "MEASURED SPECTRAL EVIDENCE", 293,
                "SELECTED MASTER  •  DISPLAY WINDOWS W1–W5", left=620)
    pdf.rect(MARGIN, 315, 262, 150, PANEL, BORDER)
    pdf.image(figs["rate_laws"], MARGIN, 315, 262, 150)
    pdf.parameter_card(318, 315, 282, 48, "05 / SOURCE-DERIVED GRANULAR CLOUD",
                       "λ₀₅(t) = 2 + 14 E₀₅(t)  events/s", [
                           "1,295 grains • 18–105 ms • speed 0.65–1.70×",
                           "seed 194812 • source offset σ 0.7 s • pan U[−1,+1]"], TEAL)
    pdf.parameter_card(318, 366, 282, 48, "08 / BROWNIAN LIQUID DRIFT",
                       "λ₀₈(t) = 0.7 + 7 E₀₈(t)  events/s", [
                           "608 grains • 35–150 ms • rate walk [0.55, 1.70]",
                           "seed 20261106 • pan walk [−0.95,+0.95] • offset σ 0.35 s"], BLUE)
    pdf.parameter_card(318, 417, 282, 48, "09 / INVERSE-DENSITY POINTILLISM",
                       "λ₀₉(t) = 0.45 + 2.4 [1 − E(t)]  events/s", [
                           "456 events • 100–550 ms • f₀ = 223…997 Hz (six values)",
                           "seed 20261106 • log-frequency σ 0.045 octave • ≈50% source grains"], PEACH)
    pdf.rect(620, 315, CONTENT_R - 620, 150, PANEL, BORDER)
    pdf.image(figs["ltas"], 620, 315, CONTENT_R - 620, 150)

    pdf.section("04", "CORRELATED DRIFT / BOUNDED RANDOM WALKS", 483,
                "ILLUSTRATIVE SIMULATION  •  NOT EXTRACTED CONTROL DATA", left=38)
    pdf.section("05", "15-SECOND SPECTRAL FEATURES", 483,
                "MEASURED  •  <120 Hz SHARE + POWER CENTROID", left=620)
    pdf.rect(MARGIN, 503, 562, 100, PANEL, BORDER)
    pdf.image(figs["random_walks"], MARGIN, 503, 562, 100)
    pdf.rect(620, 503, CONTENT_R - 620, 100, PANEL, BORDER)
    pdf.image(figs["features"], 620, 503, CONTENT_R - 620, 100)

    pdf.section("06", "EVIDENCE LEGEND & SCOPE", 621, None, left=38)
    pdf.evidence_panel(MARGIN, 641, 562, 143, d["measured"])
    pdf.section("07", "MEASURED STEREO FIELD", 621,
                "FULL-BAND CORRELATION  •  GONIOMETER SNAPSHOTS", left=620)
    pdf.rect(620, 641, CONTENT_R - 620, 70, PANEL, BORDER)
    pdf.image(figs["correlation"], 620, 641, CONTENT_R - 620, 70)
    pdf.rect(620, 719, CONTENT_R - 620, 65, PANEL, BORDER)
    pdf.image(figs["goniometers"], 620, 719, CONTENT_R - 620, 65)

    pdf.footer(2, "Sources: Used Stems Technical Record; Inverse-Density Pointillism Processing Log (6 Nov 2026); "
                  "Logic session audit (29 Nov 2026); current program & technical notes. Analysis: selected Cavitation.wav.")
    pdf.save()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--audio", nargs="+", type=Path,
                    help="selected master WAV/FLAC or sample-aligned lossless chunks")
    ap.add_argument("--output", type=Path, default=BONUS / "Cavitation_Bonus_Technical_Diagrams.pdf")
    ap.add_argument("--verify-only", action="store_true")
    args = ap.parse_args()

    if args.audio:
        data = analyse(args.audio)
        for line in check_against_documented(data):
            print(line)
        save_cache(data)
        print(f"Cached analysis in {CACHE}")
    else:
        data = load_cache()
        print("Loaded cached selected-master analysis")
        for line in check_against_documented(data):
            print(line)
    if args.verify_only:
        return
    figs = build_figures(data)
    render_pdf(data, figs, args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
