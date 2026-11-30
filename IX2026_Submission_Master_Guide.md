# 6th International Competition of Electronic Music “Iannis Xenakis” (IX2026)
## Organized Submission Master Guide, Title Evaluation & Dossier Blueprint

**Prepared:** 30 November 2026  
**Selected Work Title:** *Cavitation*  
**Work Status:** 8:08.000 Stereo Fixed-Media Master Ready (`Xenakis-44k1-24bit-Submission.wav` → rename to `Cavitation.wav`, strip metadata)  
**Competition Deadline:** January 1, 2027 *(re-verify live at `https://xenakis.web.auth.gr/rules/` before sending)*

---

## 1. Reconciled Context & Audit Resolution

This document unifies and reconciles all eight source files in the repository (`Crucial Operational Insight_ How AUTh Anonymizes Submissions.md`, `IX2026_Competition_Requirements_and_Compositional_Reference_Checklist.docx`, `IX2026_Past_Winners_Research_Dossier.docx`, `Zazie_Xenakis_Used_Stems_Technical_Record.md`, `Zazie_09_Inverse_Density_Pointillism_Processing_Log.md`, `Xenakis-Logic-Project-Audit (1).md`, `Xenakis-Logic-Audit-2026-11-29.md`, and `Xenakian_Composition_Analysis.pdf`).

### What Changed & What Is Resolved
| Item | Earlier Status (Nov 6–12) | Current Reconciled Status (Nov 29–30) | Action Needed |
|---|---|---|---|
| **Duration** | 6:04.497 (55.5s too short — ineligible) | **8:08.000** (bars 1–245 @ 120 BPM; tail to 8:08, < -80 dBFS at 8:01.466) | **Cleared.** Inside 7:00–15:00 rule (+1:08 margin). |
| **Audio Format & Headroom** | Earlier test hit 0 dBFS; Nov 12 at -1.1 dBTP | `Xenakis-44k1-24bit-Submission.wav`: Stereo 24-bit PCM, 44.1 kHz, **-24.1 LUFS**, **12.4 LU**, **-1.2 dBTP** (no limiter) | **Cleared technically.** Strip all metadata tags and rename to `<Title>.wav` before packaging. |
| **Sample Clearances** | Nov 12 audit flagged placeholder/library filenames (`Tunetank`, `Freesound`, YouTube ASMR IDs, `Bluezone`) | Composer confirmed **all samples are cleared**; audit ran while placeholder filenames were in Logic | **Cleared.** Do not list placeholder filenames in anonymous notes. |
| **Generative Stems Provenance** | Exact Python synthesis formulas documented for stems `05`, `08`, `09`; Backmask/Stride FX documented | Deployed in final timeline (`05`: 0:06–1:02; `08`: 1:08–2:37; `09`: 1:28–3:28; `06 Markov`: 3:28–4:00) | Reconcile `06` vs `09` track-header wording internally; keep public notes accurate and non-overclaimed. |
| **Prior Composer Works in Session** | Not flagged in Nov 12 summary | `Slippage Beyond the Hyperlink` (1:48–4:29) and `Ode to Spectral Synesthesia` (5:52–7:00) active in session | **Verify rights:** Confirm neither carries exclusive label/publisher rights. **Anonymity:** Never mention these titles (Juror **Volkmar Klien** teaches at the Linz institution that hosted *MEDIUM SONORUM*). |

---

## 2. Official Submission Guidelines & Operational Checklist

1. **Organizer:** Contemporary Music Lab, School of Music Studies, Aristotle University of Thessaloniki (AUTh), Greece.
2. **Deadline:** **January 1, 2027** (re-verify directly on `xenakis.web.auth.gr/rules/`).
3. **Eligibility:** Open to all ages/nationalities; **1 work per composer**; past Xenakis Competition winners cannot enter.
4. **Judging Protocol (Critical):** **100% blind / pure acousmatic listening** (~220–270 entries per edition). Composer name, country, bio, program notes, and often titles are withheld from the jury during evaluation. **Only the audio file wins Round 1.**
5. **Audio Specification:**
   - Fixed-media electroacoustic work (no live sound intervention), stereo (or up to 8 channels; stereo has won 1st Prize, e.g., Luis Quintana 2021 at 8:15).
   - **44.1 kHz, 16-bit or 24-bit, `.wav` or `.aiff`**, **7:00–15:00** duration.
   - Strip all embedded DAW/ID3/LIST/BEXT metadata chunks; name the audio file `<TitleOfThePiece>.wav` (no artist name).
6. **Rights Condition:** Must NOT be the object of any discographic or publication rights at submission (private/unlisted on Bandcamp or streaming; no commercial release or compilation placement). Concert performance is permitted.
7. **Entry Fee:** **€15** via AUTh research portal or bank wire (`IBAN GR98 0172 2020 0052 0200 2079 933`, `BIC PIRBGRAA`, reference: `"For Xenakis Competition 93224"`). Save receipt.
8. **Delivery Format:**
   - Single folder & ZIP named: `IX2026_Name_Surname_TitleOfThePiece`
   - Contents:
     1. `<TitleOfThePiece>.wav` (anonymous, tag-free 44.1 kHz / 24-bit stereo WAV)
     2. Single 2-page PDF Dossier (`IX2026_Name_Surname_TitleOfThePiece.pdf`):
        - **Page 1:** Contact info, eligibility confirmation, and short biography (secretariat intake + results/booklet use)
        - **Page 2:** Program note + Technical / Spatialization note (results announcement + Noesis Planetarium Concert Booklet)
     3. Fee payment receipt (PDF/image)
   - Send via **WeTransfer** to **`xenakis@auth.gr`** AND complete the separate **Google Form** registration.

---

## 3. Verified Architectural & Acoustic Profile of the 8:08 Work

### Sonic Palette (Verified Materials)
- **Physical / Tactile Acoustic Sources:** Bowed waterphone (recurring exact/near-exact motives + exposed closing tail), metallic sheets (`Sheets Of Metal` recurring across 4 unevenly spaced regions of 15, 16, 11, 15 bars), circuit-bent toy (extreme L/R channel energy shifts), high-voltage **Tesla coil** electrical transients.
- **Synthetic & Vocal-Spectral Layers:** Choir-like spectral synthesis (`Spectral choir repossessed` stack), `Dead Air Apparatus`, `Bowed Metal Space`, `Cave Insects`, `Circuit Monks` (sharing 5 identical millisecond-accurate attacks with `Cave Insects` around 4:22–4:32, including a 43 ms pair), descending spectral close.
- **Custom Python Stochastic Companion Stems (Seeded from Source DNA):**
  - `05_Source_Derived_Granular_Cloud` (Seed `194812`): 1,295 Hann-windowed grains (18–105 ms, speed 0.65–1.70x, uniform stereo pan), inhomogeneous Poisson onset rate following source energy $\lambda_{05}(t) = 2 + 14 E_{05}(t)$. Placed 0:06–1:02.
  - `08_Brownian_Liquid_Drift` (Seed `20261106`): 608 grains (35–150 ms), $\lambda_{08}(t) = 0.7 + 7 E_{08}(t)$, bounded Gaussian random walks governing correlated pan ($p_{k+1} = \text{clip}(p_k + \epsilon_k, -0.95, 0.95)$) and playback speed ($r_{k+1} = \text{clip}(r_k + \eta_k, 0.55, 1.70)$). Placed 1:08–2:37.
  - `09_Inverse_Density_Pointillism_2` (Seed `20261106`): 456 events, inverse-energy Poisson intensity $\lambda(t) = 0.45 + 2.4[1 - E(t)]$ (denser in sparse/quiet passages), 6 resonant frequencies `{223, 307, 419, 557, 739, 997} Hz` with log-Gaussian perturbation, 100–550 ms damped FM sinusoids (~50% fused with source grains), later fragmented through Backmask / Stride FX (1/8 tempo-synced modulation). Placed 1:28–3:28, handing off cleanly to `06_Markov_Texture_Mutations` (3:28–4:00).
- **Temporal & Micro-Rhythmic Structure:** Steady 120 BPM / 4/4 reference frame, yet **100% of MIDI attacks fall off the straight sixteenth-note grid** (480 PPQ).

### Measured Acoustic Trajectory (15-Second Windows, `Xenakian_Composition_Analysis.pdf`)
1. **0:00–1:00 | Particulate Emergence & First Rupture:** Sparse dark opening (-40.7 → -31.7 dBFS), sharp transient at 0:30 (-3.28 dBFS peak), abrupt rarefaction at 0:45 (bass power <120 Hz drops to **5.75%**).
2. **1:00–3:30 | Coalescence & Gravitational Condensation:** Channel correlation rises to **0.85–0.89**; sustained mass builds (-22.9 dBFS); spectral bifurcation at 2:15 (928 Hz centroid over bass); downward condensation by 3:00 (**67.73%** power <120 Hz, centroid 397 Hz).
3. **3:30–5:45 | Spatial Destabilization & Proliferation:** Correlation drops to **0.36** (3:30) and **0.21** (4:45); circuit-bent toy, bowed waterphone, shared multi-timbral attacks, and metal recurrences; rarefaction pocket at 5:15–5:45 (-33 dBFS).
4. **5:45–6:45 | Macroscopic Condensation (Principal Culmination):** Sustained energy surges to **-16.95 dBFS**; sub-120 Hz spectral share hits **90.26%** (6:15) and **90.75%** (6:30); centroid drops to **99–105 Hz**; stereo correlation collapses to **0.15** (maximally wide low-frequency pressure).
5. **6:45–7:15 | Catastrophic Phase Transition (87-Point Spectral Reversal):** At 6:45, sub-120 Hz power plummets **86.92 percentage points** (**90.75% → 3.83%**) while spectral centroid spikes nearly 40× (**105 Hz → 2,850 Hz → 4,006 Hz**), peaking at **-1.23 dBFS** (Tesla coil & metallic impulsive discharges).
6. **7:15–8:08 | Residual Matter & Extinction:** Brief low-frequency residue (73.97–78.61% <120 Hz at -28.6 dBFS) dissolves into exposed bowed waterphone (7:48–8:02) and silence (-90.59 dBFS).

---

## 4. 2026 Jury Ears & Past-Winner Precedents

### Past Winners' Conceptual Archetypes (Editions 1–5)
- **Single-noun physical/electromagnetic/biological phenomena:** *Indução* (1st, 2025), *Foxglove* (1st, 2023), *Topophilia* (1st, 2017), *Husk No. 2* (2nd, 2023), *Reverie* (2nd, 2021), *Replica* (3rd, 2017), *Fake* (3rd, 2025), *Hybris* (HM, 2025).
- **Concise tactile/process phrases:** *Junkyard Construction: Why Stop the Swing?* (1st, 2021 — stereo, 8:15), *So…is coming…* (1st, 2019), *Vortex Flow* (3rd, 2023), *Directionality* (HM, 2023), *branch—splinter—moss* (HM, 2021).
- **What NEVER wins:** Long technical/DSP descriptions (*"Stochastic Markov Study"*), cinematic/horror clichés (*"Tormented"*, *"Dark Fantasy"*, *"Miasma"*), or derivative Xenakis titles (*"Metastasis"*).

### 2026 Jury Alignment
- **Daniel Teruggi (Chair, ex-INA-GRM):** Reduced listening (abstraction from literal source recognition), restrained large-scale cyclical morphology, spatial diffusion quality.
- **Panayiotis Kokoras (AUTh / UNT):** *Holophony* (varied timbres uniting into composite gestures), timbre as primary structural form, tactile sound, spatial sound, synesthesia.
- **Volkmar Klien (Anton Bruckner Univ., Linz):** Cross-modal perception and bodily/spatial presence. *(Do NOT reference "Hyperlink" or Linz work titles.)*
- **Teresa Carrasco (HKB Bern):** Art/science/technology nexus, multi-sensory critical engagement.
- **Eli Fieldsteel (UIUC / SuperCollider):** Expressive, richly detailed gestural density.

---

## 5. Comprehensive Title Evaluation Matrix

| Rank | Candidate Title | Conceptual Frame | Fit to 8:08 Piece | Fit to Winners & 2026 Jury | Risks / Notes |
|---:|---|---|---|---|---|
| **1** | ***Fulgurite*** | Glass tube formed when high-voltage discharge strikes particulate sand/silica | Unites granular clouds + immense pressure + 6:45 Tesla coil arc + glassy bowed-waterphone decay | Mirrors *Foxglove* (2023 1st) & *Indução* (2025 1st); tactile + physical + poetic; 1 memorable word | None; requires zero program-note crutch to land acoustically |
| **2** | ***Dielectric*** | Insulating medium holding accumulating charge until breakdown voltage sparks | Mirrors sub-bass pressure build (5:45–6:45) shattering into electrical transients (6:45–7:15) | Direct lineage to *Indução* (2025 1st); crisp art-science resonance for Carrasco/Teruggi | Slightly colder/more clinical than *Fulgurite*, less organic waterphone resonance |
| **3** | ***Cavitation*** | Pressure-driven void formation & violent collapse in fluid into high-frequency shockwaves | Unites Brownian liquid drift, waterphone, inverse-density voids, and the 6:45 pressure-to-impulse collapse | Matches *Vortex Flow* / *Indução*; deeply Xenakian fluid-shockwave physics | Very strong acoustic-physics fit; slightly more technical-sounding |
| **4** | ***Sublimation*** | Direct phase transition from dense solid mass to rarified high-energy dispersion | Matches the abrupt 90.75%→3.83% sub-120 Hz / 105→4,006 Hz leap at 6:45 without a middle bridge | Classic Teruggi/GRM elemental-physics register; elegant 1-word title | Slightly familiar word; slightly less singular than *Fulgurite* |
| **5** | ***Meniscus*** | Curved boundary where liquid surface tension meets solid friction | Fits waterphone friction, liquid drift, and the porous mass/pointillism threshold | Fits *Topophilia* / *Husk* tactile intimacy (Kokoras tactile sound) | Underplays the violent 6:45 high-voltage discharge compared to #1–#3 |
| **6** | ***Skin Effect*** | Alternating current crowding to the outer surface at high frequencies, hollowing the core | Connects induction/electrical arcs + tactile membrane + hollowing of the sub-bass core at 6:45 | Resonates with Kokoras (tactile) & Dignart (*Indução*) | Two words; slight risk of distracting literal/bodily associations |

**Top Recommendation:** ***Fulgurite*** (with ***Dielectric*** or ***Cavitation*** as close runners-up depending on whether you prefer organic/vitrified materiality, electrical breakdown, or fluid-pressure collapse).

---

## 6. Exact Winning 2-Page PDF Dossier (*Cavitation*)

> **Finalized Deliverable:** `IX2026_Zazie_Kanwar-Torge_Cavitation_Dossier.pdf` (2-page submission-ready PDF at the repository root), paired with `submission/Cavitation_Checklist_and_Form_Answers.txt` and `submission/Cavitation_Program_and_Technical_Notes.md`.

### Page 1 — Secretariat Intake, Eligibility & Biography *(Populated)*
- **Work Title:** *Cavitation*
- **Year of Completion:** `2026`
- **Duration:** `08'08"` (`08:08.000 / 488.000 s`)
- **Format:** `2-Channel Stereo (Fixed Media) — 44.1 kHz / 24-bit PCM WAV (Cavitation.wav)`
- **Composer:** `Zazie Kanwar-Torge (Artistic moniker: Zazie Productions)`
- **Nationality / Country:** `United States of America (USA)`
- **Address / Contact:** `2 Powers Dr, Asheville, North Carolina 28806, USA` | `zaziediya@gmail.com` | `+1 (864) 430-0606`
- **Websites:** `https://zazieinstitute.org` | `https://horror.zazieproductions.com`
- **Eligibility & Rights Declaration:** `100% composer-owned unpublished work (© Zazie Kanwar-Torge; no third-party discographic label or publishing contract). Not a previous prize winner.`

### Page 2 — Program Note & Diffusion Specifications *(Anonymous Copy)*
See `submission/Cavitation_Program_and_Technical_Notes.md` and `IX2026_Zazie_Kanwar-Torge_Cavitation_Dossier.pdf` (Page 2) for the exact timestamped Program Note and 4-row Loudspeaker Diffusion Specification table formatted directly after your verified IX2026 dossier layout.
