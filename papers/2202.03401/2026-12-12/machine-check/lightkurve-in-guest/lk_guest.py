"""lightkurve detrend stage for XO-3 Sector 19 - guest script for ounce-core."""
import os
os.environ['MPLBACKEND'] = 'Agg'
os.environ['MPLCONFIGDIR'] = '/tmp/matplotlib'
import sys
import hashlib
import numpy as np
import lightkurve as lk
import io

def main():
    if len(sys.argv) < 2:
        print("Usage: lk_guest.py <fits_file>", file=sys.stderr)
        sys.exit(1)
    
    fits_file = sys.argv[1]
    print(f"Reading {fits_file}", flush=True)
    
    # Read the FITS file
    lc = lk.read(fits_file)
    print(f"Loaded: {type(lc)}", flush=True)
    
    # Prefer PDCSAP_FLUX
    raw = lc.pdcsap_flux if getattr(lc, "pdcsap_flux", None) is not None else lc.flux
    
    # Build arrays in BTJD
    t_all = np.asarray(lc.time.value, dtype=float)  # BTJD for TESS
    y_all = np.asarray(raw.value, dtype=float)
    
    # Remove NaNs
    m = np.isfinite(t_all) & np.isfinite(y_all)
    t_all, y_all = t_all[m], y_all[m]
    
    # Median normalize
    med = np.median(y_all)
    y_norm = y_all / med
    
    print(f"PDCSAP points after NaN removal: {len(t_all)}", flush=True)
    print(f"Time span BTJD {t_all.min():.5f} .. {t_all.max():.5f}", flush=True)
    
    # Flatten (same detrending call as fit_xo3.py)
    dt_med = np.median(np.diff(t_all))
    win = int(np.clip(round(1.0 / max(dt_med, 1e-5)), 51, 801))
    if win % 2 == 0:
        win += 1
    print(f"Flatten window_length={win}, polyorder=2, break_tolerance=5", flush=True)
    
    flat = lc.flatten(window_length=win, polyorder=2, break_tolerance=5)
    flat = flat.remove_nans()
    
    flat_t = np.asarray(flat.time.value, float)
    flat_y = np.asarray(flat.flux.value, float)
    
    # Write CSV to stdout instead of file (rootfs is read-only)
    output_buffer = io.StringIO()
    np.savetxt(output_buffer, np.column_stack([flat_t, flat_y]), delimiter=",", header="btjd,flux_norm", comments="")
    csv_content = output_buffer.getvalue()
    print(csv_content, end="", flush=True)
    
    # Compute sha256 of the CSV
    csv_sha256 = hashlib.sha256(csv_content.encode()).hexdigest()
    print(f"CSV sha256: {csv_sha256}", flush=True)
    
    # Summary stats
    print(f"flat_t range: {flat_t.min():.6f} .. {flat_t.max():.6f}", flush=True)
    print(f"flat_y range: {flat_y.min():.6f} .. {flat_y.max():.6f}", flush=True)
    print(f"flat_y median: {np.median(flat_y):.6f}", flush=True)
    print(f"flat_y std: {np.std(flat_y):.6f}", flush=True)
    print(f"flat_y mean: {np.mean(flat_y):.6f}", flush=True)

if __name__ == "__main__":
    main()
