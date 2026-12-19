# Plan: Band2Net reproduction on PsiConnect, step by step

Rule for every phase: one notebook (small cells, print + plot) + one short note in `band2net/doc/` saying what we did, what we found, what differs from the paper.

## Phase 1: Reading (no code)
- Band2Net paper: fill a one-page sheet: data, labels, QC, features, models, validation, numbers to hit (Table 1)
- PsiConnect data paper (Sci Data 2026) + README: sessions, conditions, EEG setup, RELAX settings, which recordings are excluded and why
- RELAX paper (Bailey 2023), short: what each cleaning step does, so we can rebuild it
- Output: `doc/01_reading_notes.md` + a list of open questions


*links:*
1. Band2Net paper (for the one-page sheet)
- PDF: https://arxiv.org/pdf/2611.01548

2. PsiConnect documentation
- Data paper (Scientific Data 2026), the main source: https://doi.org/10.1038/s41597-026-07312-1
  - Read: Methods → EEG acquisition, EEG data preprocessing and cleaning (RELAX settings), Data Records (folder layout), and the quality-control and exclusion parts.
- README and dataset page: https://openneuro.org/datasets/ds006110
  - The README is also on your Drive, at Band2Net/data/raw/ds006110/README.
- Main study paper (Nature 2026, background only): https://doi.org/10.1038/s41586-026-10910-z (free preprint: https://doi.org/10.1101/2025.03.09.642197)

3. RELAX (Bailey et al. 2023)
- Part 1, the one PsiConnect used. It explains the cleaning steps: Wiener filter, wavelet ICA (wICA) with ICLabel, bad channels.
  - Journal: Clinical Neurophysiology 149:178–201, https://doi.org/10.1016/j.clinph.2023.01.017
  - Free preprint: https://www.biorxiv.org/content/10.1101/2022.03.08.483548.full.pdf
- Part 2 (for event-related potentials, optional): https://research.monash.edu/en/publications/relax-part-2-a-fully-automated-eeg-data-cleaning-algorithm-that-i/
- Code and manual (MATLAB/EEGLAB): https://github.com/NeilwBailey/RELAX. The releases page has a short instruction manual, which is the quickest way to see the default settings.

Reading order:
1. Band2Net, with Table 1 open.
2. The PsiConnect EEG sections.
3. RELAX Part 1, section by section. Focus on what each step does, not the comparison results.

The PsiConnect paper says RELAX used its "default parameters", so the RELAX manual on GitHub is where those defaults are written down.


## Phase 2: Get the RELAX-cleaned EEG
- Add stage `eeg_relax` to notebook 00 (21 GB, via OpenNeuro API links)
- Small notebook: open the files, compare with notebook 01 (which recordings/conditions exist, lengths, the 56 people)

## Phase 3: EEG-only baselines on RELAX data (exact reproduction target)
- Same split as the paper: subject-grouped 5-fold x 5 seeds
- Band power + logistic regression, SVM, Riemannian, then the EEG-only GNN
- Gate G1: our AUCs fall inside the paper's confidence intervals
- Suggestion: do this BEFORE Phase 4, so Phase 4 can be judged by AUC and not only by eye

## Phase 4: Our own cleaning from raw, compared with RELAX
- Python pipeline (MNE): filter, bad channels, ICA + ICLabel, interpolation, average reference
- Compare with RELAX: spectra, kept epochs, channel correlation, and the Phase 3 baseline AUC on our data vs RELAX
- This is the part that transfers to the noisy Ain Shams EEG

## Phase 5: fMRI data
- Download fMRI only for the people kept after QC (keeps us under 100 GB)
- Notebook: fMRIPrep outputs, confounds, Schaefer-200, 7 Yeo network signals

## Phase 6: Band2Net reproduction
- fMRI teacher, then OT distillation, then controls (shuffled teacher, descriptor targets)
- Gate G2: the gain over EEG-only is real and disappears with a shuffled teacher

## Phase 7: Final notes
- `doc/reproduction_report.md`: exact vs simplified, every deviation, our numbers vs the paper's, go / no-go for SVD
