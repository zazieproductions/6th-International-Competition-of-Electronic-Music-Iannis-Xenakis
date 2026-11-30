# Xenakis competition | Logic session audit

## Audio delivery

Logic bounced the project’s stereo output from bar 1 through the downbeat of bar 245. Include Audio Tail was enabled, normalization was off, and the existing mix and automation ran through the bounce. The WAVs preserve the result of automation as audio. The editable curves remain in the Logic project.

| File | Format | Measured duration | Integrated loudness | True peak |
| --- | --- | ---: | ---: | ---: |
| Xenakis-48k-32float-Master.wav | Stereo 32-bit float PCM, 48 kHz | 8:08.000 | −16.7 LUFS | +6.3 dBTP |
| Xenakis-44k1-24bit-Submission.wav | Stereo signed 24-bit PCM, 44.1 kHz | 8:08.000 | −24.1 LUFS | −1.2 dBTP |

The float archive preserves the Logic output above digital full scale. The submission WAV comes from that same render, with −7.5 dB of fixed gain, sample-rate conversion, and triangular dither. Both measure 12.4 LU of loudness range. No limiter, time edit, or fade was applied to the submission copy. The original bounce falls below −80 dBFS around 8:01.466 and runs through 8:08. The threshold is a measurement convention and does not identify an exact perceptual cutoff.

The published call asks for a stereo WAV or AIFF at 44.1 kHz, 16 or 24 bits, with a duration of 7–15 minutes. The submission WAV satisfies those audio specifications. The call is anonymous. See [published call and submission requirements](https://musiquecontemporaine.org/aides-concours-appels/6th-international-competition-electronic-music-iannis-xenakis).

## What the arrangement shows

The Logic grid displays 120 BPM and 4/4. At this grid rate, a downbeat at bar b corresponds to 2(b−1) seconds, and bar 211 falls at 7:00. A region’s edges show its placement and overlap in the session. Fades, automation, source silence, and processing can make its audible boundaries differ.

| Material observed in Logic | Placement | What the placement supports |
| --- | --- | --- |
| Source-Derived Granular Cloud | Bars 4–32, 0:06–1:02 | A 56-second opening cloud interval. |
| Brownian Liquid Drift | Bar 34 beat 3 to shortly after bar 79 beat 2, about 1:08–2:37 | A drift layer that enters ahead of the pointillist material and overlaps it for about 69 seconds. |
| Inverse Density Pointillism | Bar 45 to just past bar 105, 1:28–3:28 | Two contiguous clips joined at 1:35. The track header says Markov, while the two region names identify pointillism. |
| Markov Texture Mutations | Bars 105–121, 3:28–4:00 | A distinct 32-second audio region on the Bass Metals track, entering at the handoff from pointillism. |
| Slippage Beyond the Hyperlink | Bar 55 to about bar 135, 1:48–4:29 | A long layer spans the Brownian/pointillist overlap, the pointillist/Markov handoff, and the following section. |
| Circuit-bent toy and waterphone gestures | Toy at bars 123–139, 4:04–4:36, with several waterphone entries in and around this interval | A concentration of short, overlapping source gestures. The toy region’s name identifies panning as a relevant parameter. |
| Microscopic Stochastic Study | Bars 169–187, 5:36–6:12 | The visible placement spans 36 seconds despite “30s” in the region name. |
| Ode to Spectral Synesthesia | Bars 177–211, 5:52–7:00 | A 68-second region that overlaps the stochastic study and reaches the seven-minute point. |
| Tesla Coil and closing additions | Tesla Coil at bars 205–223, 6:48–7:24. A later composite runs 7:18–7:58, and a bowed-waterphone region runs 7:48–8:02. | The closing extension crosses the eligibility threshold with overlapping material and moves into an exposed final waterphone layer. |

Sheets Of Metal recurs four times with region lengths of 15, 16, 11, and 15 bars. That is documented recurrence with variable spacing, useful as a concrete description of the large-scale form. The muted Mythic Folk Horror MIDI regions and the overlapping active bounce-in-place audio also show why track count, region count, and audible layer count are different.

## Mathematical claims and their evidence

- **Granular synthesis.** A source-derived granular render is present. If the patch is available, document grain duration and its spread, grains per second, reading-position variation, and the grain window. The density of arrangement regions and the density of grains inside this render are different measurements.
- **Brownian drift.** The timeline establishes where the Brownian-labeled render plays. A discrete random-walk model can be written x[n+1] = x[n] + ε[n]. Identify the actual parameter, increment distribution, step interval, and boundary behavior from the generator before giving that equation as the implementation.
- **Markov mutation.** The render’s name and placement are established. A first-order model uses transition probabilities Pᵢⱼ = Pr(S[n+1] = j | S[n] = i). Document the actual states and transition matrix if recoverable. A finished WAV and a region label do not establish those values.
- **Inverse density and pointillism.** The split render and its placement are established. Specify which density the generator estimates and which event rate or control it changes before claiming a particular inverse law. An onset count by time window would measure the rendered result, with results dependent on the detector and window.
- **Dynamic stochastic synthesis.** Reserve this specific label for an implementation where stochastic updates shape waveform breakpoints or their timing at synthesis time. The presence of stochastic textures, granular processing, and a study bearing “Stochastic” in its name does not by itself establish that implementation.

## Draft anonymous work note

In this stereo fixed-media work, I place a source-derived granular cloud at the opening and let a drifting layer run underneath a field of discrete events. The drift and pointillist material coexist for just over a minute. Around 3:28, the pointillist field gives way to a mutation texture, while an underlying layer continues across the change. Later, bowed waterphone, circuit-bent toy, metal, and electrical recordings bring the focus back to individual attacks and resonances. I use overlap, spacing, and the duration of decays to move between continuous masses and isolated sounds.

## Audit scope and eligibility checks

The arrangement exposes track numbers through 90. The primary view returned 67 track lanes and 73 regions, with remaining lanes nested in collapsed stacks. This audit documents visible arrangement evidence and measures the complete stereo render. It does not establish every plug-in setting, automation breakpoint, MIDI event, underlying generator parameter, or source license. An end-to-end perceptual A/B against live Logic playback was not performed.

Active regions include prior pieces by title and files whose names contain apparent external source identifiers, including YouTube-style IDs and sample-library or contributor names. Confirm the source terms and any required credits, particularly where previously published excerpts are reused. The published-rights condition applies to the submitted work. How the organizer treats excerpts of already published works should be confirmed if any remain in the entry. Keep identifiable source and project details in the private audit unless the entry instructions call for them.
