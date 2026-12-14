#!/usr/bin/env python3
"""
Independent period measurement for XO-3 b (TIC 8400842) from TESS SPOC 120s data.
Paper: Ivshina & Winn 2022 (arXiv 2202.03401)
Paper ephemeris: P = 3.191524 +/- 1e-6 d, T0 = 2454178.58918 +/- 0.00071 BJD_TDB
"""
import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from astropy.time import Time

try:
    import lightkurve as lk
    from astroquery.mast import Observations
except ImportError as e:
    print(f"Missing dependency: {e}")
    raise

# Paper ephemeris
P_PAPER = 3.191524  # days
P_PAPER_ERR = 1e-6  # days
T0_PAPER = 2454178.58918  # BJD_TDB
T0_PAPER_ERR = 0.00071  # days

SECTORS = [19, 59, 73, 86]
MAX_SECTORS = 3
WORKDIR = "/private/var/folders/8g/rf8t6np17vvcyz0p4np9wpx40000gn/T/opencode/tess-multi"

def trapezoid_model(t, T0, P, depth, dur, ingress):
    """Trapezoid transit model: t in days, returns relative flux."""
    phase = ((t - T0) / P) % 1.0
    phase = np.where(phase > 0.5, phase - 1.0, phase)  # center at 0
    half_dur = dur / 2.0
    in_half = ingress / 2.0
    
    model = np.ones_like(t)
    # Full transit
    full = np.abs(phase) <= (half_dur - in_half)
    # Ingress/egress
    ing = (np.abs(phase) > (half_dur - in_half)) & (np.abs(phase) <= half_dur)
    
    model[full] = 1.0 - depth
    model[ing] = 1.0 - depth * (1.0 - (half_dur - np.abs(phase[ing])) / in_half)
    return model

def trapezoid_residuals(params, t, flux, flux_err):
    T0, P, depth, dur, ingress = params
    model = trapezoid_model(t, T0, P, depth, dur, ingress)
    return (flux - model) / flux_err

def fit_transit(t, flux, flux_err, T0_guess, P_guess, dur_guess=0.1, ingress_guess=0.02):
    """Fit a single transit with trapezoid model."""
    # Initial guess: T0, P, depth, dur, ingress
    # Depth ~ 1% for hot Jupiter, duration ~ 0.1d, ingress ~ 0.02d
    p0 = [T0_guess, P_guess, 0.01, dur_guess, ingress_guess]
    
    # Bounds
    bounds = (
        [T0_guess - 0.1, P_guess * 0.9, 0.001, 0.01, 0.001],
        [T0_guess + 0.1, P_guess * 1.1, 0.05, 0.3, 0.1]
    )
    
    try:
        res = least_squares(trapezoid_residuals, p0, args=(t, flux, flux_err), 
                          bounds=bounds, max_nfev=200, verbose=0)
        T0_fit, P_fit, depth_fit, dur_fit, ingress_fit = res.x
        
        # Estimate errors from Jacobian
        J = res.jac
        measurement = True
        if J is not None:
            try:
                cov = np.linalg.inv(J.T @ J) * np.sum(res.fun**2) / (len(res.fun) - len(p0))
                T0_err = np.sqrt(cov[0, 0])
            except np.linalg.LinAlgError:
                # Singular covariance: the fit converged but the error is not
                # identifiable. Do not fabricate a 0.001 d error; report NaN and
                # mark the row as not a measurement so it cannot enter the period fit.
                print("  Warning: covariance matrix singular; T0 error not identifiable - "
                      "row marked as not a measurement")
                T0_err = float('nan')
                measurement = False
        else:
            print("  Warning: no Jacobian from fit; T0 error not identifiable - "
                  "row marked as not a measurement")
            T0_err = float('nan')
            measurement = False
        
        return T0_fit, T0_err, depth_fit, dur_fit, ingress_fit, res.cost, measurement
    except Exception as e:
        print(f"  Fit failed: {e}")
        return None

def detrend_flux(time, flux, window=1.0):
    """Simple flattening using running median."""
    from scipy.signal import medfilt
    # Use median filter with window ~1 day in cadences
    flux = flux.astype(np.float64)
    cadence = np.median(np.diff(time))
    window_cad = max(3, int(window / cadence))
    if window_cad % 2 == 0:
        window_cad += 1
    trend = medfilt(flux, window_cad)
    return flux / trend

def process_sector(sector):
    """Download and process one TESS sector."""
    print(f"\n=== Sector {sector} ===")
    try:
        search = lk.search_lightcurve(f"TIC 8400842", sector=sector, 
                                      author="SPOC", exptime=120)
        if len(search) == 0:
            print(f"  No data found")
            return []
        lc = search.download(quality_bitmask="default")
        if lc is None:
            print(f"  Download failed")
            return []
        
        # PDCSAP flux
        pdc = lc.PDCSAP_FLUX
        time = pdc.time.value  # BTJD
        flux = pdc.flux.value
        flux_err = pdc.flux_err.value if pdc.flux_err is not None else np.ones_like(flux) * np.nanmedian(np.abs(np.diff(flux)))
        
        # Drop NaNs
        mask = np.isfinite(time) & np.isfinite(flux) & np.isfinite(flux_err)
        time = time[mask]
        flux = flux[mask]
        flux_err = flux_err[mask]
        
        if len(time) < 100:
            print(f"  Too few points: {len(time)}")
            return []
        
        # Convert to BJD_TDB
        # BTJD = BJD - 2457000.0
        bjd = time + 2457000.0
        
        # Detrend
        flux_detrended = detrend_flux(bjd, flux)
        
        # Find transits near paper ephemeris
        # Transit occurs at T0 + n*P
        n_min = int(np.floor((bjd[0] - T0_PAPER) / P_PAPER))
        n_max = int(np.ceil((bjd[-1] - T0_PAPER) / P_PAPER))
        
        transits = []
        for n in range(n_min, n_max + 1):
            T_pred = T0_PAPER + n * P_PAPER
            # Window around predicted transit: +/- 0.5 day
            mask = np.abs(bjd - T_pred) < 0.5
            if np.sum(mask) < 10:
                continue
            
            t_win = bjd[mask]
            f_win = flux_detrended[mask]
            e_win = flux_err[mask]
            
            # Normalize flux to ~1
            f_norm = f_win / np.median(f_win)
            e_norm = e_win / np.median(f_win)
            
            # Fit transit
            result = fit_transit(t_win, f_norm, e_norm, T_pred, P_PAPER)
            if result is not None:
                T0_fit, T0_err, depth, dur, ingress, cost, measurement = result
                transits.append({
                    'sector': sector,
                    'n': n,
                    'T0_pred': T_pred,
                    'T0_fit': T0_fit,
                    'T0_err': T0_err,
                    'depth': depth,
                    'dur': dur,
                    'ingress': ingress,
                    'cost': cost,
                    'is_measurement': measurement
                })
                print(f"  n={n:3d}: T0_fit={T0_fit:.6f} +/- {T0_err:.6f}, depth={depth:.4f}, dur={dur:.4f}")
        
        print(f"  Found {len(transits)} transits")
        return transits
        
    except Exception as e:
        print(f"  Error: {e}")
        return []

def weighted_linear_fit(x, y, y_err):
    """Fit y = a + b*x with weights 1/y_err^2."""
    w = 1.0 / (y_err**2)
    W = np.sum(w)
    x_bar = np.sum(w * x) / W
    y_bar = np.sum(w * y) / W
    
    S_xx = np.sum(w * (x - x_bar)**2)
    S_xy = np.sum(w * (x - x_bar) * (y - y_bar))
    
    b = S_xy / S_xx
    a = y_bar - b * x_bar
    
    # Errors
    sigma2 = np.sum(w * (y - a - b*x)**2) / (len(x) - 2)
    b_err = np.sqrt(sigma2 / S_xx)
    a_err = np.sqrt(sigma2 * (1/W + x_bar**2 / S_xx))
    
    return a, b, a_err, b_err

def main():
    all_transits = []
    sectors_used = []
    
    for sector in SECTORS:
        if len(sectors_used) >= MAX_SECTORS:
            break
        transits = process_sector(sector)
        if transits:
            all_transits.extend(transits)
            sectors_used.append(sector)
    
    if not all_transits:
        print("No transits found!")
        return
    
    # Convert to arrays for fitting
    df = pd.DataFrame(all_transits)
    df.to_csv(os.path.join(WORKDIR, "transit_times.csv"), index=False)
    print(f"\nSaved {len(df)} transits to transit_times.csv")
    
    # Rows whose fit converged but whose covariance was singular (or that returned
    # no Jacobian) are marked is_measurement=False with T0_err = NaN. They can no
    # longer look like a 0.001 d measurement and are excluded from the period fit.
    if 'is_measurement' in df.columns:
        df_meas = df[df['is_measurement']].copy()
        df_bad = df[~df['is_measurement']]
        if len(df_bad):
            print(f"\n  Excluded {len(df_bad)} non-measurement row(s) (singular covariance / no Jacobian):")
            for _, row in df_bad.iterrows():
                print(f"    sector {int(row['sector'])} n={int(row['n'])}: "
                      f"T0_fit={row['T0_fit']:.6f} +/- {row['T0_err']} BJD_TDB (not a measurement)")
    else:
        df_meas = df.copy()
        df_bad = df.iloc[0:0]
    
    if len(df_meas) < 2:
        print("  Not enough valid measurements for a period fit")
        return
    
    # Fit T0 + n*P
    n = df_meas['n'].values
    T0_fit = df_meas['T0_fit'].values
    T0_err = df_meas['T0_err'].values
    
    a, b, a_err, b_err = weighted_linear_fit(n, T0_fit, T0_err)
    
    print(f"\n=== Period Fit ===")
    print(f"T0 (n=0) = {a:.6f} +/- {a_err:.6f} BJD_TDB")
    print(f"P = {b:.6f} +/- {b_err:.6f} d")
    print(f"Paper P = {P_PAPER:.6f} +/- {P_PAPER_ERR:.6f} d")
    print(f"Difference = {(b - P_PAPER):.6f} d = {(b - P_PAPER)/P_PAPER_ERR:.2f} sigma_paper")
    
    # O-C residuals
    T0_model = a + b * n
    oc_days = T0_fit - T0_model
    oc_seconds = oc_days * 86400
    
    rms = np.sqrt(np.mean(oc_seconds**2))
    max_oc = np.max(np.abs(oc_seconds))
    
    print(f"\n=== O-C Residuals ===")
    print(f"RMS = {rms:.1f} s")
    print(f"Max |O-C| = {max_oc:.1f} s")
    
    # Check for TTV-like signal
    # Reduced chi^2
    chi2 = np.sum((oc_days / T0_err)**2)
    dof = len(oc_days) - 2
    chi2_red = chi2 / dof if dof > 0 else np.nan
    print(f"chi2/dof = {chi2_red:.2f}")
    
    # Write RESULT.md
    with open(os.path.join(WORKDIR, "RESULT.md"), "w") as f:
        f.write(f"# XO-3 b (TIC 8400842) Independent Period Measurement\n\n")
        f.write(f"**Paper:** Ivshina & Winn 2022 (arXiv 2202.03401)\n")
        f.write(f"**Paper ephemeris:** P = {P_PAPER:.6f} +/- {P_PAPER_ERR:.6f} d, T0 = {T0_PAPER:.5f} +/- {T0_PAPER_ERR:.5f} BJD_TDB\n\n")
        
        f.write(f"## Sectors Used\n")
        f.write(f"{', '.join(map(str, sectors_used))} (of {SECTORS} available)\n\n")
        
        f.write(f"## Transits Fitted\n")
        f.write(f"Total: {len(df)} transits\n")
        for _, row in df.iterrows():
            flag = "" if row['is_measurement'] else " (not a measurement - singular covariance)"
            f.write(f"  Sector {int(row['sector'])}: n={int(row['n'])}, T0={row['T0_fit']:.6f} +/- {row['T0_err']:.6f} BJD_TDB{flag}\n")
        if len(df_bad):
            f.write(f"\n  Excluded from period fit: {len(df_bad)} non-measurement row(s) with T0_err = NaN.\n")
        f.write(f"\n")
        
        f.write(f"## Fitted Ephemeris (weighted least squares, measurements only)\n")
        f.write(f"T0 = {a:.6f} +/- {a_err:.6f} BJD_TDB\n")
        f.write(f"P = {b:.6f} +/- {b_err:.6f} d\n\n")
        
        f.write(f"## Comparison with Paper\n")
        f.write(f"Paper P = {P_PAPER:.6f} +/- {P_PAPER_ERR:.6f} d\n")
        f.write(f"Difference = {(b - P_PAPER):.6f} d = {(b - P_PAPER)/P_PAPER_ERR:.2f} × paper 1σ\n\n")
        
        f.write(f"## O-C Residuals\n")
        f.write(f"RMS = {rms:.1f} s\n")
        f.write(f"Max |O-C| = {max_oc:.1f} s\n")
        f.write(f"χ²/dof = {chi2_red:.2f}\n\n")
        
        f.write(f"## Interpretation\n")
        if chi2_red > 2:
            f.write(f"The O-C residuals show excess scatter (χ²/dof = {chi2_red:.2f}), suggesting possible TTVs ")
            f.write(f"at the ~{np.sqrt(chi2_red):.1f}σ level. However, with only {len(df)} transits from {len(sectors_used)} sectors, ")
            f.write(f"this could also reflect underestimated per-transit errors or systematics.\n")
        else:
            f.write(f"The O-C residuals are consistent with the fitted ephemeris (χ²/dof = {chi2_red:.2f}). ")
            f.write(f"No significant TTV signal is detected above the noise floor of ~{rms:.0f} s RMS.\n")
        f.write(f"\n**Caveats:** Small number of transits; per-transit errors from trapezoid-fit Jacobian may be optimistic; ")
        f.write(f"systematic errors from detrending, stellar variability, or instrument systematics not included.\n")
    
    print(f"\nResults written to RESULT.md")
    
    # Print summary
    print(f"\n=== SUMMARY ===")
    print(f"Sectors: {sectors_used}")
    print(f"Transits: {len(df)}")
    print(f"P = {b:.6f} +/- {b_err:.6f} d")
    print(f"Paper P = {P_PAPER:.6f} +/- {P_PAPER_ERR:.6f} d")
    print(f"Diff = {(b - P_PAPER)/P_PAPER_ERR:.2f} sigma_paper")
    print(f"O-C RMS = {rms:.1f} s, Max = {max_oc:.1f} s")
    print(f"chi2/dof = {chi2_red:.2f}")

if __name__ == "__main__":
    main()