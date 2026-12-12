"""XO-3 b: one-sector TESS SPOC check vs Ivshina & Winn (2022) ephemeris."""
import json
import numpy as np
import lightkurve as lk
from scipy.optimize import least_squares

TARGET = "XO-3"  # TIC 185483304 returned 0 rows; MAST resolves XO-3 to TIC 8400842
P_PAPER = 3.191524          # d
T0_PAPER = 2454178.58918    # BJD_TDB
P_ERR = 1e-6                # d
T0_ERR = 0.00071            # d

def trapezoid(t, t0, depth, t14, tau, base, slope):
    # total duration t14, ingress/egress duration tau, flat bottom t14-2*tau
    x = np.abs(t - t0)
    half_flat = max(t14/2 - tau, 0.0)
    half_tot = t14/2
    shape = np.where(x <= half_flat, 1.0,
             np.where(x >= half_tot, 0.0, (half_tot - x)/max(tau, 1e-6)))
    return base + slope*(t - t0) - depth*shape

def main():
    print(f"Searching MAST for {TARGET} ...", flush=True)
    search = lk.search_lightcurve(TARGET, mission="TESS", author="SPOC")
    print(search, flush=True)
    if len(search) == 0:
        raise RuntimeError("No SPOC TESS light curves found for XO-3")
    print("table columns:", list(search.table.colnames), flush=True)
    # MAST returns Sector 19 SPOC 120 s first; take index 0 explicitly
    idx = 0
    chosen = search[idx]
    import re
    m = re.search(r"Sector\s+(\d+)", str(chosen))
    sector = int(m.group(1)) if m else -1
    print(f"Chosen index {idx} sector {sector}: {chosen}", flush=True)

    print("Downloading ...", flush=True)
    lc = chosen.download()
    if hasattr(lc, "to_lightcurve"):
        try: lc = lc.to_lightcurve(method="first")
        except Exception as e: print("to_lightcurve first failed:", e)
    print(type(lc), flush=True)
    # Prefer PDCSAP_FLUX
    raw = lc.pdcsap_flux if getattr(lc, "pdcsap_flux", None) is not None else lc.flux
    # Build arrays in BTJD
    t_all = np.asarray(lc.time.value, dtype=float)  # BTJD for TESS
    y_all = np.asarray(raw.value, dtype=float)
    dy_all = np.asarray(raw.error.value, dtype=float) if getattr(raw, "error", None) is not None else np.full_like(y_all, np.nan)
    m = np.isfinite(t_all) & np.isfinite(y_all)
    t_all, y_all, dy_all = t_all[m], y_all[m], dy_all[m]
    med = np.median(y_all)
    y_norm = y_all/med
    print(f"PDCSAP points after NaN removal: {len(t_all)}  median cadence (d): {np.median(np.diff(t_all)):.6f}", flush=True)
    print(f"Time span BTJD {t_all.min():.5f} .. {t_all.max():.5f}", flush=True)

    # --- Flatten for a BLS sanity check only ---
    bls_info = {}
    try:
        from lightkurve import TessLightCurve
        tmp = TessLightCurve(np.ma.masked_invalid(y_norm), time=t_all) if False else None
    except Exception:
        tmp = None
    # Use lightkurve flatten on the downloaded object if possible
    flat_t = flat_y = None
    try:
        dt_med = np.median(np.diff(t_all))
        win = int(np.clip(round(1.0/max(dt_med,1e-5)), 51, 801))
        if win % 2 == 0: win += 1
        flat = lc.flatten(window_length=win, polyorder=2, break_tolerance=5)
        flat = flat.remove_nans()
        flat_t = np.asarray(flat.time.value, float)
        flat_y = np.asarray(flat.flux.value, float)
        # clip strong positive outliers for BLS
        sig = 1.4826*np.median(np.abs(flat_y-np.median(flat_y)))
        keep = flat_y < np.median(flat_y) + 5*sig
        from astropy.timeseries import BoxLeastSquares
        bls = BoxLeastSquares(flat_t[keep], flat_y[keep])
        pg = bls.autopower(duration=[0.08, 0.12, 0.18], minimum_period=2.5, maximum_period=4.0)
        bi = int(np.argmax(pg.power))
        bls_info = {"period": float(pg.period[bi]), "power": float(pg.power[bi]),
                    "duration": float(pg.duration[bi])}
        try: bls_info["transit_time_btjd"] = float(pg.transit_time[bi])
        except Exception: pass
        print("BLS (sanity, flattened):", bls_info, flush=True)
    except Exception as e:
        print(f"BLS/flatten failed (continuing to trapezoid fit): {e!r}", flush=True)

    # --- Choose a transit near the middle of the sector, per paper ephemeris ---
    t_mid_btjd = 0.5*(t_all.min()+t_all.max())
    t_mid_bjd = t_mid_btjd + 2457000.0
    n_mid = int(round((t_mid_bjd - T0_PAPER)/P_PAPER))
    # search a few cycles around middle for best coverage in +-0.6 d
    best = None
    for n in range(n_mid-3, n_mid+4):
        pred_bjd = T0_PAPER + n*P_PAPER
        pred_btjd = pred_bjd - 2457000.0
        inwin = np.abs(t_all - pred_btjd) <= 0.6
        cnt = int(inwin.sum())
        # coverage: points in +-0.15d core
        core = int((np.abs(t_all-pred_btjd) <= 0.15).sum())
        score = (core, cnt)
        if best is None or score > best[0]:
            best = (score, n, pred_bjd, pred_btjd)
    _, n_cycle, pred_bjd, pred_btjd = best
    print(f"Chosen cycle n={n_cycle} predicted BJD={pred_bjd:.5f} (BTJD {pred_btjd:.5f}) coverage={best[0]}", flush=True)

    win = np.abs(t_all - pred_btjd) <= 0.6
    tw, yw = t_all[win], y_norm[win]
    print(f"Fit window points: {len(tw)}", flush=True)

    # --- Trapezoid fit on (unflattened, median-normalised) PDCSAP ---
    p0 = [pred_btjd, 0.008, 0.14, 0.02, 1.0, 0.0]
    lo = [pred_btjd-0.2, 0.0, 0.04, 0.002, 0.9, -0.05]
    hi = [pred_btjd+0.2, 0.04, 0.35, 0.08, 1.1, 0.05]
    def resid(p):
        return trapezoid(tw, *p) - yw
    sol = least_squares(resid, p0, bounds=(lo, hi), xtol=1e-12, ftol=1e-12)
    t0_fit_btjd, depth, t14, tau, base, slope = sol.x
    res = sol.fun
    dof = max(len(tw)-len(sol.x), 1)
    s2 = np.sum(res**2)/dof
    try:
        cov = np.linalg.inv(sol.jac.T @ sol.jac) * s2
        err_t0 = float(np.sqrt(cov[0,0]))
    except Exception as e:
        print("covariance failed:", e); err_t0 = float("nan")
    rms = float(np.sqrt(np.mean(res**2)))
    print(f"Trapezoid fit: t0(BTJD)={t0_fit_btjd:.6f} +- {err_t0:.6f} d  depth={depth:.5f} T14={t14:.4f} tau={tau:.4f} base={base:.5f} slope={slope:.5f} rms={rms:.6f}", flush=True)

    t0_fit_bjd = t0_fit_btjd + 2457000.0
    n_check = int(round((t0_fit_bjd - T0_PAPER)/P_PAPER))
    pred2 = T0_PAPER + n_check*P_PAPER
    diff_d = t0_fit_bjd - pred2
    diff_s = diff_d*86400.0
    pred_err_d = float(np.sqrt(T0_ERR**2 + (n_check*P_ERR)**2))
    comb_err_d = float(np.sqrt(err_t0**2 + pred_err_d**2)) if np.isfinite(err_t0) else float("nan")
    sigma = diff_d/comb_err_d if comb_err_d else float("nan")
    print(f"n_check={n_check} predicted={pred2:.6f} diff={diff_d:.6f} d = {diff_s:.1f} s; pred_err={pred_err_d*86400:.1f} s; comb={comb_err_d*86400:.1f} s; {sigma:.2f} sigma", flush=True)

    result = {
        "target": "XO-3 (MAST TIC 8400842; suggested TIC 185483304 returned 0 rows)", "sector": sector,
        "n_points_pdcsap_nonan": int(len(t_all)), "n_points_fit_window": int(len(tw)),
        "bls": bls_info,
        "fitted_t0_bjd_tdb": float(t0_fit_bjd), "fitted_t0_err_d": err_t0,
        "fitted_t0_btjd": float(t0_fit_btjd),
        "depth": float(depth), "duration_t14_d": float(t14), "ingress_tau_d": float(tau),
        "rms_fit_window": rms,
        "cycle_n": int(n_cycle), "paper_P": P_PAPER, "paper_T0": T0_PAPER,
        "predicted_bjd_tdb": float(pred2), "predicted_err_d": pred_err_d,
        "diff_d": float(diff_d), "diff_s": float(diff_s),
        "combined_err_d": comb_err_d, "diff_combined_sigma": float(sigma),
    }
    with open("result.json", "w") as f: json.dump(result, f, indent=2)
    with open("fit_result.csv", "w") as f:
        f.write("sector,n_points_pdcsap,n_points_fit,fitted_t0_bjd,fitted_t0_err_d,predicted_bjd,predicted_err_d,diff_s,combined_err_s,diff_sigma,depth,duration_d\n")
        f.write(f"{sector},{len(t_all)},{len(tw)},{t0_fit_bjd:.6f},{err_t0:.6f},{pred2:.6f},{pred_err_d:.6f},{diff_s:.2f},{comb_err_d*86400:.2f},{sigma:.3f},{depth:.6f},{t14:.6f}\n")
    # window data for inspection (small)
    np.savetxt("fit_window.csv", np.column_stack([tw, yw]), delimiter=",", header="btjd,pdcsap_flux_norm", comments="")
    print(json.dumps(result, indent=2), flush=True)

if __name__ == "__main__":
    main()
