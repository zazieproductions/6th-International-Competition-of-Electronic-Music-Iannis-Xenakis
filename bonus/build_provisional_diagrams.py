#!/usr/bin/env python3
"""Provisional updated bonus diagrams that require no audio transfer.

This is a complete, honest two-page draft built from documented delivery QC,
Logic region placements and original stem methods. It deliberately contains no
measured or schematic audio curves from an older master. Direct waveform /
spectrogram / spectral / stereo measurement is marked PENDING until the exact
selected master can be transferred losslessly and verified.
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_bonus_diagrams import (  # noqa: E402
    BG, PANEL, BORDER, GRID, TEXT, MUTED, TEAL, BLUE, PEACH, PURPLE, GREEN, RED,
    PAGE_W, PAGE_H, MARGIN, CONTENT_R, MASTER_MD5, MASTER_BYTES, NFRAMES,
    BonusPDF, _clock, _mpl, _new_fig, _save, rate_laws_figure, random_walk_figure,
)

OUT = Path(__file__).resolve().parent / "Cavitation_Bonus_Technical_Diagrams.pdf"


def delivery_gauges(w, h):
    plt = _mpl()
    fig = _new_fig(w, h)
    items = [
        ("SAMPLE PEAK", -1.71, -24, 0, "dBFS", TEAL),
        ("TRUE PEAK", -1.5, -24, 0, "dBTP", BLUE),
        ("INTEGRATED", -23.6, -40, 0, "LUFS", PURPLE),
        ("LOUDNESS RANGE", 13.2, 0, 20, "LU", PEACH),
    ]
    for i, (label, value, lo, hi, unit, color) in enumerate(items):
        top = 0.80 - i * 0.205
        ax = fig.add_axes([0.19, top - 0.105, 0.67, 0.075])
        ax.barh([0], [value - lo], left=lo, color=color, alpha=0.75, height=0.55)
        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.8, 0.8)
        ax.set_yticks([])
        ax.set_xticks([lo, (lo + hi) / 2, hi])
        ax.tick_params(length=1.5, width=0.4, pad=0.8, labelsize=5.3)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.grid(axis="x", alpha=0.45)
        fig.text(0.035, top - 0.04, label, fontsize=6.5, color=MUTED, fontweight="bold")
        fig.text(0.885, top - 0.04, f"{value:+.2f} {unit}" if unit != "LU" else f"{value:.1f} {unit}",
                 fontsize=8.0, color=color, fontweight="bold", ha="right")
    fig.text(0.035, 0.95, "VERIFIED DELIVERY QC  /  documented values, not a time series",
             fontsize=7.0, color=MUTED, fontweight="bold")
    fig.text(0.035, 0.035,
             "stereo 44.1 kHz • signed 24-bit PCM • 08:08.000 • no playback normalization, compression or mono summing",
             fontsize=5.8, color=MUTED)
    return _save(fig, "provisional_delivery_gauges.png")


def reference_grid(w, h):
    plt = _mpl()
    from matplotlib.ticker import FuncFormatter
    centers = np.array([
        25, 31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630,
        800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000,
        10000, 12500, 16000, 20000,
    ])
    fig = _new_fig(w, h)
    ax = fig.add_axes([0.055, 0.27, 0.92, 0.50])
    for fc in centers:
        color = TEAL if fc <= 120 else BLUE
        ax.axvline(fc, color=color, linewidth=0.8, alpha=0.8)
    ax.axvline(120, color=PEACH, linewidth=1.0, linestyle=(0, (3, 2)))
    ax.text(120, 1.06, "120 Hz analysis boundary", transform=ax.get_xaxis_transform(),
            ha="center", fontsize=5.6, color=PEACH)
    ax.set_xscale("log")
    ax.set_xlim(22, 22000)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_xticks([25, 50, 100, 120, 250, 500, 1000, 2500, 5000, 10000, 20000])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:g}k" if v >= 1000 else f"{v:g}"))
    ax.tick_params(length=1.8, width=0.45, pad=1.2, labelsize=5.2)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("preferred 1/3-octave band centers (Hz, log)  /  30 bands, 25 Hz–20 kHz")
    ax.set_title("ANALYSIS GRID  /  not a measured spectrum", loc="left", pad=3, fontweight="bold")
    fig.text(0.055, 0.09,
             "STFT: 4,096-sample Hann = 92.9 ms / 10.77 Hz bin  •  8,192-sample Hann = 185.8 ms / 5.38 Hz bin",
             fontsize=5.7, color=MUTED)
    return _save(fig, "provisional_reference_grid.png")


def playback_geometry(pdf: BonusPDF, x, top, w, h):
    pdf.rect(x, top, w, h, PANEL, BORDER)
    pdf.text(x + 12, top + 10, "SPECIFIED PLAYBACK GEOMETRY  /  discrete L/R", 7.0, MUTED, "DVS-B")
    cx, cy = x + w / 2, top + 81
    # Equilateral loudspeaker / listener triangle.
    lx, rx = cx - 66, cx + 66
    ly = top + 47
    pdf.line(lx, ly, cx, cy + 25, BORDER, 0.7)
    pdf.line(rx, ly, cx, cy + 25, BORDER, 0.7)
    pdf.line(lx, ly, rx, ly, BORDER, 0.7)
    pdf.line(cx, ly, cx, cy + 25, MUTED, 0.55, [2, 2])
    for sx, label, color in ((lx, "CH 1 · L", TEAL), (rx, "CH 2 · R", BLUE)):
        pdf.c.setFillColor(color)
        pdf.c.roundRect(sx - 17, PAGE_H - ly - 9, 34, 15, 2, stroke=0, fill=1)
        pdf.text(sx, ly + 20, label, 6.2, color, "DVS-B", "center")
    pdf.c.setFillColor(PEACH)
    pdf.c.circle(cx, PAGE_H - (cy + 25), 4.0, stroke=0, fill=1)
    pdf.text(cx, cy + 34, "LISTENER", 6.1, PEACH, "DVS-B", "center")
    pdf.text(cx, ly - 5, "0°", 5.8, MUTED, "DVS-M", "center")
    pdf.text(lx + 10, ly + 40, "−30°", 6.0, MUTED, "DVS-M", "center")
    pdf.text(rx - 10, ly + 40, "+30°", 6.0, MUTED, "DVS-M", "center")
    pdf.text(x + 12, top + h - 16,
             "equal distance d • no multichannel routing • no live intervention or added FX",
             5.8, MUTED)


def expanded_timeline(pdf: BonusPDF, top=438, h=200):
    pdf.rect(MARGIN, top, CONTENT_R - MARGIN, h, PANEL, BORDER)
    x0, x1 = 250.0, 1140.0
    t0 = top + 10

    def tx(t):
        return x0 + (x1 - x0) * t / 488.0

    lanes = [
        ("Source-derived granular cloud", [(6, 62, TEAL, "0:06–1:02")]),
        ("Brownian-labeled drift", [(68, 157, BLUE, "1:08–2:37")]),
        ("Inverse-density pointillism", [(88, 208, PURPLE, "1:28–3:28")]),
        ("Markov-labeled mutation", [(208, 240, PEACH, "3:28–4:00")]),
        ("Underlying through-layer", [(108, 269, MUTED, "1:48–4:29")]),
        ("Circuit-bent toy + waterphone entries", [(244, 276, GREEN, "toy 4:04–4:36")]),
        ("Microscopic stochastic study", [(336, 372, BLUE, "5:36–6:12")]),
        ("Spectral-synthesis layer", [(352, 420, PURPLE, "5:52–7:00")]),
        ("Electrical discharge region", [(408, 444, PEACH, "6:48–7:24")]),
        ("Later composite", [(438, 478, MUTED, "7:18–7:58")]),
        ("Bowed waterphone • 7:48–8:02", [(468, 482, TEAL, "7:48–8:02")]),
    ]
    lane_h = 13.0
    for i, (label, segments) in enumerate(lanes):
        y = t0 + i * lane_h
        pdf.text(49, y + 0.7, label, 6.8, TEXT)
        for start, end, color, time_label in segments:
            xa, xb = tx(start), tx(end)
            pdf.c.setFillColor(color)
            pdf.c.setFillAlpha(0.30)
            pdf.c.setStrokeColor(color)
            pdf.c.setStrokeAlpha(0.95)
            pdf.c.setLineWidth(0.65)
            pdf.c.roundRect(xa, PAGE_H - y - 8.3, max(xb - xa, 1.5), 8.3, 1.4, stroke=1, fill=1)
            pdf.c.setFillAlpha(1)
            pdf.c.setStrokeAlpha(1)
            if xb - xa > 55:
                pdf.text((xa + xb) / 2, y + 1.6, time_label, 5.7, TEXT, "DVS-M", "center")
        if i == 2:
            pdf.line(tx(95), y - 0.4, tx(95), y + 8.6, TEXT, 0.55, [1.5, 1.5])
    xt = tx(405)
    pdf.line(xt, t0 - 3, xt, top + 167, PEACH, 0.8, [3, 2])
    pdf.text(xt - 4, t0 - 4.5, "~6:45 PROGRAMME-NOTE TURN", 5.9, PEACH, "DVS-B", "right")
    pdf.line(x0, top + 170, x1, top + 170, BORDER, 0.6)
    for tick in [0, 60, 120, 180, 240, 300, 360, 420, 488]:
        x = tx(tick)
        pdf.line(x, top + 168.5, x, top + 172, MUTED, 0.5)
        pdf.text(x, top + 175.5, _clock(tick), 6.1, MUTED, "DVS-M", "center")
    pdf.text(x0, top + 190.0,
             "region objects, not detected onsets • 1:35 split shown in pointillism • labels preserve source precision and anonymity",
             5.9, MUTED)


def status_panel(pdf: BonusPDF, x, top, w, h):
    pdf.rect(x, top, w, h, PANEL, BORDER)
    rows = [
        ("PLACEMENT", BLUE,
         "Bars are documented Logic region objects, not detected onsets, audible durations or a complete mix inventory. Fades, automation, source silence and processing can move audible boundaries."),
        ("DELIVERY", TEAL,
         "Verified master facts only: stereo 44.1 kHz signed 24-bit PCM, 08:08.000, −1.71 dBFS sample peak, −1.5 dBTP, −23.6 LUFS integrated and 13.2 LU LRA. Duration is inside the 7–15 minute rule."),
        ("PENDING", PEACH,
         "Direct waveform, spectrogram, spectral and stereo measurement awaits a lossless transfer of the selected Cavitation.wav. No schematic curves and no measurements from the older-master analysis PDF are substituted."),
        ("BONUS", PURPLE,
         "Supplementary study only; it does not replace the required program note, checklist, form answers or audio master. No artist, prior-work, project-file or source-library identifiers are included."),
    ]
    row_top = top + 9
    for label, color, body in rows:
        pdf.c.setFillColor(color)
        pdf.c.roundRect(x + 10, PAGE_H - row_top - 11, 75, 11, 2, stroke=0, fill=1)
        pdf.text(x + 47.5, row_top + 1.0, label, 6.0, BG, "DVS-B", "center")
        used = pdf.wrap(x + 96, row_top, body, w - 108, size=6.4, color=MUTED, leading=8.0)
        row_top += max(used + 5.0, 27)


def measurement_spec(pdf: BonusPDF, x, top, w, h):
    pdf.rect(x, top, w, h, PANEL, BORDER)
    rows = [
        ("WAVEFORM", TEAL, "sample min/max + RMS • full 2,400 bins • 6:35–6:55 zoom, 1,600 bins • linear full-scale amplitude"),
        ("SPECTROGRAM", BLUE, "arithmetic mono • Hann 4,096 (92.9 ms) • hop 1,024 (23.2 ms) • log 20 Hz–20 kHz • dBFS"),
        ("LOUDNESS", PURPLE, "BS.1770-4 K-weighting • 3.0 s blocks / 0.1 s hop • EBU Tech 3342 LRA gates • 4× true-peak estimate"),
        ("LTAS / FEATURES", PEACH, "Welch 8,192-sample Hann, 50% overlap • 30 preferred 1/3-octave bands • 15 s <120 Hz share + power centroid"),
        ("STEREO", GREEN, "full-band Pearson r(L,R), 1.5 s rectangular / 0.1 s hop • −80 dBFS silence mask • M/S goniometer snapshots"),
    ]
    row_top = top + 9
    for label, color, body in rows:
        pdf.text(x + 12, row_top, label, 6.7, color, "DVS-B")
        used = pdf.wrap(x + 100, row_top, body, w - 112, size=6.3, color=MUTED, leading=7.7)
        row_top += max(used + 6.0, 25)
    pdf.text(x + 12, top + h - 13,
             "PENDING  •  exact 44.1 kHz / stereo / 21,520,800-frame check + independent QC reproduction before any panel is drawn",
             5.8, PEACH, "DVS-B")


def limits_panel(pdf: BonusPDF, x, top, w, h):
    pdf.rect(x, top, w, h, PANEL, BORDER)
    entries = [
        ("6:45 / PROGRAMME-NOTE TURN", PEACH,
         "The accumulated mass gives way to electrical and metallic shock transients. This is a programme-note landmark, not a detected threshold or a measured onset."),
        ("MORPHOLOGY", TEAL,
         "Continuous masses, isolated attacks, spacing and decay are interpretive descriptions. The bonus does not claim a Xenakis GENDYN implementation or dynamic stochastic synthesis."),
        ("OLDER-MASTER ANALYSIS", BLUE,
         "Xenakian_Composition_Analysis.pdf describes an earlier submission copy. Its curves, sub-120 Hz percentages, centroid values and section claims are not reused as selected-master facts."),
        ("FINAL CHAIN", PURPLE,
         "Backmask / Stride FX variation and later editing are documented, but the complete final plugin, automation and mix chain is not reconstructed. Original stem rates are not final in-mix event rates."),
    ]
    row_top = top + 9
    for label, color, body in entries:
        pdf.text(x + 12, row_top, label, 6.7, color, "DVS-B")
        used = pdf.wrap(x + 12, row_top + 11, body, w - 24, size=6.3, color=MUTED, leading=7.7)
        row_top += max(used + 16.0, 32)


def render():
    gauges = delivery_gauges(732, 140)
    grid = reference_grid(532, 100)
    rates = rate_laws_figure(262, 150)
    walks = random_walk_figure(562, 100)
    pdf = BonusPDF(OUT)
    pdf.c.setTitle("Cavitation | Updated bonus technical diagrams — provisional, master measurement pending")
    pdf.c.setSubject("Provisional supplementary bonus: documented delivery QC, arrangement placements and original stem methods; direct master measurement pending")

    # Page 1
    pdf.background()
    pdf.header(1, "The work in time",
               "Provisional updated draft  /  verified delivery facts + documented placements  /  direct master measurement pending")
    pdf.kpi_cards()
    pdf.section("01", "VERIFIED DELIVERY / MASTER QC + PLAYBACK", 240,
                "DOCUMENTED QC  •  NO TIME-SERIES CLAIMS")
    pdf.rect(MARGIN, 260, 732, 140, PANEL, BORDER)
    pdf.image(gauges, MARGIN, 260, 732, 140)
    playback_geometry(pdf, 786, 260, CONTENT_R - 786, 140)
    pdf.section("02", "ARRANGEMENT PLACEMENT", 418,
                "REGION OBJECTS ≠ AUDIBLE DURATION  •  ~6:45 = PROGRAMME-NOTE LANDMARK")
    expanded_timeline(pdf)
    pdf.section("03", "READ THE MAP / EVIDENCE STATUS", 646,
                "NO OLDER-MASTER CURVES  •  NO UNSUPPORTED SCHEMATICS")
    status_panel(pdf, MARGIN, 666, CONTENT_R - MARGIN, 120)
    pdf.footer(1, "Sources: current program & technical notes; Logic session audit, 29 Nov 2026. "
                  "Provisional draft: direct selected-master measurement pending lossless transfer.")

    # Page 2
    pdf.c.showPage()
    pdf.background()
    pdf.header(2, "From source energy to sound",
               "Provisional updated draft  /  original generative systems + measurement specification  /  no older-master curves")
    pdf.section("01", "ORIGINAL GENERATIVE MATERIALS", 155,
                "ORIGINAL STEM PARAMETERS  •  SUBSEQUENTLY EDITED", left=38)
    pdf.rect(MARGIN, 175, CONTENT_R - MARGIN, 98, PANEL, BORDER)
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
    pdf.section("03", "MEASUREMENT SPECIFICATION", 293,
                "READY FOR SELECTED MASTER  •  DIRECT ANALYSIS PENDING", left=620)
    pdf.rect(MARGIN, 315, 262, 150, PANEL, BORDER)
    pdf.image(rates, MARGIN, 315, 262, 150)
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
    measurement_spec(pdf, 620, 315, CONTENT_R - 620, 150)

    pdf.section("04", "CORRELATED DRIFT / BOUNDED RANDOM WALKS", 483,
                "ILLUSTRATIVE SIMULATION  •  NOT EXTRACTED CONTROL DATA", left=38)
    pdf.section("05", "REFERENCE GRIDS / ANALYSIS RESOLUTION", 483,
                "1/3-OCTAVE CENTERS  •  NOT A MEASURED SPECTRUM", left=620)
    pdf.rect(MARGIN, 503, 562, 100, PANEL, BORDER)
    pdf.image(walks, MARGIN, 503, 562, 100)
    pdf.rect(620, 503, CONTENT_R - 620, 100, PANEL, BORDER)
    pdf.image(grid, 620, 503, CONTENT_R - 620, 100)

    pdf.section("06", "EVIDENCE LEGEND & SCOPE", 621, None, left=38)
    status_panel(pdf, MARGIN, 641, 562, 143)
    pdf.section("07", "INTERPRETATION & LIMITS", 621,
                "PROGRAMME-NOTE LANDMARK  •  NON-CLAIMS", left=620)
    limits_panel(pdf, 620, 641, CONTENT_R - 620, 143)
    pdf.footer(2, "Sources: Used Stems Technical Record; Inverse-Density Pointillism Processing Log (6 Nov 2026); "
                  "Logic session audit (29 Nov 2026); current program & technical notes. Provisional draft.")
    pdf.save()
    # The measured build replaces this provisional draft after verification.
    print(OUT)


if __name__ == "__main__":
    render()