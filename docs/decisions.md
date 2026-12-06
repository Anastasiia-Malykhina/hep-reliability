# Decisions

Analysis choices are written here **before** any reliability number is computed. Each entry has a date, the
choice, the reason, and who decided. Entries are never edited after results exist; a change gets a new entry.

## Decided

| Date | Decision | Reason | By |
| --- | --- | --- | --- |
| 2026-11-26 | Random seed 20261126 for everything (in `config.yaml`). | Reproducible draws. | AI assistant, plumbing |
| 2026-11-26 | Stage 0 participants of dataset A: sub-032 (named in the brief) plus sub-034, sub-038, sub-047, sub-090, drawn at random with the seed from the 64 other participants who have usable EEG and ECG. | Avoid hand-picking clean recordings. | AI assistant, plumbing |
| 2026-11-26 | Stage 0 sessions of dataset B: 01, 05, 09. | They are stored together in the archive, which limits the download. They are not spread over the 60 sessions. | AI assistant, plumbing |
| 2026-11-26 | Stage 0 CFA check: spread across channels of the heartbeat-locked average, maximum within ±50 ms, must exceed all 200 random-time averages. | Fixed before the first run. | AI assistant, plumbing |

These are data-check choices. None of them is an analysis decision for Stage 1 or later.

## Open, raised by Stage 0 (yours to decide, before Stage 1)

1. **Dataset A go/no-go.** The written criterion (visible CFA at 0 ms in all five) is not met: sub-038 and sub-090
   fail the planned check on the EEG as recorded; sub-090 passes the supplementary filtered check, sub-038 does not. Accept
   the dataset on the grounds given in `reports/stage0_report.md`, check five more participants first, or stop?
2. **Exclusion rule for noisy ECG.** sub-038 has 3.7% implausible intervals, under the 5% limit, but the detector
   disagrees with the pulse sensor. Is 5% the exclusion rule for the real analysis, and is a pulse cross-check
   part of it?
3. **R-peak validation rule for dataset B.** The library detector marks the wrong wave in 16 of 60 sessions.
   What check must your own detector pass per session before a session is used?
4. **Sessions 1–14 of dataset B.** Their ECG has a different shape and a QRS about four times smaller. Keep
   them, analyse them separately, or exclude them? This has to be decided before looking at HEP reliability.
5. **Reference branch for dataset B.** It has no TP9/TP10, so "linked mastoids" cannot be run there. Drop that
   branch for dataset B, or name a substitute in advance?
6. **High-pass branch for dataset B.** The shared data are already high-pass filtered, so the 0.1 Hz branch is
   close to a no-op there.

## Still to be written before Stage 1 (from the brief, not yet decided here)

Time windows, electrodes, baseline, exclusion rules, the pipeline grid, the number of permutations.
