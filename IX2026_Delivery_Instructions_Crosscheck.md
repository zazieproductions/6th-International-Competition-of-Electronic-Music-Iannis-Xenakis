# IX2026 — Delivery Instructions Cross-Check

**Cross-checked:** 30 November 2026
**Primary source:** official rules page, <https://xenakis.web.auth.gr/rules/> (retrieved live)
**Secondary sources:** [CallOpen.art listing](https://callopen.art/open-calls/0d5c4a67-6870-4a47-9971-26088bf60b24), [Ulysses Platform listing](https://ulysses-platform.eu/opportunity/6th-electronic-music-international-composition-competition-iannis-xenakis), [Google registration form](https://forms.gle/A8u8zDbcwYSkgGnPA), [reMusik listing](http://en.remusik.org/opportunity-20221006/)
**Documents reconciled:** `IX2026_Submission_Master_Guide.pdf`, `Crucial Operational Insight_ How AUTh Anonymizes Submissions.md`, `IX2026_Competition_Requirements_and_Compositional_Reference_Checklist.docx`, `submission/Cavitation_Checklist_and_Form_Answers.pdf`

---

## 1. The official application, verbatim in substance

> "All applicants should submit a **single zip file** containing the following files **inside a single folder**:
> **i.** A short biography, contact information, and information about the piece in the following formats: (.doc, .txt, .rtf or .pdf).
> **ii.** 1 Audio file (.aiff or .wav format, 16bit or 24bit at 44,1kHz sampling rate) containing the **stereo version** of the piece.
> **iii.** Additionally, for multichannel pieces the audio files corresponding to each of the channels inside a separate folder along with set-up/routing information on a separate sheet.
> **iv.** Please include also a **pdf copy of the payment receipt** for the 15€ entry fee.
> – Please name the ZIP file as following: **IX2026_Name_Surname_TitleOfThePiece** (e.g. IX2026_Nick_Edison_Title).
> – Please use this **Application Form** to register your details and then send your piece to **xenakis@auth.gr** by using large files transfer services (WeTransfer etc)."

## 2. Requirements matrix

| Requirement (official) | Status | Where satisfied |
|---|---|---|
| Anonymous entry; one work per composer; no prior Xenakis winners | ✅ compliant | Eligibility unchanged; declaration on dossier p. 1 |
| Electroacoustic, fixed media, diffused by loudspeakers, no live intervention | ✅ | Dossier p. 1 ("Medium"), p. 2 ("Format") |
| Max. 8 channels | ✅ (2 of 8 used) | Stereo reduction only — 8-channel element (iii) not required |
| Duration 7–15 minutes | ✅ 08'08″ | Dossier p. 1 and p. 2 |
| Stereo .wav/.aiff, 16 **or** 24-bit, 44.1 kHz | ✅ | `Cavitation.wav`, 44.1 kHz / 24-bit signed PCM, per `Xenakis-Logic-Audit-2026-11-29.md` |
| No discographic or publication rights | ✅ | Declaration on p. 1 |
| (i) Short bio + contact + info about the piece, as .pdf | ✅ | **This dossier**, pages 1–2 |
| (iv) PDF copy of the €15 receipt | ⬜ outstanding | Paid by the composer; save the portal/wire receipt as PDF into the folder |
| ZIP named `IX2026_Name_Surname_TitleOfThePiece` | ✅ planned | `IX2026_Zazie_Kanwar-Torge_Cavitation.zip` |
| Folder inside the ZIP, files inside that folder | ✅ planned | `IX2026_Zazie_Kanwar-Torge_Cavitation/` |
| Google Form registration | ⬜ outstanding | <https://forms.gle/A8u8zDbcwYSkgGnPA> |
| Send via WeTransfer to `xenakis@auth.gr` | ⬜ outstanding | Deadline **1 January 2027** |
| Entry fee €15 | ⬜ outstanding | <https://rc.auth.gr/en/conference/19> or wire to IBAN GR98 0172 2020 0052 0200 2079 933, ref. "For Xenakis Competition 93224" |

## 3. Corrections to the repository's earlier assumptions

1. **Bit depth.** `Crucial Operational Insight…md` states the master must be resampled to "44.1 kHz / 16-bit". The official rule permits **16 or 24 bit**. The 24-bit `Cavitation.wav` is compliant and is the better master; no down-conversion is needed.
2. **The dossier is not a mandated two-page form.** The rules require only *a* biography + contact + piece information, in `.doc/.txt/.rtf/.pdf`. The house two-page split is followed here: page 1 (*Secretariat Dossier · Composer & Work Record*) carries every required field — work-record table, composer contact table, short biography and the note to the secretariat; page 2 (*Anonymous Jury Sheet · Program & Diffusion Notes*) is safe to lift for blind adjudication and for the concert booklet.
3. **The registration form asks for more than the checklist recorded.** Required fields: Name, Surname, Contact email, **Age bracket**, **Gender**, Nationality, Title of Composition, Duration (entered as `8' 08''`). Age and gender are marked "only for statistical purposes" but are required. The existing `submission/Cavitation_Checklist_and_Form_Answers.pdf` omits both — answer them when registering.
4. **Receipt placement.** The receipt PDF goes *inside* the submitted folder (item iv), not only into the email body or the WeTransfer message.
5. **Deadline confirmed.** 1 January 2027 is now verified on the live rules page, not only via archived secondary listings.
6. **Minor:** the official page prints the BIC as `PIRBGRAΑ` (final character a Greek alpha); the repository record has `PIRBGRAA`. Irrelevant if paying by card through the portal — pay by portal if possible.
7. **No rights registration is asserted.** The earlier *Spectral Ode to Synesthesia* dossier stated "BMI registered". The repository contains no BMI/ISRC/IPI record, and `Zazie_Xenakis_Used_Stems_Technical_Record.md` explicitly declines to assume any such identifier, so the current dossier claims only 100% composer ownership and the absence of any discographic or publication rights.
8. **Anonymity hygiene carried into the PDF.** Document metadata is stripped of the author name and keywords, page 2 contains no name, address, email, phone, institution or career credits, and no prior work titles (Slippage Beyond the Hyperlink, Spectral Ode to Synesthesia, The Ear Has No Interior) appear anywhere in the file. Source-library identifiers named in `Xenakis-Logic-Project-Audit (1).md` (Pixabay/Freesound IDs, ASMR library names) were deliberately kept out of the public dossier and are described only in generic material terms.

## 4. Jury (confirmed on the live page)

Daniel Teruggi (AR/FR) — Chair · Teresa Carrasco (ES) · Eli Fieldsteel (US) · Volkmar Klien (AT) · Panayiotis Kokoras (GR/US). Five works are distinguished; prizes €600 / €400 / €300; concert in November 2027.

---

## 5. Final assembly recipe

```bash
# 1. Metadata-free master (lossless)
ffmpeg -i "Xenakis-44k1-24bit-Submission.wav" -map_metadata -1 \
  -fflags +bitexact -c:a pcm_s24le -ar 44100 -ac 2 "Cavitation.wav"
ffprobe -v error -show_format -show_streams "Cavitation.wav"   # 44100 Hz, 2 ch, 488.000 s, no tags

# 2. Folder + zip
mkdir -p IX2026_Zazie_Kanwar-Torge_Cavitation
cp Cavitation.wav \
   IX2026_Zazie_Kanwar-Torge_Cavitation_Dossier.pdf \
   IX2026_receipt_EUR15.pdf \
   IX2026_Zazie_Kanwar-Torge_Cavitation/
zip -r IX2026_Zazie_Kanwar-Torge_Cavitation.zip IX2026_Zazie_Kanwar-Torge_Cavitation/

# 3. Register on the Google Form, then WeTransfer the zip to xenakis@auth.gr
```
