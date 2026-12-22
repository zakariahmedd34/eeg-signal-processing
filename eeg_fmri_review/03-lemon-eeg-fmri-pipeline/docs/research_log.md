# Research log — sprint 2026-12-15 (03: dataset selection and pipeline development)

Format per entry: question · dataset · n · method · parameters · result · interpretation · limitation · next.
Labels: **[published]** = from a paper; **[ours]** = we ran it; **[hypothesis]**; **[assumption]**; **[decision]**; **[failed]**.

## 01:40 Local resources
- [ours] C: has 25 GB free (95 % full); 8 GB RAM; internet ~2–3 MB/s from the LEMON server. Docker installed but **not running**; no MATLAB.
- [ours] `eeg_analysis_with_mne/` notebooks 01–10 read for style: sequential cells, a markdown "why" before each step, simple English.
- [ours] `mini-project-2/` (LEMON, 5 older people) has a validated fMRI pipeline (own motion correction r ≈ 0.96 with LEMON motion) and EEG
  source connectomes. Raw data had been deleted; derivatives (regional time series) kept → re-used, not rewritten.
- [ours] `02-lemon_dataset_and_papers.pdf` read. Corrections found during this sprint: (1) Kumral's EEG bands are delta 1–3, theta 4–8,
  alpha 8–12, beta 15–25 Hz ("1–12 Hz" is a summary); (2) O'Byrne is now a full paper (Franco-O'Byrne et al., NeuroImage 2025), not only a
  conference abstract, and its WMH measure is the **lesion count** from LST-LGA; (3) Kumral used its own EEG cleaning, not the LEMON-preprocessed files.
- [decision] New, separate folder `eeg_fmri_review/03-pipeline-development/` with its own `.venv` (nilearn 0.14.1, MNE 1.13.2, statsmodels, fooof 1.1).

## 01:50 Dataset selection
- [ours] LEMON availability tables downloaded: 64 older and 138 young people have preprocessed EEG + rs-fMRI + T1 + FLAIR.
- [decision] Sample: the first 20 older + first 10 young eligible IDs (ID order = not chosen by data). The 5 mini-project-2 people are among the 20.
  Size: ~430 MB per new person (fMRI raw 360 MB), ~11 GB in total. Fits on C:. Google Drive is reachable through the connector
  (search works) but **not needed** (enough local space) and not practical for multi-GB binary files through this connector.
- [failed] A parallel download started with a wrong subject list (two IDs glued together, "sub-010024sub-010023") → 6 FAILED lines in the
  manifest; process stopped, folder removed, restarted correctly.
- [ours] sub-010047 and sub-010049: the LEMON **preprocessed** folders are empty (LEMON preprocessing failed for them; Kumral reports
  "faulty preprocessing N = 7"). → no skull-stripped T1 → no WMH for these two (raw FLAIR exists). EEG and our own fMRI are not affected.

## Literature (see literature_findings.md)
- [published] Kumral 2020: older = lower SD-BOLD and lower delta/theta/alpha SD-EEG, higher beta SD-EEG; **no EEG–BOLD association**.
- [published] Franco-O'Byrne (preprint 2024 / NeuroImage 2025): WMH ~ aperiodic exponent (rho −0.40), not alpha power. No fMRI.
- [published] Park & Tarpey 2026, Park 2026 (preprints): eigenmode fusion improves age prediction; no null tests; no code.
- [hypothesis H1] In SVD, EEG and BOLD features are decoupled more than in controls (neurovascular coupling) — not testable in LEMON.
- [hypothesis H2] WMH relates to the EEG aperiodic exponent and to lower SD-BOLD in older adults (testable in LEMON, exploratory n ≈ 18).
- [assumption] Age (young vs older) is used only as a known-effect check of the pipeline; it is not a model of SVD.
