"""fMRI preprocessing for the 30 LEMON people of 03-lemon-eeg-fmri-pipeline. ONE self-contained file.

The code is the mini-project-2 fMRI pipeline (validated: our motion estimates agree with the LEMON
motion estimates, r = 0.96-0.97), copied here unchanged so this file needs no other project file.

Steps per person:
  1. open the raw 4D BOLD file (decompressed to a temporary file, read one volume at a time)
  2. remove the first 5 (dummy) volumes
  3. motion correction: rigid (6 parameters), Gauss-Newton least squares, two passes (to vol 0, then to the mean)
  4. framewise displacement (FD), unfiltered and low-pass filtered
  5. register the mean EPI to the fsaverage template (dipy, affine, mutual information)
  6. bring the Desikan atlas (aparc+aseg) into EPI space (nearest neighbour)
  7. mean time series for 68 cortical regions + white matter (WM) + CSF
NO denoising here: notebook 02 compares denoising strategies itself.

Simplifications: no slice-timing correction, no field-map distortion correction, no subject T1
(EPI is registered directly to the template, affine only), no spatial smoothing.

Input : data_raw/lemon/<sub>/func/<sub>_task-rest_bold.nii.gz + .json   (from code/download_lemon_subset.sh)
Output: results/derivatives/<sub>/fmri.npz and fmri_qc.npz
        logs/fmri_log.txt
A person whose fmri.npz already exists is skipped; a person without a BOLD file is skipped and logged.
Note: the first 5 people (sub-010002/04/06/07/12) were processed in mini-project-2 with this same code;
their BOLD files are not in data_raw any more. To recompute them, download them again first.

Usage: python code/run_fmri_subjects.py
"""
import gzip, json, os, shutil, tempfile, time, pathlib
import numpy as np
import nibabel as nib
import mne
from scipy import ndimage, signal

# ---------------------------------------------------------------- settings
ROOT = pathlib.Path(__file__).resolve().parents[1]                  # 03-lemon-eeg-fmri-pipeline
RAW = ROOT / "data_raw" / "lemon"
DERIV = ROOT / "results" / "derivatives"
LOG = ROOT / "logs" / "fmri_log.txt"

N_DUMMY = 5             # first volumes removed (LEMON's own pipeline also keeps 652 of 657)
FD_LOWPASS = 0.1        # Hz. LEMON uses multiband EPI (TR 1.4 s): breathing (~0.3 Hz) appears as fake head motion.
                        # Fair et al. 2020 (NeuroImage 204:116234) recommend filtering motion traces before FD.
HEAD_RADIUS = 50.0      # mm, converts rotations to mm for FD (Power et al. 2012)

SUBJECTS = [            # 20 older + 10 young, same as results/selected_subjects.csv
    "sub-010002", "sub-010003", "sub-010004", "sub-010005", "sub-010006", "sub-010007", "sub-010010",
    "sub-010012", "sub-010016", "sub-010017", "sub-010019", "sub-010021", "sub-010022", "sub-010023",
    "sub-010024", "sub-010026", "sub-010037", "sub-010039", "sub-010041", "sub-010044", "sub-010045",
    "sub-010046", "sub-010047", "sub-010048", "sub-010049", "sub-010050", "sub-010051", "sub-010059",
    "sub-010081", "sub-010085"]

# Desikan-Killiany atlas: 68 cortical regions, in the SAME ORDER as the Wirsich et al. data
# (alphabetical, left hemisphere first; frontalpole/temporalpole/transversetemporal/insula last).
DESIKAN = ["bankssts", "caudalanteriorcingulate", "caudalmiddlefrontal", "cuneus", "entorhinal",
           "fusiform", "inferiorparietal", "inferiortemporal", "isthmuscingulate", "lateraloccipital",
           "lateralorbitofrontal", "lingual", "medialorbitofrontal", "middletemporal", "parahippocampal",
           "paracentral", "parsopercularis", "parsorbitalis", "parstriangularis", "pericalcarine",
           "postcentral", "posteriorcingulate", "precentral", "precuneus", "rostralanteriorcingulate",
           "rostralmiddlefrontal", "superiorfrontal", "superiorparietal", "superiortemporal",
           "supramarginal", "frontalpole", "temporalpole", "transversetemporal", "insula"]
REGIONS = [f"{n}-lh" for n in DESIKAN] + [f"{n}-rh" for n in DESIKAN]


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ---------------------------------------------------------------- atlas helpers
def fsaverage_dir():
    """Path to MNE's fsaverage (downloads ~200 MB once)."""
    return mne.datasets.fetch_fsaverage(verbose=False)


def volume_label_ids():
    """FreeSurfer aparc+aseg integer codes for the 68 regions (volume atlas for fMRI), in REGIONS order."""
    lut, _ = mne.read_freesurfer_lut()
    return np.array([lut[f"ctx-{n[-2:]}-{n[:-3]}"] for n in REGIONS])


# ---------------------------------------------------------------- 1. open
def open_bold(path):
    """Decompress .nii.gz to a temporary .nii so that single volumes can be read via memory-mapping
    (keeps RAM use low: one volume is ~2 MB instead of ~1.3 GB for the whole run)."""
    tmp = pathlib.Path(tempfile.gettempdir()) / (pathlib.Path(path).name.replace(".gz", ""))
    if not tmp.exists():
        with gzip.open(path) as src, open(tmp, "wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 24)
    img = nib.load(str(tmp), mmap=True)
    return img, tmp


def get_vol(img, k):
    return np.asarray(img.dataobj[..., k], np.float32)


# ---------------------------------------------------------------- 3. motion correction
def rigid_matrix(p, centre):
    """p = [tx, ty, tz (mm), rx, ry, rz (rad)]. Rotation about the volume centre (world coords)."""
    cx, cy, cz = np.cos(p[3:]); sx, sy, sz = np.sin(p[3:])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    R = Rz @ Ry @ Rx
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = centre - R @ centre + p[:3]
    return M


class Realigner:
    """Gauss-Newton rigid registration of every volume to one reference volume.
    We minimise sum over brain voxels of (moving(T(p) x) - reference(x))^2.
    The Jacobian uses the reference image gradient, so it is computed only once (fast)."""

    def __init__(self, ref, affine, step=2, sigma=1.0):
        self.A = affine; self.Ainv = np.linalg.inv(affine); self.sigma = sigma
        refs = ndimage.gaussian_filter(ref, sigma)
        mask = refs > np.percentile(refs, 50)
        sub = np.zeros_like(mask); sub[::step, ::step, ::step] = True     # use every 2nd voxel
        self.idx = np.where(mask & sub)
        vox = np.vstack([*self.idx, np.ones(len(self.idx[0]))])
        self.xw = (affine @ vox)[:3]                                          # world coords (mm)
        self.centre = (affine @ np.r_[(np.array(ref.shape) - 1) / 2, 1])[:3]
        g_vox = np.array(np.gradient(refs))[:, self.idx[0], self.idx[1], self.idx[2]]
        g = np.linalg.inv(affine[:3, :3]).T @ g_vox                           # gradient in world units
        x, y, z = self.xw - self.centre[:, None]
        gx, gy, gz = g
        self.J = np.column_stack([gx, gy, gz, -gy * z + gz * y, gx * z - gz * x, -gx * y + gy * x])
        self.JtJ_inv_Jt = np.linalg.solve(self.J.T @ self.J, self.J.T)
        self.target = refs[self.idx]

    def sample(self, vol_s, p):
        """Values of the (smoothed) moving volume at T(p) x for all selected voxels."""
        xt = rigid_matrix(p, self.centre) @ np.vstack([self.xw, np.ones(self.xw.shape[1])])
        v = (self.Ainv @ xt)[:3]
        return ndimage.map_coordinates(vol_s, v, order=1, mode="nearest")

    def fit(self, vol, p0=None, n_iter=12, tol=1e-4):
        vol_s = ndimage.gaussian_filter(vol, self.sigma)
        p = np.zeros(6) if p0 is None else p0.copy()
        for _ in range(n_iter):
            res = self.sample(vol_s, p) - self.target
            dp = -self.JtJ_inv_Jt @ res
            p += dp
            if np.max(np.abs(dp[:3])) < tol and np.max(np.abs(dp[3:])) < tol / 50:
                break
        return p


def resample_to_ref(vol, p, affine, centre):
    """Apply the estimated motion: output voxel x (reference grid) takes the value at T(p) x."""
    vox2vox = np.linalg.inv(affine) @ rigid_matrix(p, centre) @ affine
    return ndimage.affine_transform(vol, vox2vox[:3, :3], vox2vox[:3, 3], order=1, mode="nearest")


def motion_correct(img, first, log=print):
    n = img.shape[-1]
    # pass 1: register to the first kept volume
    ref = get_vol(img, first)
    rg = Realigner(ref, img.affine)
    P = np.zeros((n - first, 6)); p = np.zeros(6)
    for k in range(first, n):
        p = rg.fit(get_vol(img, k), p0=p); P[k - first] = p
    mean = np.zeros_like(ref)
    for k in range(first, n):
        mean += resample_to_ref(get_vol(img, k), P[k - first], img.affine, rg.centre)
    mean /= (n - first)
    log(f"  motion pass 1 done; max |translation| {np.abs(P[:, :3]).max():.2f} mm")
    # pass 2: register to the mean image (less biased than one single volume)
    rg = Realigner(mean, img.affine)
    P2 = np.zeros_like(P); p = np.zeros(6)
    for k in range(first, n):
        p = rg.fit(get_vol(img, k), p0=p); P2[k - first] = p
    mean2 = np.zeros_like(ref)
    for k in range(first, n):
        mean2 += resample_to_ref(get_vol(img, k), P2[k - first], img.affine, rg.centre)
    mean2 /= (n - first)
    log(f"  motion pass 2 done; max |translation| {np.abs(P2[:, :3]).max():.2f} mm, "
        f"max |rotation| {np.rad2deg(np.abs(P2[:, 3:]).max()):.2f} deg")
    return P2, mean2, rg.centre


# ---------------------------------------------------------------- 4. FD
def framewise_displacement(P, radius=HEAD_RADIUS, tr=None, lowpass=None):
    """Power et al. (2012): sum of absolute frame-to-frame changes; rotations (rad) x 50 mm.
    If lowpass (Hz) is given, the motion traces are low-pass filtered first (Fair et al. 2020),
    which removes breathing-related fake motion in fast (multiband) scans."""
    if lowpass is not None:
        b, a = signal.butter(2, lowpass * 2 * tr, btype="low")
        P = signal.filtfilt(b, a, P, axis=0)
    d = np.abs(np.diff(P, axis=0))
    fd = d[:, :3].sum(1) + radius * d[:, 3:].sum(1)
    return np.r_[0.0, fd]


# ---------------------------------------------------------------- 5-6. template registration and atlas
def register_to_template(mean_epi, epi_affine, log=print):
    """Affine registration (12 parameters) of the mean EPI to the fsaverage brain (MNI305 space),
    using dipy: centre of mass -> translation -> rigid -> affine, mutual information.
    Returns the AffineMap and the atlas (aparc+aseg codes) resampled into EPI space."""
    from dipy.align.imaffine import AffineRegistration, MutualInformationMetric, transform_centers_of_mass, AffineMap
    from dipy.align.transforms import TranslationTransform3D, RigidTransform3D, AffineTransform3D
    from dipy.segment.mask import median_otsu

    fs = fsaverage_dir()
    t1 = nib.load(str(fs / "mri.2mm" / "brain.mgz"))          # 2 mm template: fast enough on a laptop
    aseg = nib.load(str(fs / "mri" / "aparc+aseg.mgz"))       # 1 mm atlas (finer labels)
    # skull-strip the mean EPI roughly (Otsu threshold) so the template (already skull-stripped) matches
    epi_brain, epi_mask = median_otsu(mean_epi, median_radius=2, numpass=2)
    static, static_aff = np.asarray(t1.dataobj, np.float32), t1.affine
    moving, moving_aff = epi_brain.astype(np.float32), epi_affine
    reg = AffineRegistration(metric=MutualInformationMetric(nbins=32, sampling_proportion=None),
                             level_iters=[1000, 200, 50], sigmas=[3.0, 1.0, 0.0], factors=[4, 2, 1], verbosity=0)
    m = transform_centers_of_mass(static, static_aff, moving, moving_aff)
    m = reg.optimize(static, moving, TranslationTransform3D(), None, static_aff, moving_aff, starting_affine=m.affine)
    m = reg.optimize(static, moving, RigidTransform3D(), None, static_aff, moving_aff, starting_affine=m.affine)
    m = reg.optimize(static, moving, AffineTransform3D(), None, static_aff, moving_aff, starting_affine=m.affine)
    log("  template registration done")
    # same transform, but sample the 1 mm atlas: domain = atlas grid, codomain = EPI grid
    m_atlas = AffineMap(m.affine, aseg.shape, aseg.affine, moving.shape, moving_aff)
    atlas_epi = m_atlas.transform_inverse(np.asarray(aseg.dataobj).astype(np.float32), interpolation="nearest").astype(int)
    epi_in_template = m.transform(moving)
    return m, atlas_epi, epi_mask, epi_in_template, static


# ---------------------------------------------------------------- 7. regional time series
def extract_timeseries(img, first, P, centre, atlas_epi):
    """Mean signal per region for each volume. Also white matter (WM) and CSF signals (nuisance).
    WM = cerebral white matter (codes 2, 41), eroded twice so it does not touch grey matter.
    CSF = lateral ventricles (codes 4, 43)."""
    ids = volume_label_ids()
    wm = ndimage.binary_erosion(np.isin(atlas_epi, [2, 41]), iterations=2)
    csf = np.isin(atlas_epi, [4, 43])
    lab = np.zeros(atlas_epi.shape, int)                 # 0 = ignore, 1..68 = regions, 69 = WM, 70 = CSF
    for k, code in enumerate(ids, 1):
        lab[atlas_epi == code] = k
    lab[wm] = 69; lab[csf] = 70
    counts = np.bincount(lab.ravel(), minlength=71)
    n = img.shape[-1] - first
    ts = np.zeros((n, 71))
    for t in range(n):
        v = resample_to_ref(get_vol(img, first + t), P[t], img.affine, centre)
        ts[t] = np.bincount(lab.ravel(), weights=v.ravel(), minlength=71) / np.maximum(counts, 1)
    return ts[:, 1:69], ts[:, 69], ts[:, 70], counts[1:71]


# ---------------------------------------------------------------- run all people
if __name__ == "__main__":
    for sub in SUBJECTS:
        out = DERIV / sub
        if (out / "fmri.npz").exists():
            log(f"{sub}: already done, skipped")
            continue
        raw = RAW / sub / "func" / f"{sub}_task-rest_bold.nii.gz"
        sidecar = raw.with_name(f"{sub}_task-rest_bold.json")
        if not (raw.exists() and sidecar.exists()):
            log(f"{sub}: SKIPPED - no BOLD file (or json) in {raw.parent}")
            continue
        t0 = time.time()
        tr = json.load(open(sidecar))["RepetitionTime"]
        # open_bold() re-uses an existing decompressed temp file; one left by a killed run could be incomplete -> delete it
        stale = pathlib.Path(tempfile.gettempdir()) / raw.name.replace(".gz", "")
        if stale.exists():
            stale.unlink(); log(f"{sub}: removed a stale temp file from an interrupted run")
        try:
            img, tmp = open_bold(raw)
            log(f"{sub}: fMRI shape {img.shape}, voxel {np.round(img.header.get_zooms()[:3], 2)} mm, TR {tr} s")
            first = N_DUMMY
            P, mean_epi, centre = motion_correct(img, first, log)
            fd_raw = framewise_displacement(P)
            fd = framewise_displacement(P, tr=tr, lowpass=FD_LOWPASS)
            m, atlas_epi, epi_mask, epi_in_tpl, tpl = register_to_template(mean_epi, img.affine, log)
            roi, wm, csf, counts = extract_timeseries(img, first, P, centre, atlas_epi)
            del img
            os.remove(tmp)
        except Exception as e:                       # one bad person must not stop the others
            log(f"{sub}: FAILED ({type(e).__name__}: {e})")
            continue
        out.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out / "fmri.npz", motion=P, fd=fd, fd_raw=fd_raw, roi_raw=roi, wm=wm, csf=csf,
                            voxel_counts=counts, tr=tr)
        np.savez_compressed(out / "fmri_qc.npz", mean_epi=mean_epi, atlas_epi=atlas_epi.astype(np.int16),
                            epi_in_template=epi_in_tpl.astype(np.float32), template=tpl.astype(np.float32),
                            epi_affine=np.asarray(m.affine))
        log(f"{sub}: mean FD {fd_raw.mean():.3f} mm (filtered {fd.mean():.3f}); smallest region "
            f"{counts[:68].min()} voxels; finished in {(time.time() - t0) / 60:.1f} min")
    log("all subjects done")
