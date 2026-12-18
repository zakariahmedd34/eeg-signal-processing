# Band2Net guide: review notes + Section 6 (moving to SVD)

## A. Review of the guide

**Verdict: the guide is good and you can use it.** Its problem statement, method settings, evaluation protocol and the order
"baselines first" are correct and match the paper. Its "How to read this" box is honest: the label-free descriptor
control (0.793) recovers most of the gain. Five points need correcting or adding:

1. **Cleaned EEG is NOT in the OpenNeuro release (correction).** The guide says "cleaned EEG (RELAX, FieldTrip format)" is shared, but
   `derivatives/` on OpenNeuro holds only `fmriprep-22.0.2` (429 GB), `freesurfer-7.2` (28 GB), `mriqc-22.0.6` (11 GB),
   `phenotype` and `tedana-0.0.12-GLM`, and that last one is **one single file** (sub-PC218, one run). So:
   - EEG must be cleaned **from raw** (BrainVision, about 90 MB per session, 11 GB in total). That is what we want for SVD anyway.
   - RELAX is a MATLAB/EEGLAB tool. If we cannot run MATLAB, we must rebuild its steps in Python (MNE: bad channels,
     ICA + ICLabel, and its MWF step has no direct Python version), and **log this as a deviation**.
   - Before building that, check whether the PsiConnect team shares the cleaned EEG somewhere else (razilab/psiconnect, the data descriptor).
2. **fMRI input (clarification).** Use fMRIPrep `space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz` (fMRIPrep's
   multi-echo optimal combination) + `desc-confounds_timeseries.tsv`. tedana-GLM data is not available. The paper does not say
   which confounds it regressed, so this is a choice we must write down.
3. **EEG contexts come from one continuous recording.** `task-series` is a single file per session. The four contexts are cut out
   using markers (`Resting_state/R 1`, `Guided_meditation/G 1`, `First_music/F 1`, `Video/V 1`), mostly in start/stop pairs.
   Checked in all 124 EEG recordings: 109 have exactly 2 markers per context, 12 more have all 4 contexts but extra markers
   (probably restarts), and **3 have no context markers at all**. The order of the contexts also differs between recordings.
   So notebook 01 must decode the markers for every recording and decide what to do with the unclear ones.
   "First 120 clean 2-s epochs" means the first 4 clean minutes of each context.
4. **Details the paper does not give → our choices, logged as deviations:** the teacher GNN architecture and training,
   optimizer / learning rate / epochs / batch size, the classifier head, the features and settings of the classical baselines
   (band power + LR, SVM kernel, Riemannian estimator), and the exact definition of the "descriptor targets".
   If we land near the reported numbers despite these, that is a strong reproduction; if not, these are the first suspects.
   Email the authors for code; this costs nothing.
5. **Counts and size.** OpenNeuro has 65 people. Session 1 fMRI is complete for all 65; session 2 has 61–62 runs per task. EEG: 124 recordings, and **59 people have EEG in both sessions**
   (missing one session: PC016, PC024, PC212, PC215, PC231, PC232). Together with the marker problems, this explains part of the drop to 56.
   The files we need come to **about 92 GB** (EEG 11 GB, MNI BOLD 80 GB, confounds 1.2 GB), out of 719 GB in total.
   Download in stages with `notebooks/00_download_ds006110.ipynb`. The EEG baselines (steps 02–05) need only the 11 GB of EEG.

Small layout note: page 3 of the PDF is almost empty.

## B. Section 6: moving to SVD (only if the reproduction succeeds)

### 6.1 Gate: when are we allowed to move on?
Move to SVD only if **both** hold on PsiConnect:
- **G1:** our EEG baselines land inside the paper's 95% CIs (band power + LR ≈ 0.69, wPLI + SVM ≈ 0.73, EEG-only GNN ≈ 0.75).
  This proves our **raw EEG pipeline** works.
- **G2:** fMRI teaching gives a gain over the same EEG-only model, with a CI above 0, **and** this gain disappears with the shuffled /
  random teacher controls. This proves that fMRI teaching itself helps when the sessions are separate.

If G1 fails: fix the EEG pipeline (it is needed for SVD anyway). If G1 passes but G2 fails: Option 2 is rejected **based on facts**.
Go back to Option 1 or to simple fMRI-guided features.

### 6.2 What carries over to SVD, and what does not
| Item | PsiConnect | SVD (Ain Shams) | Consequence |
|---|---|---|---|
| Sessions | separate, matched contexts | separate, same gait videos | ✔ same logic |
| Contexts | rest, meditation, music, video | rest, walk, turn, freeze, obstacle videos (+ motor imagery?) | map each video type to a "context" |
| Label | pre vs post dose | SVD vs control, or a clinical score (waiting for the doctor) | classification or regression head |
| People | 56, 448 observations | **10 + 10** with fMRI | **biggest risk**: wide CIs |
| EEG system | 64 ch BrainAmp, 500 Hz | unknown (pilot files) | common channel set, same bands |
| fMRI | multi-echo, fMRIPrep | raw DICOM | fMRIPrep on our data (needs Linux / Docker / server) |

**Transfer the recipe, not the weights.** A teacher trained on psilocybin pre/post in healthy adults encodes psilocybin,
not SVD. The main plan is therefore to retrain within SVD. Pretraining on PsiConnect is a secondary test only.

### 6.3 SVD plan (in order)
1. **Pilot files (2 people):** run the *same* raw EEG pipeline and fMRIPrep. Check channels, markers for each video, noise level,
   and how many clean 2-s epochs survive per context. If fewer than about 60 clean epochs per context survive, the design must change
   (fewer contexts, longer windows).
2. **Features:** the same as the reproduction: 5-band wPLI graphs (EEG); Schaefer-200 → Yeo-7 network tokens (fMRI).
3. **Teacher without labels:** use the **label-free descriptor targets** (0.793 in Table 1 of the paper). With 20 people, a teacher
   trained on the label is not reliable, and descriptors need no training.
4. **Small student:** no deep GNN at n = 20. Use a regularised linear or very small model on the band graphs, plus the distillation term
   (frequency-to-network transport, or a simple per-band feature-matching loss).
5. **Primary comparison (fix it before looking at results):** the same student **with vs without** fMRI targets.
   Leave-one-person-out, permutation test (labels shuffled), bootstrap CI.
6. **Secondary test:** pretrain the EEG encoder on PsiConnect → fine-tune on SVD; compare with step 5.
7. **People with EEG but no fMRI (if there are any):** they still train the classifier term; only the distillation term is skipped for them.

### 6.4 Honest expectations
- With 20 people, a gain like the paper's (+5 AUC points) **cannot be proven statistically**. The SVD result is a **pilot / feasibility**
  result. It is worth reporting if the direction matches PsiConnect and the controls behave as expected.
- The real value of the PsiConnect step is that it gives us a **validated raw-EEG pipeline** and a fact-based yes or no on Option 2,
  before any SVD data is used.

### 6.5 Still open (questions to the doctor)
Target label (group or clinical score); EEG–fMRI session gap; whether participants imagined walking or only watched; video marker files.
