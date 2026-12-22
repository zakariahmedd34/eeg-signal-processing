# Method comparison table (sprint 2026-12-15)

Status: **tested** = we ran two or more methods on the same data and compared them; **implemented** = run, but not compared;
**reviewed** = read about, not run; **rejected** = not used, with the reason.

| Component | Method | Status | Evidence file | Note |
|---|---|---|---|---|
| EEG cleaning | own raw pipeline (MP2: filter, robust bad channels, Picard ICA) vs LEMON-preprocessed | **tested** (5 people) | `results/eeg_method_own_vs_lemon_cleaning.csv` | spectra agree; connectomes agree less (MP2) |
| EEG cleaning | Kumral: EEGLAB PCA + Infomax ICA, visual rejection | reviewed | — | not reproducible exactly (no code) |
| EEG reference | average reference | implemented | — | needed for source modelling; REST not tested |
| EEG missing channels | spherical-spline interpolation to a common 61-channel set | implemented | `results/eeg_qc_table.csv` | ≤ 4 channels per person |
| EEG inverse | MNE (λ² = 1/9, loose 0.2, depth 0.8) vs eLORETA | **tested** | `results/eeg_reliability_region_features.csv` | region features almost identical (template head) |
| EEG inverse | LCMV beamformer, dSPM, sLORETA | reviewed | — | dSPM cancelled the prior in nb10; LCMV next |
| EEG head model | fsaverage template 3-layer BEM | implemented | — | no individual MRI head models; FEM (Kumral) not available |
| EEG variability | SD of 0.5-s coarse-grained Hilbert envelope (Kumral) | implemented | `results/eeg_age_group_stats_sdEEG.csv` | — |
| EEG variability | MSSD, multiscale entropy | reviewed | — | next step |
| EEG spectral | log band power, relative power, IAF, theta/alpha ratio | implemented | `results/eeg_features_sensor.csv` | — |
| EEG aperiodic | FOOOF 1–40 Hz fixed | implemented | same | R² > 0.93 |
| EEG complexity | permutation entropy (order 4) | implemented | same | sample entropy not run (slow) |
| EEG connectivity | coherence vs PLV vs ciCoh | **tested** | `results/eeg_method_connectivity_comparison.csv` | distance dependence, split-half, identification |
| EEG connectivity | wPLI, orthogonalised AEC | reviewed | — | next (Wirsich suggestion) |
| fMRI preprocessing | own (MP2) motion correction + affine to fsaverage | implemented (validated vs LEMON motion) | `results/fmri_qc_table.csv` | no slice timing, no distortion correction |
| fMRI preprocessing | fMRIPrep | rejected for now | — | needs Docker/Linux, ~1 h/person; **recommended for SVD** |
| fMRI denoising | S1 minimal / S2 24P+WM/CSF / S3 +GSR / S4 +scrubbing | **tested** | `results/fmri_method_denoising_comparison.csv` | QC-FC, distance, reliability |
| fMRI denoising | aCompCor, ICA-AROMA | reviewed | — | need tissue masks in EPI space / FSL |
| fMRI variability | SD-BOLD vs ALFF vs fALFF vs mean frequency | **tested** (reliability, age effect) | `results/fmri_reliability_region_features.csv`, `results/fmri_age_group_stats.csv` | — |
| fMRI connectivity | Pearson vs partial (Ledoit–Wolf) | implemented | `results/fmri_features_region.npz` | partial used only descriptively |
| fMRI task | GLM (nilearn FirstLevelModel) for Walk/Turn/Freeze/Obstacle vs Rest | **not tested** | — | LEMON is rest only → test on LPPHK next |
| WMH | LST-LGA / LPA (SPM12) | rejected here | — | no MATLAB |
| WMH | LST-AI, WMH-SynthSeg, SAMSEG | reviewed, rejected here | — | Docker not running / Linux only; **recommended for SVD** |
| WMH | own FLAIR z-score in white matter, 3 thresholds | **tested** (threshold sensitivity, age validity) | `results/wmh_features.csv` | no ground truth |
| Cross-modal A | Spearman per region + FDR + pairing permutation | implemented | `results/integration_A_subject_level.csv` | Kumral replication |
| Cross-modal A | sparse CCA | reviewed | — | Kumral used it; n too small here |
| Cross-modal C | group connectome correlation, distance removal, matched vs mismatched | implemented | `results/integration_C_connectome.csv` | — |
| Cross-modal D | partial Spearman, interaction model | implemented | `results/integration_D_wmh.csv` | exploratory |
| Fusion E | LOO logistic regression: sex / +EEG / +fMRI / early / late fusion | implemented | `results/integration_E_fusion.csv` | — |
| Fusion | eigenmode fusion (Park 2026), GEMF (Park & Tarpey) | reviewed, rejected for n = 20 | — | many parameters, no code |
| Foundation model | Meta Universal Brain Model | reviewed, rejected for now | — | CC BY-NC, not validated for SVD, high-dimensional |
| Rehab prediction | — | rejected (no intervention data) | — | needs a treatment arm + follow-up |
