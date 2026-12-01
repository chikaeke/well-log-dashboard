"""Basic petrophysics calculations for well log analysis."""

import numpy as np
import pandas as pd

NULL_VALUE = -999.25  # standard null value in LAS files


def clean_nulls(df, null_value=NULL_VALUE):
    """Replace the LAS null value with NaN so it doesn't ruin averages."""
    return df.replace(null_value, np.nan)


def shale_volume(gr, gr_min, gr_max):
    """Vsh = (GR - GR_min) / (GR_max - GR_min)."""
    if gr_max == gr_min:
        raise ValueError("gr_max and gr_min must be different")
    vsh = (gr - gr_min) / (gr_max - gr_min)
    return vsh.clip(0, 1)  # a fraction can't be below 0 or above 1


def density_porosity(rhob, rho_matrix=2.65, rho_fluid=1.0):
    """phi = (rho_matrix - rhob) / (rho_matrix - rho_fluid). Defaults: sandstone, fresh water."""
    if rho_matrix == rho_fluid:
        raise ValueError("rho_matrix and rho_fluid must be different")
    phi = (rho_matrix - rhob) / (rho_matrix - rho_fluid)
    return phi.clip(0, 1)


def archie_sw(rt, phi, rw, a=1.0, m=2.0, n=2.0):
    """Sw = ((a * Rw) / (phi^m * Rt)) ^ (1/n)."""
    # Archie can't be applied where porosity or resistivity is zero or negative
    valid = (phi > 0) & (rt > 0)
    sw = pd.Series(np.nan, index=rt.index)
    sw[valid] = ((a * rw) / ((phi[valid] ** m) * rt[valid])) ** (1.0 / n)
    return sw.clip(0, 1)


def net_pay_flag(vsh, phi, sw, vsh_cutoff=0.4, phi_cutoff=0.10, sw_cutoff=0.6):
    """True where the rock is clean, porous and hydrocarbon-bearing."""
    return (vsh < vsh_cutoff) & (phi > phi_cutoff) & (sw < sw_cutoff)


def summarize(df, depth_col="DEPT", pay_col="PAY"):
    """Net pay thickness, net-to-gross and pay averages for the interval."""
    step = float(np.nanmedian(np.diff(df[depth_col].values)))
    gross = float(df[depth_col].max() - df[depth_col].min())
    pay = df[df[pay_col]]
    net_pay = len(pay) * step
    return {
        "gross_thickness": gross,
        "net_pay": net_pay,
        "net_to_gross": net_pay / gross if gross > 0 else np.nan,
        "avg_porosity_pay": float(pay["PHI"].mean()) if len(pay) else np.nan,
        "avg_sw_pay": float(pay["SW"].mean()) if len(pay) else np.nan,
    }
