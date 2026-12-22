"""Download sub-15 of ds000117 (OpenNeuro) and keep only the EEG.

Each raw run is ~870 MB (MEG + EEG). We download one run, keep EEG/EOG/ECG/trigger
channels, save a small file, and delete the big file. Run from eeg_analysis_with_mne/.
"""
import pathlib
import urllib.request

import mne

URL = 'https://s3.amazonaws.com/openneuro.org/ds000117/'
out_dir = pathlib.Path('out_data') / 'ds000117_sub-15'
out_dir.mkdir(parents=True, exist_ok=True)

for run in range(1, 7):
    eeg_fname = out_dir / f'sub-15_run-{run:02d}_eeg-raw.fif'
    if eeg_fname.exists():
        print('already done:', eeg_fname)
        continue

    big_fname = out_dir / 'tmp_meg.fif'
    key = f'sub-15/ses-meg/meg/sub-15_ses-meg_task-facerecognition_run-{run:02d}_meg.fif'
    size = int(urllib.request.urlopen(urllib.request.Request(URL + key, method='HEAD')).headers['Content-Length'])
    if not (big_fname.exists() and big_fname.stat().st_size == size):
        print('downloading', key, flush=True)
        urllib.request.urlretrieve(URL + key, big_fname)

    raw = mne.io.read_raw_fif(big_fname, preload=False, verbose='warning')
    raw.pick(['eeg', 'stim'])  # EEG001-EEG074 + trigger channels (pick first: less memory)
    raw.load_data()
    raw.save(eeg_fname, overwrite=True, verbose='warning')
    del raw
    big_fname.unlink()
    print('saved', eeg_fname, flush=True)
print('done')
