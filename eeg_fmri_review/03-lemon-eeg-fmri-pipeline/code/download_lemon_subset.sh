#!/usr/bin/env bash
# Download a SMALL, documented subset of MPI-LEMON (Babayan et al. 2019, Sci Data 6:180308,
# doi:10.1038/sdata.2018.308). Public data, no login, CC BY 4.0 (see LEMON README).
#
# Per subject we download only what the 03-pipeline needs:
#   EEG  : the LEMON team's preprocessed resting EEG, eyes open (EO) + eyes closed (EC), EEGLAB .set/.fdt (~58 MB)
#   fMRI : raw resting-state BOLD + json sidecar (~360 MB)      -> skipped with --no-fmri
#          LEMON confounds file (their motion estimates, 0.2 MB) -> used only as a QC reference
#   anat : FLAIR (low-res 2D or high-res 3D, whichever exists, 4-30 MB) + json
#          LEMON skull-stripped MP2RAGE brain (1.2 MB)
#
# Usage:  bash download_lemon_subset.sh <out_dir> [--no-fmri] sub-010002 sub-010004 ...
# Resumable: curl -C - continues partial files; finished files are skipped.
# Every finished file is written to <out_dir>/download_manifest.tsv (name, bytes, status).
set -uo pipefail
OUT="$1"; shift
FMRI=1
if [ "${1:-}" = "--no-fmri" ]; then FMRI=0; shift; fi
B=https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON
FTP=ftp://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON
MAN="$OUT/download_manifest.tsv"
mkdir -p "$OUT"
[ -f "$MAN" ] || printf "subject\tfile\tbytes\tstatus\ttime\n" > "$MAN"

get() {   # get <url> <local path> <subject>
  local url="$1" dst="$2" sub="$3"
  mkdir -p "$(dirname "$dst")"
  if [ -f "$dst" ] && grep -q "$(basename "$dst")	[0-9]*	ok" "$MAN"; then return 0; fi
  if curl -sS --fail -L -C - --retry 5 --retry-delay 5 -o "$dst" "$url"; then
    printf "%s\t%s\t%s\tok\t%s\n" "$sub" "$(basename "$dst")" "$(stat -c %s "$dst")" "$(date +%FT%T)" >> "$MAN"
  else
    printf "%s\t%s\t0\tFAILED\t%s\n" "$sub" "$(basename "$dst")" "$(date +%FT%T)" >> "$MAN"
  fi
}

for S in "$@"; do
  echo "[$(date +%T)] $S"
  D="$OUT/$S"
  for c in EO EC; do for ext in set fdt; do
    get "$B/EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/${S}_${c}.${ext}" "$D/eeg_preprocessed/${S}_${c}.${ext}" "$S"
  done; done
  # FLAIR: the name differs between subjects (acq-lowres or acq-highres), so list the folder first
  for f in $(curl -s --list-only "$FTP/MRI_MPILMBB_LEMON/MRI_Raw/$S/ses-01/anat/" | grep FLAIR); do
    get "$B/MRI_MPILMBB_LEMON/MRI_Raw/$S/ses-01/anat/$f" "$D/anat/$f" "$S"
  done
  get "$B/MRI_MPILMBB_LEMON/MRI_Preprocessed_Derivetives/$S/anat/${S}_ses-01_acq-mp2rage_brain.nii.gz" \
      "$D/anat/${S}_ses-01_acq-mp2rage_brain.nii.gz" "$S"
  get "$B/MRI_MPILMBB_LEMON/MRI_Preprocessed_Derivetives/$S/func/${S}_ses-01_task-rest_acq-AP_run-01_confounds.txt" \
      "$D/func/${S}_lemon_confounds.txt" "$S"
  if [ "$FMRI" = 1 ]; then
    get "$B/MRI_MPILMBB_LEMON/MRI_Raw/$S/ses-01/func/${S}_ses-01_task-rest_acq-AP_run-01_bold.json" "$D/func/${S}_task-rest_bold.json" "$S"
    get "$B/MRI_MPILMBB_LEMON/MRI_Raw/$S/ses-01/func/${S}_ses-01_task-rest_acq-AP_run-01_bold.nii.gz" "$D/func/${S}_task-rest_bold.nii.gz" "$S"
  fi
done
echo "[$(date +%T)] done"
