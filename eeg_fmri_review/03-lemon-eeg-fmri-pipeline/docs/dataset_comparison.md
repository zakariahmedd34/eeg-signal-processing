# Dataset search and comparison (sprint 2026-12-15)

Status column: **checked** = we listed or downloaded the files ourselves; **paper/page** = from the dataset paper or official page
(found by search); **memory** = from our earlier notes (2026-11-27), not re-checked today.

| # | Dataset (link) | Paper / DOI | People (age) | Modalities | Same people in EEG and MRI? | Sessions | Conditions | Gait | FLAIR / WMH | Clinical / cognitive | Access, licence | Size | Status | Use for us |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **MPI-LEMON** (fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html; FTP gwdg; OpenNeuro ds000221) | Babayan 2019 Sci Data, 10.1038/sdata.2018.308 | 227 healthy: 153 young 20–35, 74 older 59–77 (age in 5-y bins only) | rs-EEG 62 ch 2500 Hz (+ LEMON-preprocessed 250 Hz); rs-fMRI 3T TR 1.4 s 657 vol; MP2RAGE; 2D FLAIR (0.43×0.43×5 mm) or 3D FLAIR; DWI; T2 | **yes**: older 64 with EEG-pre + fMRI + T1 + FLAIR (our count from the availability tables) | separate days | rest EO / EC | no | **yes** (FLAIR 2D: 44 older, 3D: 29 older) | cognitive battery (CVLT, TMT, LPS, RWT, TAP), blood pressure, blood tests, anthropometry | open, no login, CC BY 4.0 | EEG raw ~0.3 GB, EEG-pre 58 MB, fMRI raw 0.36 GB, fMRI-pre MNI 2.3 GB per person | **checked** (downloaded 30 people) | **primary** dataset: all three branches + integration |
| 2 | **LPPHK** (OpenNeuro ds004718 v1.1.1) | Momenian 2024 Sci Data | 52 older Cantonese speakers (>65, mean 69, 40 F) | EEG + task fMRI (same story) + rs-fMRI + sMRI | yes | **separate**, counterbalanced, ≥ 2 weeks apart | naturalistic story listening + rest | no | not reported (to check) | cognitive + language history | open (OpenNeuro) | not checked | paper/page | **second** testbed: separate-session *task* EEG–fMRI in older adults (closest to our video design) |
| 3 | **NATVIEW** (NITRC nat_view; s3 fcp-indi/data/Projects/NATVIEW_EEGFMRI) | Telesford 2023 Sci Data 10:554 | 22 healthy 23–51 | **simultaneous** EEG–fMRI 61 ch; T1; eye-tracking | yes | simultaneous, 2 scan sessions | movies, rest, checkerboard | no | no | no | open | large (not checked) | paper/page | **ground-truth test**: split simultaneous data into "session 1 EEG vs session 2 fMRI" to see how much a separate-session design loses |
| 4 | **ds003592** (OpenNeuro) | Spreng 2022 Sci Data 10.1038/s41597-022-01231-7 | 301 incl. 105 older 60–83 | multi-echo rs-fMRI, T1, **T2-FLAIR** | no EEG | — | rest | no | **yes** (FLAIR) | behaviour on OSF | open | not checked | paper/page | fMRI–WMH branch in older adults (larger n than LEMON older) |
| 5 | **ds005385** (OpenNeuro) | Sci Data 2024, s41597-024-03797-w | 608 adults 20–70; 208 with 5-y follow-up | 64-ch rs-EEG EO/EC, before/after cognitive activity | no MRI | — | rest | no | no | some | open | not checked | paper/page | EEG feature reliability over years (test–retest) |
| 6 | **MICCAI 2017 WMH challenge** (wmh.isi.uu.nl; Dataverse 10.34894/AECRSD) | Kuijf 2019 IEEE TMI | 170 (3 sites), older people with WMH | 3D FLAIR + T1, **manual WMH masks** (60 training) | — | — | — | no | **manual ground truth** | no | **signed agreement**, CC BY-NC | ~ few GB | paper/page | validation of our WMH tool (Dice, volume agreement) — needs the agreement |
| 7 | **ds006945** (+ EEG ds007788) | Sci Data 2026, s41597-026-07476-w | 5 (fMRI), 7 (EEG) healthy | fMRI while **viewing a self-avatar exoskeleton walking** + kinesthetic imagery; EEG imagery of walking | partly | separate | walking imagery / observation | **yes (imagery/observation)** | no | no | CC0 | small | paper/page | pilot for the gait-video fMRI contrast (very small n) |
| 8 | ds004475 (OpenNeuro), ds003039 (NEMAR) | — | 30; 19 healthy | **mobile EEG during real walking** (split-belt; outdoor) | — | — | walking | **real walking** | no | no | open | not checked | paper/page | NOT our paradigm (real walking ≠ video observation); only for gait-artefact knowledge |
| 9 | Wirsich et al. 7T rest (zenodo 15781280); Wirsich 2021/2024 connectomes (zenodo 10470710) | Wirsich 2021 NeuroImage; 2024 | 8 (7T); 3 cohorts | simultaneous EEG–fMRI, **preprocessed** | yes | simultaneous | rest | no | no | no | open, CC BY-NC-SA; 77.7 GB (7T) | memory | connectome benchmark only (we already reproduced it in mini-project 1) |
| 10 | Cam-CAN | Shafto 2014; Taylor 2017 | ~650, 18–88 | **MEG** (not EEG), fMRI, sMRI, FLAIR | yes | separate | rest, movie, tasks | no | yes | yes | **application** required | large | memory | vascular vs neural ageing (Tsvetanov 2015); MEG not EEG → not our first choice |
| 11 | UK Biobank imaging | Miller 2016 | ~50 000, 45–82 | rs-fMRI, task fMRI, T1, FLAIR, **WMH volume IDPs**; no EEG | — | — | rest, faces task | gait speed (self-report), some | **yes** (ready WMH volumes) | yes | **paid application** | very large | page | fMRI–WMH effect sizes in a huge sample (not accessible now) |
| 12 | ADNI / OASIS-3 | — | older, MCI, AD | rs-fMRI, FLAIR (no EEG) | — | — | rest | no | yes | yes | application (ADNI), OASIS open after DUA | large | memory | alternative fMRI–WMH set |
| 13 | open **SVD patient** dataset with EEG + fMRI | — | — | — | — | — | — | — | — | — | — | — | search | **none found**: SVD rs-fMRI studies keep data private (e.g. 2026 BMC study, 39 SVD + 115 controls, "available on request") |
| 14 | open **gait-video observation + patients** dataset | — | — | — | — | — | — | — | — | — | — | — | search | **none found** |

## Decision

* **Primary (method development, all branches, integration): LEMON.** It is the only open dataset found that has, for the **same older people**,
  separate-session rest EEG **and** rs-fMRI **and** FLAIR **and** cognitive scores, with published reference results
  (Kumral 2020 for variability, Franco-O'Byrne 2025 for WMH–EEG, Park 2026 for connectivity fusion), and it can be downloaded
  per file without login. This is why it is better than the alternatives: LPPHK has no FLAIR (to check) and no reference EEG–fMRI result;
  NATVIEW is simultaneous and young; Cam-CAN is MEG and needs an application; UK Biobank has no EEG.
* **Second (next sprint): LPPHK ds004718** — the closest open analogue of our design (older adults, separate sessions, the *same stimulus*
  in EEG and fMRI). It is needed to develop the **task / stimulus-locked** part (video conditions), which LEMON cannot test.
* **Third (next sprint): NATVIEW** — to measure what we lose because our EEG and fMRI are not simultaneous (ground truth).
* **WMH validation: MICCAI WMH challenge** (after signing the agreement) and/or ds003592 (FLAIR in 105 older adults).
* Gait datasets (ds006945, ds004475, ds003039) are **not** used for the analysis: real walking, imagery and video observation are different
  brain states, and n is tiny.
* **No pooling:** people from different datasets are never paired; each dataset is analysed on its own.
