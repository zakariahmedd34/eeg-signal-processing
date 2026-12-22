# Literature findings (sprint 2026-12-15)

Labels: **[read-full]** = the Methods/Results full text was read (sometimes by a fetch agent, with quotes checked),
**[abstract]** = only the abstract or a search snippet was read, **[preprint]** = not peer-reviewed.

## 1. Core LEMON EEG–fMRI papers

### Kumral et al. 2020, NeuroImage 207:116373 — doi:10.1016/j.neuroimage.2019.116373 [read-full: bioRxiv v1 10.1101/646273]
- Data: LEMON. Final n = 135 young (25.1 ± 3.7 y) + 54 older (67.2 ± 4.5 y). 13 EEG and 13 fMRI exclusions.
- EEG: **their own** EEGLAB pipeline on raw data (not the LEMON-preprocessed files). **Eyes open only.** 250 Hz, 1–45 Hz,
  visual rejection, PCA + Infomax ICA. Common average reference.
- Source: eLORETA, MNI/ICBM152 template head, 1804 cortical points, **Harvard–Oxford, 96 ROIs**, dominant orientation (SVD).
- EEG variability metric: band-pass → Hilbert amplitude envelope → average in non-overlapping 0.5-s windows →
  **SD of this coarse-grained envelope**. Bands: delta 1–3, theta 4–8, alpha 8–12, beta 15–25 Hz.
  (The "1–12 Hz" in the abstract = delta + theta + alpha together. Our 02 PDF said "1–12 Hz": this is a simplification.)
- fMRI: Nipype (FSL/FreeSurfer/AFNI/ANTs), 24 motion parameters, rapidart, CompCor, 0.01–0.1 Hz, MNI 2 mm,
  6 mm smoothing, no GSR. Metric: **SD of the BOLD time series** (voxel-wise, then in 96 ROIs).
- Stats: log(SD); 2×2 ANOVA age × sex per ROI, FDR (Benjamini–Hochberg) over 96 ROIs. Cross-modal: Spearman per ROI,
  per age group, FDR; sparse CCA (all subjects) with 1000 permutations.
- Results: older = lower SD-BOLD (49 ROIs with age effect); older = lower delta/theta/alpha SD-EEG, **higher beta SD-EEG**
  (63 ROIs). Females higher SD-EEG. **No significant EEG–BOLD association** (per ROI rho −0.20..0.22 in young;
  sparse CCA r = 0.14–0.23, all p > 0.09).
- Limitations stated: not simultaneous; posture differs (EEG seated, fMRI supine); mental state not controlled; large ROIs.
- Code: fMRI pipeline on GitHub (NeuroanatomyAndConnectivity/pipelines v2.0); EEG MATLAB code not released.

### Franco-O'Byrne et al. — "Cardiometabolic state links neurovascular burden with brain structure and function: evidence from EEG and MRI"
- bioRxiv 10.1101/2024.05.31.596817 [read-full, preprint v1]; later **NeuroImage 2025** (ScienceDirect S1053811925003118; page blocked, so the final
  numbers are not verified). Earlier conference abstract: Alzheimer's & Dementia 2024, doi:10.1002/alz.093764 [abstract].
- **Correction to our 02 PDF:** it is not only a conference abstract; a full peer-reviewed paper exists.
- Data: LEMON, n = 196 (20–75 y). **No fMRI.**
- WMH: LST (SPM12), **LGA**, output = **lesion count** (not volume), not normalised by ICV; no QC described; 2D vs 3D FLAIR
  "controlled". FastSurfer ventricles/hippocampus.
- EEG: eyes open, FOOOF 1–40 Hz, aperiodic exponent + total alpha power.
- Results (preprint): WMH vs age rho = 0.50; **aperiodic exponent vs WMH rho = −0.40** (p = 8e-9); alpha vs WMH rho = 0.11 (n.s.).
  Allostatic load mediates. The sign of the exponent effect is inconsistent between the Results and the Discussion (preprint typo?).
- WMH values / code: not shared (none found).

### Zhong & Chen 2022, Hum Brain Mapp — doi:10.1002/hbm.25823, PMC9120570 [abstract only: Wiley page returned 403]
- LEMON. rs-fMRI frequency up to 0.3 Hz: older = **higher** fMRI fluctuation frequency, **lower** amplitude; men higher frequency.
  Not mediated by EEG frequency; a possible link with **EEG entropy**. The fMRI/EEG amplitude ratio is higher in young adults.
- Methods details NOT verified (TODO: read PMC9120570).

### Park & Tarpey 2026, bioRxiv 10.64898/2026.05.25.726064 [preprint, read-full (partly)]
- LEMON n = 188 (sMRI + rs-fMRI + EO/EC EEG). Laplace–Beltrami eigenmodes on fsaverage5 (K = 20–50).
  EEG: sensor log-power projected on the forward-projected eigenmode dictionary (no inverse). fMRI: fMRIPrep, covariance of mode
  time series. Fusion: multimodal PCA / GEMF. 5×5 repeated CV. Age ΔR² ≈ 0.80 (harmonic) vs 0.53 (atlas PCA).
- No matched-vs-mismatched or null test. No code found.

### Park 2026, bioRxiv 10.64898/2026.05.15.725408; Imaging Neuroscience doi:10.1162/imag.a.1503 [preprint read; journal page 403]
- LEMON, fusion n = 189, eyes open. EEG: LEMON-preprocessed, template fsaverage MNE inverse, amplitude-envelope covariance
  in 20 frequency bins. fMRI: fMRIPrep, aCompCor, 0.01–0.10 Hz. Shared low-rank eigenmode factorization. Nested 5-fold CV,
  age prediction R². Fused > single modality (numbers in an image table, not readable). No null tests. No code found.

## 2. Foundation model
### Meta Universal Brain Model — github.com/facebookresearch/universal-brain [repo page via search, not run]
- One transformer encoder with device-specific input layers for EEG, MEG, iEEG, fMRI and fNIRS; >100k h of training data (announced 2026-12-09).
- Base weights on Hugging Face (facebook/universal-brain-base), **CC BY-NC 4.0**; code MIT; Python ≥ 3.12; neuroai packages.
- Not peer-reviewed. A secondary report mentions weak clinical-diagnosis results. **Our decision:** do not use it for n = 20
  (a frozen embedding is high-dimensional; there is no validated SVD or gait task; it is hard to interpret). Possible later use: a frozen
  feature extractor as an exploratory comparison only.

## 3. SVD / WMH and EEG / fMRI
- Schulz et al. 2021 systematic review, rs-fMRI FC in cSVD (PMC8097883) [abstract]: 44 studies; low quality of evidence,
  heterogeneous results; no preregistered multi-centre studies. Excludes EEG/MEG.
- 2023 Front Neurosci systematic review, low-frequency oscillations (ALFF/fALFF) in cSVD (10.3389/fnins.2023.1254209) [abstract]:
  15 studies, 9 on WMH.
- Altered ALFF in cSVD in different frequency bands (PMC10687154) [abstract].
- EEG in cSVD/VCI: increased theta and theta/alpha ratio, decreased alpha; alpha PLI lower with cognitive impairment
  (AJTR 2025; PMC10820721; VCI expert panel recommendations) [abstract]. A source-EEG study (n = 35) found more global theta power with
  WMH load and an alpha-band network disruption [snippet; citation to verify].
- WMH and gait: deep WMH relates to slower dual-task walking (Brain Imaging Behav, 10.1007/s11682-017-9787-7) [abstract];
  WMH changes motor-system fMRI activation (Neurobiol Aging, S0197458010002575) [abstract]; WMH × imagined-gait fMRI (n = 25) [snippet].
- Gait/balance in SVD with cerebellar imaging (PMC10032207) [abstract] — no EEG.
- **No 2020–2025 study combining qEEG with gait outcomes in SVD was found → a literature gap (and a novelty).**

## 4. Gait neuroscience (observation / imagery / walking are different)
- Motor imagery of gait (fMRI): SMA, M1, right PFC and cerebellum in young and older adults; executive function relates to M1 activity [abstract].
- Brain activity during walking after stroke, systematic review (PMC7811232) [abstract].
- Open data: ds006945 (n = 5, fMRI while viewing a self-avatar exoskeleton walking + kinesthetic imagery); ds007788 (EEG walking imagery,
  n = 7); ds004475 (mobile EEG, split-belt treadmill, n = 30); ds003039 (mobile EEG free walking, n = 19); ds005342 (EEG imagery stand/sit).
  None has patients, none has separate-session EEG + fMRI with the same gait videos.

## 5. Rehabilitation-response prediction
- MRI for gait prediction after stroke, systematic review of 19 studies (PMC8275756) [abstract]: useful, but all studies at some risk of bias.
- Resting EEG connectivity predicted motor recovery after exoskeleton gait rehab (PMC12776504; ER n = 9, SOC n = 13) [abstract].
- EEG FC as a biomarker of stroke recovery: inconsistent, reliability concerns (J NeuroEng Rehab 2026, s12984-026-01928-5) [abstract].
- Requirement: baseline brain data + a defined intervention + follow-up outcome (e.g., ΔTUG at 8–12 weeks) + ideally a control arm
  to separate "prognosis" from "response to treatment". **Our protocol (NCT07372937) has no intervention → not possible now.**

## 6. WMH segmentation methods
- MICCAI 2017 WMH challenge (Kuijf et al. 2019, IEEE TMI; arXiv 1904.00682): 170 subjects, 3 sites, 3D FLAIR + T1;
  60 training with manual masks; Dataverse doi:10.34894/AECRSD, CC BY-NC, **access requires a signed agreement** (also on Academic Torrents).
- Heinen et al. 2019 (PMC6856351): five automated methods compared in a multicentre set; LST-LPA/LGA performance depends on the threshold.
- LST-AI (Wiltgen et al. 2024), WMH-SynthSeg: newer deep-learning tools [mentioned, not verified].

## 7. Cross-modal methodology
- EEG–fMRI connectome correlation r ≈ 0.3 across multi-centre data, strongest in beta (Wirsich et al.); our mini-project 1 replicated it
  and showed that distance explains most of it.
- ALFF definitions differ between toolboxes (RESTplus = mean amplitude; CONN = RMS) (PMC12363799) → define ALFF exactly.
- MEG session + simultaneous EEG–fMRI session ALFF vs electrophysiological amplitude (Cereb Cortex 33(4):1119) [snippet].

## 8. Added later in the sprint
- **Zhou et al. 2020, Front Aging Neurosci 12:234 (PMC7487416; local copy `eeg_fmri_review/svd/fnagi-12-00234.pdf`)** [abstract]:
  rs-fMRI, 29 cSVD with gait disorder vs 29 cSVD without: **reduced fALFF** in sensorimotor and frontoparietal regions incl. left SMA.
  → supports fALFF/ALFF as an SVD-gait fMRI feature.
- Mo et al. 2023 (PMC10032207): cerebellar function/structure and cognition underlie gait and balance problems in cSVD [abstract].
- Su et al. 2022 review: cSVD impairs gait through cognitive decline or direct motor-pathway damage [abstract].
- **Neurovascular coupling in cSVD** — systematic review/meta-analysis (PMC10589433 or ora.ox.ac.uk record, to verify): occipital %BOLD change to
  **visual stimuli** is consistently **reduced with more severe WMH** (7 studies) [abstract]. CVR (CO2 / breath-hold BOLD) is inversely related to WMH.
  ASL-fMRI shows early neurovascular coupling changes in CADASIL (10.3389/fnagi.2023.1224525) [abstract].
  → **Critical for our design:** a smaller BOLD response to the gait videos in SVD can be **vascular**, not neural. EEG (not vascular) and a
  CVR/breath-hold or ASL scan would help separate the two.
- **No task fMRI study of gait observation / motor imagery in cSVD was found** → a gap (novelty), and no template.
