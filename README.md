# Well Log Dashboard

A Python and Streamlit tool that turns raw well log data (LAS files) into basic petrophysical results: shale volume, porosity, water saturation and net pay.

![Dashboard screenshot](docs/dashboard.png)

**Live demo:** https://well-log-dashboard-e359abrufwxabijgkffthb.streamlit.app



## What it does

1. Reads a LAS file with `lasio` (or uses the included sample)
2. Replaces null values (-999.25) with NaN
3. Calculates, in order:
   - **Shale volume (Vsh)** from gamma ray: `Vsh = (GR - GRmin) / (GRmax - GRmin)`
   - **Porosity (φ)** from bulk density: `φ = (ρma - ρb) / (ρma - ρf)`
   - **Water saturation (Sw)** with Archie's equation: `Sw = ((a · Rw) / (φ^m · Rt))^(1/n)`
   - **Net pay** where Vsh, φ and Sw pass user-set cutoffs
4. Plots log tracks with net pay shaded, shows summary numbers, and exports results to CSV

All parameters (GRmin/GRmax, matrix and fluid density, Rw, a, m, n, cutoffs) can be changed in the sidebar.

## Run it

```bash
git clone https://github.com/chikaeke/well-log-dashboard.git
cd well-log-dashboard
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pytest
```

## Project structure

```
app.py                  Streamlit dashboard
petrophysics.py         The calculations (one function per formula)
make_sample_data.py     Generates the synthetic sample LAS file
data/sample_well.las    Synthetic demo well (NOT real data)
tests/                  Tests: hand-calculated values, limits, edge cases
docs/dashboard.png      Screenshot
```

## About the sample data

`data/sample_well.las` is **synthetic**: made-up curves with a shale, a water sand, a hydrocarbon sand and a tight streak, plus noise. It exists so the project runs out of the box. To analyse a real well, upload your own LAS file (open datasets such as Volve and the Kansas Geological Survey publish free logs).

## How the results are checked

- Vsh, porosity and Sw are limited to the range 0 to 1
- Archie's equation is checked against a hand calculation (φ = 0.2, Rt = 20, Rw = 0.05 gives Sw = 0.25)
- Zero porosity or resistivity returns NaN instead of crashing
- LAS null values are removed before any averages

## Limitations

- Density porosity only (no neutron-density crossplot or shale correction yet)
- Linear Vsh index; Archie assumes clean, water-wet rock
- Single well, single zone

## Next steps

- [ ] Neutron-density porosity and gas crossover flag
- [ ] Shaly-sand water saturation (Simandoux)
- [ ] Multiple wells and zone tops
- [ ] Deploy on Streamlit Community Cloud

## Tech

Python, Pandas, NumPy, Matplotlib, lasio, Streamlit, pytest
