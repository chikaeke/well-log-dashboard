"""Well Log Dashboard (Streamlit).

Upload a LAS file (or use the sample), set the parameters in the sidebar,
and see shale volume, porosity, water saturation and net pay.

Run:  streamlit run app.py
"""

import io

import lasio
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import petrophysics as pp

st.set_page_config(page_title="Well Log Dashboard", layout="wide")
st.title("Well Log Dashboard")
st.caption("Petrophysical analysis from LAS well logs: Vsh, porosity, Sw and net pay.")

# ---------- Load data ----------
uploaded = st.sidebar.file_uploader("Upload a LAS file", type=["las"])

if uploaded is not None:
    text = uploaded.getvalue().decode("utf-8", errors="ignore")
    las = lasio.read(io.StringIO(text))
    source = uploaded.name
else:
    las = lasio.read("data/sample_well.las")
    source = "data/sample_well.las (synthetic demo data)"

df = pp.clean_nulls(las.df().reset_index())
depth_name = df.columns[0]
df = df.rename(columns={depth_name: "DEPT"})
st.write("**Data source:**", source)

# ---------- Choose curves ----------
curves = [c for c in df.columns if c != "DEPT"]


def pick(label, guesses):
    """Select box that defaults to the first matching curve name."""
    default = 0
    for g in guesses:
        if g in curves:
            default = curves.index(g)
            break
    return st.sidebar.selectbox(label, curves, index=default)


st.sidebar.header("Curves")
gr_name = pick("Gamma ray", ["GR", "GR_1", "GAMMA"])
rhob_name = pick("Bulk density", ["RHOB", "DEN", "RHOZ"])
rt_name = pick("Resistivity (deep)", ["RT", "ILD", "LLD", "RDEEP"])

# ---------- Parameters ----------
st.sidebar.header("Parameters")
gr_clean = df[gr_name].quantile(0.05)
gr_shale = df[gr_name].quantile(0.95)
gr_min = st.sidebar.number_input("GR clean sand (GRmin)", value=float(round(gr_clean, 1)))
gr_max = st.sidebar.number_input("GR shale (GRmax)", value=float(round(gr_shale, 1)))
rho_ma = st.sidebar.number_input("Matrix density (g/cc)", value=2.65)
rho_fl = st.sidebar.number_input("Fluid density (g/cc)", value=1.0)
rw = st.sidebar.number_input("Rw (ohm.m)", value=0.05, format="%.3f")
a = st.sidebar.number_input("a", value=1.0)
m = st.sidebar.number_input("m", value=2.0)
n = st.sidebar.number_input("n", value=2.0)

st.sidebar.header("Net pay cutoffs")
vsh_cut = st.sidebar.slider("Vsh below", 0.0, 1.0, 0.4)
phi_cut = st.sidebar.slider("Porosity above", 0.0, 0.4, 0.10)
sw_cut = st.sidebar.slider("Sw below", 0.0, 1.0, 0.6)

# ---------- Calculations ----------
if gr_max == gr_min:
    st.error("GRmax and GRmin must be different.")
    st.stop()

df["VSH"] = pp.shale_volume(df[gr_name], gr_min, gr_max)
df["PHI"] = pp.density_porosity(df[rhob_name], rho_ma, rho_fl)
df["SW"] = pp.archie_sw(df[rt_name], df["PHI"], rw, a, m, n)
df["PAY"] = pp.net_pay_flag(df["VSH"], df["PHI"], df["SW"], vsh_cut, phi_cut, sw_cut)

result = pp.summarize(df)

# ---------- Summary ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Gross thickness", f"{result['gross_thickness']:.1f}")
c2.metric("Net pay", f"{result['net_pay']:.1f}")
c3.metric("Net-to-gross", f"{result['net_to_gross']:.2f}")
c4.metric("Avg Sw in pay", "n/a" if pd.isna(result["avg_sw_pay"]) else f"{result['avg_sw_pay']:.2f}")

# ---------- Log tracks ----------
fig, axes = plt.subplots(1, 5, figsize=(14, 9), sharey=True)
d = df["DEPT"]

axes[0].plot(df[gr_name], d, color="green")
axes[0].set_title("Gamma ray")
axes[1].plot(df[rt_name], d, color="red")
axes[1].set_xscale("log")
axes[1].set_title("Resistivity")
axes[2].plot(df[rhob_name], d, color="blue")
axes[2].set_title("Bulk density")
axes[3].plot(df["VSH"], d, color="brown", label="Vsh")
axes[3].plot(df["PHI"], d, color="purple", label="Porosity")
axes[3].set_title("Vsh / Porosity")
axes[3].legend(fontsize=8)
axes[4].plot(df["SW"], d, color="teal")
axes[4].set_title("Water saturation")

# Shade net pay zones on every track
for ax in axes:
    ax.grid(True, alpha=0.3)
    for i in range(len(df) - 1):
        if df["PAY"].iloc[i]:
            ax.axhspan(d.iloc[i], d.iloc[i + 1], color="gold", alpha=0.25, linewidth=0)

axes[0].set_ylabel("Depth")
axes[0].invert_yaxis()
fig.tight_layout()
st.pyplot(fig)
st.caption("Shaded gold = net pay.")

# ---------- Table and download ----------
with st.expander("Show results table"):
    st.dataframe(df)
st.download_button(
    "Download results as CSV", df.to_csv(index=False), file_name="well_log_results.csv"
)
