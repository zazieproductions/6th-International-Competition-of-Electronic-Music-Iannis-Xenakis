# Cavitation — supplementary bonus technical diagrams

`Cavitation_Bonus_Technical_Diagrams.pdf` is a two-page A3-landscape **bonus**.
It does not replace the required program note, checklist, form answers or audio
master, and it deliberately carries no artist, prior-work, project-file or
source-library identifiers.

## Rebuild

```bash
python -m venv .venv
.venv/bin/pip install -r bonus/requirements.txt
.venv/bin/python bonus/build_bonus_diagrams.py --audio Cavitation.wav
# or, when the master arrives as sample-aligned lossless chunks:
.venv/bin/python bonus/build_bonus_diagrams.py --audio part1.flac part2.flac
# subsequent builds reuse the ignored cache in bonus/analysis/:
.venv/bin/python bonus/build_bonus_diagrams.py
```

The script writes the PDF and caches its measured arrays under `bonus/analysis/`
(ignored). It refuses to draw measured panels unless the supplied audio has the
selected master's exact 44.1 kHz / stereo / 21,520,800-frame format and
reproduces the documented QC figures within the stated tolerances.

While the lossless transfer is unavailable, the current two-page draft can be
rebuilt without audio:

```bash
.venv/bin/python bonus/build_provisional_diagrams.py
```

That provisional edition uses only documented delivery QC, placement and
original-stem evidence. It marks direct measurement as pending and contains no
schematic or older-master curves; the measured build above replaces it after
verification.

## Transferring the selected master

The Drive file `Cavitation.wav` is 129,124,868 bytes (Drive md5
`d9dc161ab0ef5dc57053a3a4f133b273`), above the 100 MiB workspace limit. Use
lossless, sample-aligned chunks. Any split point is acceptable; two equal chunks
at 244.000 s are convenient. For example, with FFmpeg:

```bash
ffmpeg -i Cavitation.wav -af "atrim=start_sample=0:end_sample=10760400,asetpts=N/SR/TB" \
  -c:a flac -sample_fmt s32 -bits_per_raw_sample 24 Cavitation_part1.flac
ffmpeg -i Cavitation.wav -af "atrim=start_sample=10760400,asetpts=N/SR/TB" \
  -c:a flac -sample_fmt s32 -bits_per_raw_sample 24 Cavitation_part2.flac
```

Do not normalize, change gain, dither, resample or convert to a lossy format.
The analysis copy is verified by exact frame count/format and by reproducing
these documented figures: **−1.71 dBFS sample peak, −1.5 dBTP true peak,
−23.6 LUFS integrated, 13.2 LU LRA, 08:08.000**. The obsolete −1.2 dBTP,
−24.1 LUFS and 12.4 LU figures belong to an earlier submission copy and are not
used.

## Evidence taxonomy

| Label | Meaning |
| --- | --- |
| **MEASURED** | Computed directly from the selected master: waveform min/max/RMS, log-frequency spectrogram, BS.1770 short-term loudness and LRA distribution, 1/3-octave LTAS, 15 s spectral features, full-band Pearson correlation and goniometer snapshots. |
| **PLACEMENT** | Logic region-object positions documented in `Xenakis-Logic-Audit-2026-11-29.md`. Bars are not detected onsets, audible durations or a complete mix inventory. |
| **ORIGINAL STEM** | Methods in `Zazie_Xenakis_Used_Stems_Technical_Record.md` and `Zazie_09_Inverse_Density_Pointillism_Processing_Log.md`: original generated stems, not final in-mix event rates or a reconstruction of the mix. |
| **INTERPRETATION** | The ~6:45 programme-note turn and morphological language. No GENDYN or dynamic-stochastic-synthesis implementation is claimed. |

## Page map

1. **The work in time** — delivery KPIs; measured waveform with a 6:35–6:55
   transient zoom; measured log-frequency spectrogram; measured 3 s short-term
   loudness and gated LRA distribution; documented arrangement-placement
   timeline.
2. **From source energy to sound** — source-energy/stochastic signal flow;
   original event-rate laws and stem parameters; bounded-random-walk
   illustrations using the documented step laws; measured LTAS in five
   arrangement-informed display windows; measured 15 s <120 Hz power share and
   spectral centroid; measured sliding correlation and goniometers; evidence
   legend and scope.

Every measured panel states its window, hop, units and transform. The 120 Hz
line is an analysis boundary, not a claimed acoustic cutoff. LTAS windows W1–W5
are display partitions, not detected formal boundaries or measurements
inherited from the older-master analysis PDF.