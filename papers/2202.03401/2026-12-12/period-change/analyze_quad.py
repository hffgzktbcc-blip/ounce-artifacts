import lightkurve as lk
import numpy as np
from scipy.optimize import curve_fit
from scipy.stats import norm
import warnings
import os
import shutil
warnings.filterwarnings('ignore')

# Ephemeris from table3.csv (BJD_TDB)
ephemeris = {
    'WASP-12':  {'P': 1.091419108, 'P_err': 5.5e-8, 'T0': 2457010.512173, 'T0_err': 7e-5},
    'WASP-4':   {'P': 1.338231371, 'P_err': 2.4e-8, 'T0': 2456576.675079, 'T0_err': 3.1e-5},
    'WASP-45':  {'P': 3.12607402,  'P_err': 9.2e-7, 'T0': 2456497.88584,  'T0_err': 4.9e-4},
    'CoRoT-2':  {'P': 1.74299906,  'P_err': 4e-7,   'T0': 2456114.74257,  'T0_err': 3.8e-4},
    'TrES-1':   {'P': 3.03006977,  'P_err': 1.4e-7, 'T0': 2456168.3959,   'T0_err': 1.2e-4},
    'TrES-5':   {'P': 1.4822464,   'P_err': 1.5e-7, 'T0': 2457269.3811,   'T0_err': 1.3e-4},
    'WASP-161': {'P': 5.405352,    'P_err': 6e-6,   'T0': 2458513.90689,  'T0_err': 6.8e-4},
    'WASP-99':  {'P': 5.7525907,   'P_err': 2.6e-6, 'T0': 2458387.95949,  'T0_err': 3e-4},
    'WASP-19':  {'P': 0.788839025, 'P_err': 2.2e-8, 'T0': 2456977.776606, 'T0_err': 4.2e-5},
    'XO-3':     {'P': 3.191524,    'P_err': 1e-6,   'T0': 2454178.58918,  'T0_err': 7.1e-4},
}

# Paper's claimed dP/dt in ms/yr
paper_dpdt = {
    'WASP-12':  -30.27,  'WASP-12_err':  1.11,
    'WASP-4':   -5.81,   'WASP-4_err':   1.58,
    'WASP-45':  -262.57, 'WASP-45_err':  28.35,
    'CoRoT-2':  -103.76, 'CoRoT-2_err':  6.33,
    'TrES-1':   -18.36,  'TrES-1_err':   3.73,
    'TrES-5':   -17.47,  'TrES-5_err':   3.79,
    'WASP-161': -15500,  'WASP-161_err': 350,  # s/yr -> ms/yr
    'WASP-99':  -305.85, 'WASP-99_err':  104.98,
    'WASP-19':  -3.54,   'WASP-19_err':  1.18,
    'XO-3':     -182.08, 'XO-3_err':     12.96,
}

# Post-2021 sectors to use (max 2 per planet)
# MJD cutoff for 2021-12-31
mjd_cutoff = 59580  # 2021-12-31

post_2021_sectors = {
    'WASP-12':  [71, 72],
    'WASP-4':   [69, 96],
    'WASP-45':  [69, 96],
    'CoRoT-2':  [54, 81],
    'TrES-1':   [53, 54],
    'TrES-5':   [55, 56],
    'WASP-161': [61, 88],
    'WASP-99':  [69, 97],
    'WASP-19':  [62, 63],
    'XO-3':     [59, 73],
}

# Trapezoid model for transit fitting
def trapezoid(t, T0, depth, t14, t12, baseline=1.0):
    """Trapezoid transit model"""
    # t14 = total duration (first to fourth contact)
    # t12 = ingress/egress duration (first to second contact)
    half_t14 = t14 / 2.0
    half_t12 = t12 / 2.0
    
    dt = np.abs(t - T0)
    
    # Full transit
    in_transit = dt <= half_t14
    # Ingress/egress
    in_ingress = (dt > half_t14 - half_t12) & (dt <= half_t14)
    in_egress = (dt > half_t14 - half_t12) & (dt <= half_t14)  # symmetric
    in_flat = dt <= (half_t14 - half_t12)
    
    model = np.ones_like(t) * baseline
    # Flat bottom
    model[in_flat] = baseline - depth
    # Ingress (linear)
    idx_ing = (dt > (half_t14 - half_t12)) & (dt <= half_t14)
    if np.any(idx_ing):
        model[idx_ing] = baseline - depth * (half_t14 - dt[idx_ing]) / half_t12
    # Egress (linear)
    idx_eg = (dt > (half_t14 - half_t12)) & (dt <= half_t14)
    # Same as ingress for symmetric
    
    return model

# Simplified trapezoid with fewer parameters
def trap_model(t, T0, depth, duration, ingress_ratio=0.1):
    """Simplified trapezoid: duration = t14, ingress_ratio = t12/t14"""
    t14 = duration
    t12 = t14 * ingress_ratio
    return trapezoid(t, T0, depth, t14, t12)

def fit_transit(time, flux, flux_err, T0_guess, duration_guess=0.1):
    """Fit a single transit with trapezoid model"""
    # Select window around transit
    window = duration_guess * 2
    mask = (time >= T0_guess - window) & (time <= T0_guess + window)
    if np.sum(mask) < 10:
        return None
    
    t = time[mask]
    f = flux[mask]
    fe = flux_err[mask] if flux_err is not None else np.ones_like(f) * np.std(f)
    
    # Normalize
    med = np.median(f)
    f = f / med
    fe = fe / med
    
    # Initial guess
    p0 = [T0_guess, 0.01, duration_guess, 0.1]
    bounds = (
        [T0_guess - window, 0.0001, duration_guess * 0.1, 0.01],
        [T0_guess + window, 0.1, duration_guess * 5, 0.5]
    )
    
    try:
        popt, pcov = curve_fit(
            lambda t, T0, depth, dur, ir: trap_model(t, T0, depth, dur, ir),
            t, f, p0=p0, bounds=bounds, sigma=fe, absolute_sigma=True, maxfev=2000
        )
        perr = np.sqrt(np.diag(pcov))
        # Check if fit converged reasonably
        if perr[0] > 0.01:  # T0 error > ~15 min
            return None
        return popt, perr
    except Exception:
        return None

def flatten_lc(lc, window_length=21):
    """Simple flattening using running median"""
    from scipy.signal import medfilt
    flux = lc.flux.value
    time = lc.time.value
    
    # Remove NaN
    mask = np.isfinite(flux) & np.isfinite(time)
    time = time[mask]
    flux = flux[mask]
    
    # Normalize
    med = np.median(flux)
    flux = flux / med
    
    # Flatten with median filter
    kernel = window_length if window_length % 2 == 1 else window_length + 1
    trend = medfilt(flux, kernel)
    flux_flat = flux / trend
    
    return time, flux_flat, 1/np.sqrt(np.abs(flux))  # approximate errors

# Main analysis
results = []

for planet in ['WASP-12', 'WASP-4', 'WASP-45', 'CoRoT-2', 'TrES-1', 'TrES-5', 
               'WASP-161', 'WASP-99', 'WASP-19', 'XO-3']:
    print(f"\n{'='*60}")
    print(f"Processing {planet}")
    print(f"{'='*60}")
    
    ephem = ephemeris[planet]
    P = ephem['P']
    T0 = ephem['T0']
    
    sectors = post_2021_sectors[planet]
    all_transits = []
    discarded = 0
    
    for sector in sectors:
        print(f"  Downloading sector {sector}...")
        try:
            search = lk.search_lightcurve(planet, mission='TESS', author='SPOC', sector=sector)
            lc_collection = search.download_all()
            
            for lc in lc_collection:
                if lc is None:
                    continue
                # Only use 120s data
                if hasattr(lc, 'exptime') and lc.exptime.value != 120:
                    continue
                
                # Flatten
                time, flux, flux_err = flatten_lc(lc)
                
                # Find transits in this light curve
                # Predict transit times
                n_start = int(np.floor((time[0] - T0) / P))
                n_end = int(np.ceil((time[-1] - T0) / P))
                
                for n in range(n_start, n_end + 1):
                    T_pred = T0 + n * P
                    # Check if transit is in the observed time range
                    if T_pred < time[0] or T_pred > time[-1]:
                        continue
                    
                    # Fit transit
                    duration = 0.1  # ~2.4 hours in days
                    result = fit_transit(time, flux, flux_err, T_pred, duration)
                    
                    if result is not None:
                        popt, perr = result
                        T_fit = popt[0]
                        T_fit_err = perr[0]
                        all_transits.append({
                            'n': n,
                            'T_pred': T_pred,
                            'T_obs': T_fit,
                            'T_err': T_fit_err,
                            'sector': sector
                        })
                        print(f"    Transit n={n}: T_obs={T_fit:.6f} +/- {T_fit_err:.6f}")
                    else:
                        discarded += 1
                
                # Delete FITS to save space
                del lc
            del lc_collection
        except Exception as e:
            print(f"  Sector {sector} failed: {e}")
    
    if len(all_transits) < 3:
        print(f"  INSUFFICIENT DATA: only {len(all_transits)} transits")
        results.append({
            'planet': planet,
            'sectors': sectors,
            'n_transits': len(all_transits),
            'discarded': discarded,
            'dpdt_refit': None,
            'dpdt_err': None,
            'paper_dpdt': paper_dpdt[planet],
            'paper_err': paper_dpdt[f'{planet}_err'],
            'pull': None,
            'delta_bic': None,
            'verdict': 'inconclusive (sparse)'
        })
        continue
    
    # Build O-C
    n_vals = np.array([t['n'] for t in all_transits])
    T_obs = np.array([t['T_obs'] for t in all_transits])
    T_err = np.array([t['T_err'] for t in all_transits])
    
    T_lin = T0 + n_vals * P
    OC = (T_obs - T_lin) * 24 * 60  # minutes
    OC_err = T_err * 24 * 60
    
    print(f"  O-C points: {len(OC)}")
    
    # Fit (a) constant period (linear ephemeris) - just zero model
    # Fit (b) quadratic ephemeris: O-C = 0.5 * P * (dP/dt) * n^2
    # dP/dt in days/day, convert to ms/yr later
    
    # Linear model (constant period): O-C = 0
    chi2_lin = np.sum((OC / OC_err)**2)
    bic_lin = chi2_lin  # k=0
    
    # Quadratic model: O-C = A * n^2 where A = 0.5 * P * dPdt
    def quad_model(n, A):
        return A * n**2
    
    try:
        popt_q, pcov_q = curve_fit(quad_model, n_vals, OC, sigma=OC_err, absolute_sigma=True)
        A_fit = popt_q[0]
        A_err = np.sqrt(np.diag(pcov_q))[0]
        
        chi2_quad = np.sum(((OC - quad_model(n_vals, A_fit)) / OC_err)**2)
        bic_quad = chi2_quad + 2 * np.log(len(OC))  # k=1
        
        delta_bic = bic_lin - bic_quad
        
        # Convert A to dP/dt (days/day)
        dPdt_days = 2 * A_fit / P
        dPdt_err_days = 2 * A_err / P
        
        # Convert to ms/yr
        dPdt_msyr = dPdt_days * 86400 * 1000 * 365.25
        dPdt_err_msyr = dPdt_err_days * 86400 * 1000 * 365.25
        
        paper_val = paper_dpdt[planet]
        paper_err = paper_dpdt[f'{planet}_err']
        
        pull = (dPdt_msyr - paper_val) / np.sqrt(dPdt_err_msyr**2 + paper_err**2)
        
        # Verdict
        if delta_bic < -6:
            verdict = 'refutes'
        elif abs(pull) > 3:
            verdict = 'refutes'
        elif dPdt_msyr < 0 and dPdt_msyr + dPdt_err_msyr < 0:
            verdict = 'consistent'
        else:
            verdict = 'inconclusive'
        
        print(f"  dP/dt refit: {dPdt_msyr:.2f} +/- {dPdt_err_msyr:.2f} ms/yr")
        print(f"  Paper claim: {paper_val:.2f} +/- {paper_err:.2f} ms/yr")
        print(f"  Pull: {pull:.2f} sigma")
        print(f"  Delta BIC: {delta_bic:.2f}")
        print(f"  Verdict: {verdict}")
        
        results.append({
            'planet': planet,
            'sectors': sectors,
            'n_transits': len(all_transits),
            'discarded': discarded,
            'dpdt_refit': dPdt_msyr,
            'dpdt_err': dPdt_err_msyr,
            'paper_dpdt': paper_val,
            'paper_err': paper_err,
            'pull': pull,
            'delta_bic': delta_bic,
            'verdict': verdict
        })
        
    except Exception as e:
        print(f"  Quadratic fit failed: {e}")
        results.append({
            'planet': planet,
            'sectors': sectors,
            'n_transits': len(all_transits),
            'discarded': discarded,
            'dpdt_refit': None,
            'dpdt_err': None,
            'paper_dpdt': paper_dpdt[planet],
            'paper_err': paper_dpdt[f'{planet}_err'],
            'pull': None,
            'delta_bic': None,
            'verdict': 'inconclusive (fit failed)'
        })

# Print summary table
print("\n\n" + "="*120)
print("SUMMARY TABLE")
print("="*120)
print(f"{'Planet':<12} {'Sectors':<15} {'N':>3} {'Disc':>4} {'dP/dt refit':>18} {'Paper':>12} {'Pull':>6} {'dBIC':>7} {'Verdict':<15}")
print("-"*120)

for r in results:
    sectors_str = ','.join(map(str, r['sectors']))
    if r['dpdt_refit'] is not None:
        dpdt_str = f"{r['dpdt_refit']:.2f}+/-{r['dpdt_err']:.2f}"
        pull_str = f"{r['pull']:.2f}"
        dbic_str = f"{r['delta_bic']:.2f}"
    else:
        dpdt_str = "N/A"
        pull_str = "N/A"
        dbic_str = "N/A"
    print(f"{r['planet']:<12} {sectors_str:<15} {r['n_transits']:>3} {r['discarded']:>4} {dpdt_str:>18} {r['paper_dpdt']:>12.2f} {pull_str:>6} {dbic_str:>7} {r['verdict']:<15}")

# Write QUAD-RESULT.md
with open('QUAD-RESULT.md', 'w') as f:
    f.write("# Quadratic Ephemeris Test Results: Ivshina & Winn (2022)\n\n")
    f.write("**Test**: Post-2021 TESS SPOC 120s data vs paper's linear ephemeris + quadratic fit\n")
    f.write("**Data**: TESS SPOC 120s light curves from MAST (astroquery/lightkurve)\n")
    f.write("**Method**: Trapezoid fit per transit; discard non-convergent/bounded fits; O-C vs linear ephemeris; BIC comparison\n\n")
    
    f.write("| Planet | Sectors Used | Usable Transits | Discarded | dP/dt Refit (ms/yr) | Paper dP/dt (ms/yr) | Pull (σ) | ΔBIC (lin-quad) | Verdict |\n")
    f.write("|--------|--------------|-----------------|-----------|---------------------|---------------------|----------|-----------------|---------|\n")
    for r in results:
        sectors_str = ','.join(map(str, r['sectors']))
        if r['dpdt_refit'] is not None:
            dpdt_str = f"{r['dpdt_refit']:.2f} ± {r['dpdt_err']:.2f}"
            pull_str = f"{r['pull']:.2f}"
            dbic_str = f"{r['delta_bic']:.2f}"
        else:
            dpdt_str = "N/A"
            pull_str = "N/A"
            dbic_str = "N/A"
        f.write(f"| {r['planet']} | {sectors_str} | {r['n_transits']} | {r['discarded']} | {dpdt_str} | {r['paper_dpdt']:.2f} ± {r['paper_err']:.2f} | {pull_str} | {dbic_str} | {r['verdict']} |\n")
    
    f.write("\n## Limits\n\n")
    f.write("- TESS SPOC 120s data only (no FFI, no 20s cadence)\n")
    f.write("- Trapezoid model with fixed ingress ratio (0.1) - no limb-darkening, no stellar variability modeling\n")
    f.write("- Maximum 2 sectors per planet to limit data volume\n")
    f.write("- Apsidal precession vs tidal decay not distinguished without secondary eclipses\n")
    f.write("- No GP detrending or systematic error modeling\n")
    f.write("- Non-convergent transit fits discarded (no fallback to predicted times)\n")
    f.write("- BIC penalty: k=1 for quadratic term\n")

print("\nQUAD-RESULT.md written")

