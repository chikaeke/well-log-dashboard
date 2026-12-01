"""Generate SYNTHETIC well log data (data/sample_well.las) for demo and testing.

This is made-up data, not a real well. Run: python make_sample_data.py
"""

import lasio
import numpy as np

rng = np.random.default_rng(42)  # fixed seed so the output is repeatable

depth = np.arange(1000.0, 1200.0, 0.5)  # metres
n = len(depth)

gr = np.zeros(n)
rhob = np.zeros(n)
nphi = np.zeros(n)
rt = np.zeros(n)

# Zones from top to bottom: shale, water sand, hydrocarbon sand, shale, tight streak, water sand
for i, d in enumerate(depth):
    if d < 1040:
        gr[i], rhob[i], nphi[i], rt[i] = 110, 2.55, 0.35, 2.0
    elif d < 1080:
        gr[i], rhob[i], nphi[i], rt[i] = 40, 2.30, 0.22, 1.5
    elif d < 1120:
        gr[i], rhob[i], nphi[i], rt[i] = 35, 2.25, 0.20, 40.0
    elif d < 1150:
        gr[i], rhob[i], nphi[i], rt[i] = 115, 2.58, 0.38, 2.5
    elif d < 1165:
        gr[i], rhob[i], nphi[i], rt[i] = 50, 2.55, 0.08, 20.0
    else:
        gr[i], rhob[i], nphi[i], rt[i] = 45, 2.32, 0.21, 1.8

# Add noise so it looks like real data
gr = gr + rng.normal(0, 4, n)
rhob = rhob + rng.normal(0, 0.02, n)
nphi = nphi + rng.normal(0, 0.01, n)
rt = rt * np.exp(rng.normal(0, 0.1, n))

las = lasio.LASFile()
las.well["WELL"].value = "SYNTHETIC-1"
las.well["COMP"].value = "Demo data (not a real well)"
las.append_curve("DEPT", depth, unit="m", descr="Depth")
las.append_curve("GR", gr, unit="gAPI", descr="Gamma ray")
las.append_curve("RHOB", rhob, unit="g/cc", descr="Bulk density")
las.append_curve("NPHI", nphi, unit="v/v", descr="Neutron porosity")
las.append_curve("RT", rt, unit="ohm.m", descr="True resistivity")

las.write("data/sample_well.las", version=2.0)
print("Wrote data/sample_well.las with", n, "rows")
