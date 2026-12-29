# Owner timing check

Windows Science-Fair-Birds, clean isolated revision `1e4200dded9834231f19022f5a792df41faeb122`. The private file is `Private/OwnerV1/Timing.lrc` relative to the film folder. UTF-8, LF, no BOM or trailing newline. The 1,268 bytes contain 30 strictly increasing starts and 194 whitespace-delimited words. SHA-256 is `96f6c36d022aa4d0f4c978da4f2eb6120f821cf0be46abbfe0b417f3cdae2576`.

## Clock and confidence

Preserve the supplied starts on the decoded source clock. First 0.04 s, last 116.15 s. The local recording decoded to 1,930,786 mono samples at 16 kHz, or 120.674125 s. The last 10 ms RMS window above −45 dBFS began at 119.85 s. All starts fit inside 120 s. No previous edit offset was applied. Source and reading hashes were unchanged after testing.

- **Repeated openings.** For each of 18 later occurrences with identical normalized text, I compared the first 2.65 s or less against earlier occurrences. I used normalized log spectral bands from 40 ms windows at 10 ms steps and searched ±900 ms. The best match per occurrence differed from its supplied relative start by 10–200 ms, median 90 ms. This measures relative timing of the mix, including accompaniment. It cannot establish absolute vocal onset.
- **Opening pairs.** The 167-row and 154-row offline readings each matched the first two normalized tokens of 10 cues within ±750 ms, using the nearest candidate. Median absolute start errors were 240 and 285 ms. Only 4 and 5 respectively were within 200 ms. The derived 79-row subset matched 4 openings, 2 within 200 ms. It is not independent confirmation.
- **Interior positions.** I matched unambiguous adjacent pairs within each source interval, allowing 750 ms early and up to 200 ms late for the second member. Both original readings had to score each retained position at least 0.50 and agree within 200 ms. This supports 57 of 164 interior starts. Treat the other 107 as uncertain. No interior starts met this test in cues 5, 7, 11, 13–19 or 24–30. Both readings share a recognizer, so even the supported positions are estimates.

## Breaks and holds

Numbers are one-based cue indices. End estimates below are provisional. The full mix remains audible across these gaps, so a lack of recognized words cannot establish silence.

| Cue | Supplied start to next start (s) | Boundary evidence |
|---|---|---|
| 12 | 39.60–44.89 | One reading ends at 42.46, leaving 2.43 s. |
| 14 | 47.89–54.82 | One reading ends at 53.22, leaving 1.60 s. |
| 18 | 64.15–64.74 | Only 590 ms between starts. Preserve the short interval. |
| 23 | 81.38–90.45 | Last matched onset 83.54. One reading and the derived subset end at 84.30 and 84.58, leaving 5.87–6.15 s. |
| 27 | 102.12–107.59 | One reading ends at 106.74, leaving 0.85 s. |
| 29 | 110.47–116.15 | No reliable final pair. Relative opening agrees with cue 14 within 30 ms. |
| 30 | 116.15–120.00 | No reliable final pair. Relative opening agrees with cue 27 within 120 ms. The 3.85 s available before cut includes the fade. |
