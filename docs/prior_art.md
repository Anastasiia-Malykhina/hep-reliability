# Prior art: reliability of the heartbeat-evoked potential

Search date: 2026-11-26. The question: has someone already published (a) split-half or internal-consistency
reliability of the HEP, (b) a curve of reliability against number of heartbeats, (c) HEP reliability across
many preprocessing pipelines, or (d) HEP stability across many days?

**Answer: not found.** What exists is one small three-session study and several reviews that document how much HEP methods vary between studies.

## How the search was done

| Source | Query | Records |
| --- | --- | --- |
| PubMed | HEP terms in title/abstract, 2021–2026 | 164 |
| PubMed | the same AND reliability / test-retest / psychometric / internal consistency / split-half / intraclass / reproducib* / stability | 9 |
| PubMed | the same AND number of heartbeats / trials / epochs, signal-to-noise, data quality, measurement error | 0 |
| PubMed | the same AND multiverse / preprocessing / pipeline / analytic flexibility / methodolog* | 13 |
| PubMed | titles of all 164 scanned for reliability-related words | 2 more, neither relevant |
| Europe PMC, preprints | "heartbeat-evoked" in title AND reliability / test-retest / split-half | 1 |
| Europe PMC | papers citing Verdonk et al. 2021 | 13 |
| Web search | three queries on HEP reliability and number of heartbeats | — |

Limits: titles and abstracts only, no full texts. Every description in the tables below is taken from an abstract or
a database record, and says so where less than the abstract was read. Not searched: PsyArXiv and OSF directly, Google Scholar,
conference abstracts, theses. Two broader Europe PMC queries timed out and were not repeated. A study that
reports HEP reliability as a side result without saying so in the abstract would be missed.

## Closest work

| Study | What it did | Relation to this project |
| --- | --- | --- |
| Verdonk et al. 2021, Psychophysiology, doi:10.1111/psyp.13891 | 17 participants, 5 min rest, three sessions. Abstract: HEP shows "very poor reliability over time at the individual level". | The one test-retest study found. One pipeline, no internal consistency, no beats-needed curve. The ICC of 0.25 quoted in the brief is **not verified**: it is not in the abstract and the full text was not accessible. |
| Steinfath et al. 2026, Psychophysiology, doi:10.1111/psyp.70297 | Systematic review of methods in 132 M/EEG studies. Abstract: under 33% of studies had enough statistical power, and reported effect locations varied substantially. | Documents the between-study variability that Q1 quantifies. Abstract only; whether it discusses the number of heartbeats needed was not checked. |
| Virjee et al. 2026, Soc Cogn Affect Neurosci, doi:10.1093/scan/nsag057 | Review of HEP derivation methods. Abstract: inconsistent parameter use and reporting (window, filters, baseline, epoch length, minimum RR interval, rejection threshold, CFA removal). | Background for Q1. Abstract only; it does not mention the number of heartbeats needed, so it is not evidence for or against the Q2 gap. |
| Steinfath et al. 2025, "Validating genuine changes in heartbeat-evoked potentials using pseudotrials and surrogate procedures" (PMID 40800754) | Abstract: argues for surrogate heartbeat analysis (shuffling heartbeat timing) and pseudotrial correction to control for spurious HEP effects. | Method for the surrogate control. Found in the Europe PMC list of papers citing Verdonk et al. 2021. Abstract only. |
| Coll et al. 2021, Neurosci Biobehav Rev, doi:10.1016/j.neubiorev.2020.12.012 | Systematic review and meta-analysis of HEP and interoception. | Background on heterogeneity of methods. |
| Wilkinson et al. 2026, Biol Psychiatry CNNI, doi:10.1016/j.bpsc.2026.04.012 | Meta-analytic review of HEP properties in health and disease. | Background. Abstract not read in detail. |
| Gautier et al. 2025, Psychophysiology, doi:10.1111/psyp.70206 | Two-component description of the HEP. | Source of the time windows in the brief. |
| Kandasamy et al. 2026, "Silent brains isolate the heartbeat-evoked potential", bioRxiv preprint, doi:10.64898/2026.07.22.740079 (the "Silent brains" preprint already listed in the brief) | Abstract: clinical EEGs of 39 people with isoelectric-appearing brain activity against 118 heart-rate-matched people with normal EEG, with pseudotrial correction, to separate the cardiac artifact from the HEP. | About cardiac-artifact separation, not reliability; the abstract reports no reliability estimate. Relevant to the CFA branch of the pipeline grid. Abstract only (Europe PMC preprint record). |
| Zhou et al. 2026, Biol Psychiatry, doi:10.1016/j.biopsych.2026.05.015 | HEP differences in depression replicated across cohorts. | Replication of a group effect, which is a different question from measurement reliability. |

## Open multi-person, multi-session EEG + ECG datasets

| Dataset | People × sessions | ECG | Verdict |
| --- | --- | --- | --- |
| OpenNeuro ds004148 (Wang et al. 2022) | 60 × 3 | No (61 EEG channels, checked in the channel file of sub-01) | Ruled out, as in the brief. |
| OpenNeuro ds007176, "Longitudinal EEG Test-Retest Reliability in Healthy Individuals" | 45 folders × up to 4–5 sessions, rest eyes open and closed, CC0, 22.6 GB | No (58 EEG + HEOG + VEOG in the channel file of the first participant) | Ruled out unless other participants have an ECG channel; only one was checked. |
| OpenNeuro ds003670 (Gebodh et al. 2021) | 25 folders × up to 6 sessions, CC0, 77.5 GB | Yes (a channel named ECG) | Recorded during transcranial electrical stimulation with a tracking task. Stimulation artifacts make it a poor fit for a resting HEP. |
| COG-BCI (Hinss et al. 2023, Scientific Data, PMC9918545) | 29 × 3 (abstract) | Not verified: the abstract does not mention ECG and the files were not inspected | Four cognitive tasks (MATB, N-Back, PVT, Flanker). Whether it has ECG and enough resting data is unknown. Worth checking only if a multi-person, multi-session set becomes necessary. |

**Bottom line:** no open dataset was found that has many people, several sessions, resting EEG and ECG together.
The two-dataset design in the brief (many people once, one person many times) stands.
