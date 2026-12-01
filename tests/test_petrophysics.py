import numpy as np
import pandas as pd
import pytest

import petrophysics as pp


def test_shale_volume_known_values():
    gr = pd.Series([20.0, 70.0, 120.0])
    vsh = pp.shale_volume(gr, gr_min=20, gr_max=120)
    assert vsh.tolist() == [0.0, 0.5, 1.0]


def test_shale_volume_is_clipped():
    gr = pd.Series([0.0, 200.0])
    vsh = pp.shale_volume(gr, gr_min=20, gr_max=120)
    assert vsh.tolist() == [0.0, 1.0]


def test_shale_volume_equal_limits_raises():
    with pytest.raises(ValueError):
        pp.shale_volume(pd.Series([50.0]), 50, 50)


def test_density_porosity_hand_calculation():
    # (2.65 - 2.30) / (2.65 - 1.0) = 0.35 / 1.65
    phi = pp.density_porosity(pd.Series([2.30]))
    assert phi.iloc[0] == pytest.approx(0.35 / 1.65)


def test_archie_hand_calculation():
    # phi=0.2, Rt=20, Rw=0.05: Sw = sqrt(0.05 / (0.04 * 20)) = 0.25
    sw = pp.archie_sw(pd.Series([20.0]), pd.Series([0.2]), rw=0.05)
    assert sw.iloc[0] == pytest.approx(0.25)


def test_archie_zero_porosity_gives_nan():
    sw = pp.archie_sw(pd.Series([20.0]), pd.Series([0.0]), rw=0.05)
    assert np.isnan(sw.iloc[0])


def test_results_stay_between_0_and_1():
    rt = pd.Series([0.5, 5.0, 50.0])
    phi = pd.Series([0.05, 0.2, 0.3])
    sw = pp.archie_sw(rt, phi, rw=0.05)
    assert ((sw >= 0) & (sw <= 1)).all()


def test_net_pay_flag():
    vsh = pd.Series([0.1, 0.8, 0.1])
    phi = pd.Series([0.2, 0.2, 0.02])
    sw = pd.Series([0.3, 0.3, 0.3])
    assert pp.net_pay_flag(vsh, phi, sw).tolist() == [True, False, False]


def test_clean_nulls():
    df = pd.DataFrame({"GR": [50.0, -999.25]})
    assert pp.clean_nulls(df)["GR"].isna().tolist() == [False, True]
