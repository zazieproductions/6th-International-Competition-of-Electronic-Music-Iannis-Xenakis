#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
IX2026 submission dossier typesetter — secretariat record + anonymous jury sheet.

Mirrors the house document architecture:

  Page 1  SUBMISSION DOSSIER · SECRETARIAT & COMPOSER RECORD
          work-record table, composer contact table, short biography,
          note to the competition secretariat.
  Page 2  ANONYMOUS JURY SHEET · INFORMATION ABOUT THE PIECE
          program note, compositional materials & loudspeaker diffusion notes.

Required by the rules of the 6th International Competition of Electronic Music
"Iannis Xenakis" (https://xenakis.web.auth.gr/rules/), item (i): a short
biography, contact information, and information about the piece, as .pdf.

Usage:  python3 tools/build_ix2026_dossier.py
"""

from __future__ import annotations

import os

from reportlab.lib.colors import Color
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

# --------------------------------------------------------------------------
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
OUT_DIR = os.path.join(ROOT, "submission")
OUT = os.path.join(OUT_DIR, "IX2026_Zazie_Kanwar-Torge_Cavitation_Dossier.pdf")

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
INK = Color(0.086, 0.137, 0.227)
BODY = Color(0.137, 0.149, 0.161)
GOLD = Color(0.549, 0.416, 0.204)
GOLD_SOFT = Color(0.757, 0.671, 0.494)
MUTED = Color(0.451, 0.427, 0.388)
HAIR = Color(0.792, 0.761, 0.706)
WASH = Color(0.969, 0.957, 0.937)

# --------------------------------------------------------------------------
# Page geometry (A4)
# --------------------------------------------------------------------------
PW, PH = 595.276, 841.890
ML, MR = 56.0, 56.0
CW = PW - ML - MR

DISPLAY = "Cormorant"
TEXT = "Garamond"


def register_fonts() -> None:
    faces = {
        "Cormorant": "CormorantGaramond-Light.ttf",
        "Cormorant-LtIt": "CormorantGaramond-LightItalic.ttf",
        "Cormorant-Reg": "CormorantGaramond-Regular.ttf",
        "Cormorant-Med": "CormorantGaramond-Medium.ttf",
        "Garamond": "EBGaramond-Regular.ttf",
        "Garamond-It": "EBGaramond-Italic.ttf",
        "Garamond-Sb": "EBGaramond-SemiBold.ttf",
        "Garamond-SbIt": "EBGaramond-SemiBoldItalic.ttf",
    }
    for name, fn in faces.items():
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, fn)))
    pdfmetrics.registerFontFamily(
        TEXT, normal="Garamond", bold="Garamond-Sb",
        italic="Garamond-It", boldItalic="Garamond-SbIt",
    )


def styles() -> dict[str, ParagraphStyle]:
    body = dict(fontName=TEXT, textColor=BODY, alignment=TA_JUSTIFY,
                hyphenationLang="en_US", embeddedHyphenation=1,
                spaceAfter=0, spaceBefore=0)
    return {
        "body": ParagraphStyle("body", fontSize=9.5, leading=14.7, **body),
        "bio": ParagraphStyle("bio", fontSize=8.6, leading=13.1, **body),
        "note": ParagraphStyle("note", fontName="Garamond-It", fontSize=8.0,
                               leading=12.2, textColor=MUTED,
                               alignment=TA_JUSTIFY, hyphenationLang="en_US"),
        "val": ParagraphStyle("val", fontName=TEXT, fontSize=8.5, leading=12.4,
                              textColor=BODY, alignment=TA_LEFT,
                              hyphenationLang="en_US"),
        "val_dense": ParagraphStyle("val_dense", fontName=TEXT, fontSize=8.4,
                                    leading=12.6, textColor=BODY,
                                    alignment=TA_LEFT, hyphenationLang="en_US"),
    }


# --------------------------------------------------------------------------
# Primitives
# --------------------------------------------------------------------------
def text_at(c: canvas.Canvas, x: float, y: float, s: str, font: str, size: float,
            color=BODY, tracking: float = 0.0, align: str = "left",
            alpha: float = 1.0) -> float:
    width = pdfmetrics.stringWidth(s, font, size) + tracking * max(len(s) - 1, 0)
    if align == "center":
        x -= width / 2.0
    elif align == "right":
        x -= width
    c.saveState()
    c.setFillColor(color)
    c.setFillAlpha(alpha)
    t = c.beginText()
    t.setTextOrigin(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(tracking)
    t.textOut(s)
    c.drawText(t)
    c.restoreState()
    return width


def rule(c, x, y, w, thickness=0.4, color=HAIR, alpha=1.0) -> None:
    c.saveState()
    c.setStrokeColor(color)
    c.setStrokeAlpha(alpha)
    c.setLineWidth(thickness)
    c.line(x, y, x + w, y)
    c.restoreState()


def para(c, text: str, style: ParagraphStyle, x: float, y_top: float,
         width: float) -> float:
    p = Paragraph(text, style)
    _, h = p.wrapOn(c, width, 10000)
    p.drawOn(c, x, y_top - h)
    return h


def page_frame(c: canvas.Canvas) -> None:
    c.saveState()
    outer = 24.0
    c.setStrokeColor(GOLD)
    c.setStrokeAlpha(0.85)
    c.setLineWidth(0.9)
    c.rect(outer, outer, PW - 2 * outer, PH - 2 * outer, stroke=1, fill=0)
    inner = outer + 4.0
    c.setStrokeColor(GOLD)
    c.setStrokeAlpha(0.5)
    c.setLineWidth(0.35)
    c.rect(inner, inner, PW - 2 * inner, PH - 2 * inner, stroke=1, fill=0)
    c.setStrokeAlpha(0.8)
    c.setLineWidth(0.5)
    tick = 11.0
    for x, y, sx, sy in ((inner, inner, 1, 1), (PW - inner, inner, -1, 1),
                         (inner, PH - inner, 1, -1),
                         (PW - inner, PH - inner, -1, -1)):
        c.line(x, y, x + sx * tick, y)
        c.line(x, y, x, y + sy * tick)
    c.restoreState()


def running_head(c: canvas.Canvas, line1: str, line2: str, line3: str,
                 page_label: str) -> float:
    """Three-line masthead in the house style; returns the next y cursor."""
    top = PH - 52.0
    text_at(c, ML, top, line1, "Garamond-Sb", 6.7, INK, tracking=1.6)
    text_at(c, PW - MR, top, page_label, "Garamond", 6.5, MUTED, tracking=0.9,
            align="right")
    text_at(c, ML, top - 11.5, line2, "Garamond-Sb", 6.0, GOLD, tracking=1.35)
    if line3:
        text_at(c, ML, top - 21.0, line3, "Garamond-It", 6.3, MUTED)
    rule(c, ML, top - 28.0, CW, 0.6, GOLD, 0.9)
    rule(c, ML, top - 30.2, CW, 0.3, HAIR, 0.9)
    return top - 46.0


def section_head(c: canvas.Canvas, y: float, numeral: str, title: str) -> float:
    text_at(c, ML, y, numeral, "Cormorant-Med", 11.0, GOLD)
    w = text_at(c, ML + 18.0, y, title.upper(), "Garamond-Sb", 7.6, INK,
                tracking=1.7)
    rule(c, ML + 18.0 + w + 9.0, y + 2.4, CW - 18.0 - w - 9.0, 0.4, HAIR)
    return y


def table(c: canvas.Canvas, y: float, rows: list[tuple[str, str]],
          st: dict, key_w: float = 138.0, gap: float = 4.4,
          dense_keys: tuple[str, ...] = ()) -> float:
    """Label / value table with hairline separators; returns the new y cursor."""
    for i, (k, v) in enumerate(rows):
        style = st["val_dense"] if k in dense_keys else st["val"]
        baseline = y - style.leading + style.fontSize * 0.86
        track = 0.9
        while (pdfmetrics.stringWidth(k.upper(), "Garamond-Sb", 6.1)
               + track * (len(k) - 1) > key_w - 8) and track > 0.05:
            track -= 0.05
        text_at(c, ML, baseline, k.upper(), "Garamond-Sb", 6.1, MUTED,
                tracking=track)
        h = max(para(c, v, style, ML + key_w, y, CW - key_w), style.leading)
        y = y - h - gap
        rule(c, ML, y + gap - 3.2, CW, 0.3, HAIR, 0.8)
    return y


def running_foot(c: canvas.Canvas, left: str, center: str, page: int,
                 total: int, note: str = "") -> None:
    y = 38.0
    rule(c, ML, y + 12.0, CW, 0.4, HAIR)
    if note:
        text_at(c, PW / 2, y + 21.0, note, "Garamond", 5.6, GOLD,
                tracking=1.15, align="center")
    text_at(c, ML, y, left, TEXT, 6.4, MUTED, tracking=0.45)
    text_at(c, PW / 2, y, center, "Garamond-It", 6.4, MUTED, align="center")
    text_at(c, PW - MR, y, f"Page {page} of {total}", TEXT, 6.4, MUTED,
            tracking=0.45, align="right")


# --------------------------------------------------------------------------
# Page 1 — Secretariat & composer record
# --------------------------------------------------------------------------
def page_one(c: canvas.Canvas, st: dict) -> None:
    page_frame(c)
    y = running_head(
        c,
        "6TH INTERNATIONAL COMPETITION \u201cIANNIS XENAKIS\u201d (IX2026)",
        "SECRETARIAT DOSSIER  \u00b7  COMPOSER & WORK RECORD",
        "Contemporary Music Lab  \u00b7  Aristotle University of Thessaloniki  "
        "\u00b7  Retained by Secretariat (Confidential Identity)",
        "Page 1 of 2",
    )

    # ---------------- title block ----------------
    y -= 8.0
    text_at(c, ML, y, "SUBMISSION DOSSIER \u00b7 SECRETARIAT & COMPOSER RECORD",
            "Garamond-Sb", 8.2, MUTED, tracking=2.0)
    y -= 30.0
    text_at(c, ML, y, "Cavitation", "Cormorant", 34.0, INK, tracking=0.5)

    y -= 17.0
    text_at(c, ML, y, "Composer:", "Garamond-It", 8.4, MUTED)
    text_at(c, ML + 46.0, y, "Zazie Kanwar-Torge", "Garamond-Sb", 8.4, INK,
            tracking=0.3)
    text_at(c, ML + 158.0, y, "\u00b7", "Garamond", 8.4, GOLD_SOFT)
    text_at(c, ML + 168.0, y, "Package ID:", "Garamond-It", 8.4, MUTED)
    text_at(c, ML + 233.0, y, "IX2026_Zazie_Kanwar-Torge_Cavitation",
            "Garamond", 8.4, BODY)

    rule(c, ML, y - 14.0, CW, 0.4, HAIR)

    # ---------------- work record ----------------
    y -= 30.0
    rows = [
        ("Title of Work", "<b>Cavitation</b>"),
        ("Year Composed", "2026"),
        ("Duration", "08'08\u2033  (08:08.000 / 488.000 s) \u2014 within the "
                     "required 7\u201315 minutes"),
        ("Channel Format", "2-Channel Stereo (Fixed Media)"),
        ("Diffusion Medium", "Loudspeaker diffusion (no live interventions)"),
        ("Audio File Spec", "44.1 kHz \u00b7 24-bit signed PCM WAV (tag-free)"),
        ("Audio Filename", "<b>Cavitation.wav</b>"),
        ("Multichannel Stems", "Not applicable (2-ch stereo work)"),
        ("Loudness & Peak", "\u221224.1 LUFS integrated  \u00b7  12.4 LU range  "
                            "\u00b7  \u22121.2 dBTP true peak"),
    ]
    y = table(c, y, rows, st, key_w=142.0, gap=5.4)

    # ---------------- contact ----------------
    y -= 20.0
    section_head(c, y, "1.", "Composer Contact Information")
    y -= 18.0
    contact = [
        ("Given Name / Surname",
         "Zazie  /  Kanwar-Torge  (Artistic moniker: Zazie Productions)"),
        ("Nationality", "United States of America (USA)"),
        ("Postal Address", "2 Powers Dr, Asheville, North Carolina 28806, "
                           "United States of America"),
        ("Email & Telephone", "zaziediya@gmail.com   \u00b7   +1 (864) 430-0606"),
        ("Websites & Portfolio",
         "https://zazieinstitute.org   \u00b7   https://horror.zazieproductions.com"),
        ("Rights & Eligibility",
         "100% composer-owned, unpublished work (\u00a9 Zazie Kanwar-Torge; no "
         "third-party discographic label or publishing contract). The composer has "
         "not won a prize in any prior edition of the Iannis Xenakis Competition "
         "and consents to the competition regulations."),
    ]
    y = table(c, y, contact, st, key_w=142.0, gap=5.4)

    # ---------------- biography ----------------
    y -= 20.0
    section_head(c, y, "2.", "Short Biography")
    y -= 18.0

    bio_1 = (
        "Zazie Kanwar-Torge (also working under the moniker Zazie Productions) is an "
        "American electroacoustic composer, sound artist, and experimental filmmaker "
        "based in Asheville, North Carolina. Educated within the experimental "
        "pedagogical lineage of Black Mountain College, he was commissioned at "
        "fourteen by the Black Mountain College Museum + Arts Center for its Radio "
        "Art Series (<i>Cheaper Impressions</i>, 2021, a <i>musique concr\u00e8te</i> "
        "reimagining of Satie\u2019s <i>Gymnop\u00e9die No. 1</i>), and subsequently "
        "trained through the Virtual Acoustics for Immersive Audio Workshop at CCRMA, "
        "Stanford University (2025), and the Audio-Visual Synthesis and Generative "
        "Systems Lab at the School for Poetic Computation."
    )
    bio_2 = (
        "His acousmatic practice investigates unstable perceptual boundaries \u2014 "
        "between the organic and the technological, concrete physicality and digital "
        "artifact, external acoustic space and interior sensation \u2014 combining "
        "tactile found objects, liquid and metallic field recordings, micro-montage, "
        "granular time-fragmentation, and spectral resynthesis. His fixed-media and "
        "spatial works have been presented at the 2026 Ars Electronica Festival in "
        "Linz (MEDIUM SONORUM closing concert, Sonic Lab), MUSLAB / Cero Records "
        "(MANTRA, 2026), The Wrong Biennale (Infinite Self Pavilion, 2025\u201326), "
        "EXiS \u2014 Experimental Film and Video Festival in Seoul (2026), Obiettivo "
        "Corto (Award Winner, 2025), The Film-Makers\u2019 Cooperative and Canyon "
        "Cinema (2025), Visualcontainer / Pebbles Underground in Milan (Jury Special "
        "Mention, 2024), 60 Secondes Radio in Montreal (Tableau d\u2019honneur, 2025), "
        "and CJSW 90.9 FM. A 2026 Pulitzer Center finalist, his work has been "
        "profiled by critic David Finkelstein in <i>Lake Ivan Film Journal</i>, "
        "<i>Billboard Wire</i>, and <i>Limitless Magazine</i>."
    )
    h = para(c, bio_1, st["bio"], ML, y, CW)
    para(c, bio_2, st["bio"], ML, y - h - 6.0, CW)
    y = y - h - 6.0 - 0.0
    # measure second block to place the secretariat note
    p2 = Paragraph(bio_2, st["bio"])
    _, h2 = p2.wrapOn(c, CW, 10000)
    y = y - h2 - 20.0

    # ---------------- secretariat note ----------------
    box_h = 34.0
    c.saveState()
    c.setFillColor(WASH)
    c.setStrokeColor(GOLD_SOFT)
    c.setLineWidth(0.5)
    c.rect(ML, y - box_h, CW, box_h, stroke=1, fill=1)
    c.setFillColor(GOLD)
    c.rect(ML, y - box_h, 2.6, box_h, stroke=0, fill=1)
    c.restoreState()
    note = ("<b>Note for the Competition Secretariat:</b> Page 2 of this document "
            "provides the complete Program Note and Loudspeaker Diffusion "
            "Specifications with all composer-identifying references omitted, so that "
            "it may be shared directly with the anonymous jury and reproduced in the "
            "concert booklet. The audio file, this dossier and the EUR 15 receipt are "
            "contained in the folder IX2026_Zazie_Kanwar-Torge_Cavitation.")
    para(c, note, st["note"], ML + 13, y - 8.0, CW - 26)

    running_foot(c, "IX2026  \u00b7  Secretariat Dossier  \u00b7  Cavitation",
                 "Zazie Kanwar-Torge  \u00b7  Confidential Identity", 1, 2)


# --------------------------------------------------------------------------
# Page 2 — Anonymous jury sheet
# --------------------------------------------------------------------------
def page_two(c: canvas.Canvas, st: dict) -> None:
    page_frame(c)
    y = running_head(
        c,
        "6TH INTERNATIONAL COMPETITION \u201cIANNIS XENAKIS\u201d (IX2026)",
        "ANONYMOUS JURY SHEET  \u00b7  PROGRAM & DIFFUSION NOTES",
        "Cavitation (2026)  \u00b7  Fixed Media Stereo (08'08\u2033)  \u00b7  "
        "Anonymous Evaluation Copy (No Identifying Data)",
        "Page 2 of 2",
    )

    y -= 8.0
    text_at(c, ML, y, "ANONYMOUS JURY SHEET \u00b7 INFORMATION ABOUT THE PIECE",
            "Garamond-Sb", 8.2, MUTED, tracking=2.0)

    y -= 28.0
    text_at(c, ML, y, "Cavitation", "Cormorant", 32.0, INK, tracking=0.5)
    y -= 16.0
    text_at(c, ML, y, "Year: 2026   \u00b7   Duration: 08'08\u2033 (08:08.000)   "
                      "\u00b7   Format: Fixed Media, 2-Channel Stereo "
                      "(44.1 kHz / 24-bit WAV, loudspeaker diffusion)",
            "Garamond-It", 8.0, MUTED)

    rule(c, ML, y - 13.0, CW, 0.4, HAIR)

    # ---------------- program note ----------------
    y -= 30.0
    section_head(c, y, "\u2014", "Program Note")
    y -= 18.0

    p1 = (
        "<i>Cavitation</i> investigates the physical threshold at which discrete "
        "acoustic events coalesce into a pressurized continuous body \u2014 and the "
        "critical instability at which that body implodes back into high-frequency "
        "shock transients. Taking the acousmatic tradition of source-unmoored listening "
        "as a point of departure rather than a fixed orthodoxy, the work treats spectral "
        "gravity, event density, and spatial coherence as interacting structural forces "
        "rather than as thematic material."
    )
    p2 = (
        "Opening in sparse particulate darkness, the piece fractures at 0'30\u2033 into "
        "a brief rarefaction pocket before coalescing \u2014 through correlated liquid "
        "drift and inverse-density pointillism, in which resonant impulses proliferate "
        "specifically within the quieter intervals \u2014 toward a weighted "
        "low-frequency mass at 3'00\u2033. Across the central span (3'30\u2033\u2013"
        "5'45\u2033), interchannel correlation repeatedly disperses and re-tightens as "
        "tactile gestures, off-grid metallic recurrences, and millisecond-coupled "
        "attacks bind contrasting timbres onto shared micro-onsets. Between 5'45\u2033 "
        "and 6'45\u2033, sustained sub-bass pressure condenses until more than ninety "
        "percent of the spectral energy lies below 120 Hz across a maximally "
        "decorrelated stereo boundary."
    )
    p3 = (
        "At 6'45\u2033, without a conventional crescendo, that accumulated mass "
        "undergoes an abrupt phase transition: continuous low-frequency weight collapses "
        "by nearly eighty-seven percentage points while the spectral centroid leaps "
        "nearly fortyfold into a burst of high-voltage electrical and metallic shock "
        "transients, before subsiding through residual low pressure into exposed "
        "waterphone decay and extinction. Rather than treating electroacoustic space as "
        "a neutral container, <i>Cavitation</i> approaches sound as unstable matter "
        "undergoing continuous reorganization across microscopic and macroscopic scales."
    )
    heights = 0.0
    for i, txt in enumerate((p1, p2, p3)):
        h = para(c, txt, st["body"], ML, y - heights, CW)
        heights += h + (7.0 if i < 2 else 0.0)
    y -= heights

    # ---------------- materials & diffusion ----------------
    y -= 26.0
    section_head(c, y, "\u2014", "Compositional Materials & Loudspeaker Diffusion Notes")
    y -= 18.0

    rows = [
        ("Medium & Forces",
         "Fixed-media electroacoustic composition for loudspeaker diffusion without "
         "live sound interventions (2-channel stereo)."),
        ("Source & Processing Palette",
         "Bowed-waterphone friction, resonant metallic sheets, circuit-bent electronics, "
         "high-voltage electrical arcs, vocal-spectral synthesis, and custom "
         "Python-generated stochastic strata driven by the work\u2019s own smoothed RMS "
         "energy envelope <i>E</i>(<i>t</i>): inhomogeneous Poisson granular clouds, "
         "bounded Gaussian random-walk drift in playback rate and stereo position, and "
         "inverse-energy pointillism subjected to tempo-synced fragmentation. All "
         "articulated MIDI attacks fall off the sixteenth-note grid; interchannel "
         "phase and depth carry the spatial argument."),
        ("Stereo / Acousmonium Diffusion",
         "Intended for projection over a full-range, phase-coherent stereo loudspeaker "
         "pair or a concert acousmonium in a darkened, low-noise listening space. The "
         "work moves between tightly phase-coherent axial concentration (correlation up "
         "to 0.89) and maximally decorrelated stereo boundaries (0.15\u20130.21), and "
         "closes with an abrupt spectral inversion at 6'45\u2033. Preserve discrete "
         "Left/Right separation; avoid mono summing and dynamic-range compression."),
        ("Calibration & Dynamic Range",
         "Delivered at 44,100 Hz / 24-bit uncompressed stereo WAV "
         "(<b>Cavitation.wav</b>; \u22121.2 dBTP true peak, \u221224.1 LUFS integrated, "
         "12.4 LU). Set concert playback level so the delicate low-level strata remain "
         "clearly articulated while leaving headroom for the sudden full-scale impulse "
         "transients, which open from \u221240 dBFS and peak at \u22121.23 dBFS."),
    ]
    table(c, y, rows, st, key_w=134.0, gap=9.0,
          dense_keys=("Source & Processing Palette", "Stereo / Acousmonium Diffusion"))

    running_foot(c, "IX2026  \u00b7  Program & Diffusion Notes",
                 "Cavitation  \u00b7  Fixed Media  \u00b7  2026", 2, 2,
                 note="THIS SHEET CONTAINS NO COMPOSER-IDENTIFYING INFORMATION")


# --------------------------------------------------------------------------
def build() -> None:
    register_fonts()
    st = styles()
    os.makedirs(OUT_DIR, exist_ok=True)

    c = canvas.Canvas(OUT, pagesize=(PW, PH))
    # Document properties stay free of personal identifiers: page 2 is designed to
    # be lifted out of this file without leaking identity through metadata.
    c.setTitle("IX2026 Submission Dossier")
    c.setAuthor("")
    c.setSubject("6th International Competition of Electronic Music \u201cIannis "
                 "Xenakis\u201d (IX2026)")
    c.setKeywords("")
    c.setCreator("IX2026 dossier typesetter")

    page_one(c, st)
    c.showPage()
    page_two(c, st)
    c.showPage()
    c.save()
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    build()
