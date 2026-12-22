"""Malformed rows in the Minor Planet Center comet file must not abort the run.

The MPC file has carried a placeholder line with no designation and ``****`` for the
perihelion year. One such row turns the whole year column into text, and skyfield's
``comet_orbit`` then fails for every comet.
"""

import io

from skyfield.api import load
from skyfield.constants import GM_SUN_Pitjeva_2005_km3_s2 as GM_SUN
from skyfield.data import mpc

from uptonight.comets import drop_malformed_comets

PLACEHOLDER = "              **** 01  1       0.00      0.00        0         0         0                  9.0  4.0\n"
COMET_A = (
    "    CJ42E00A  2028 09 13.9881  1.277133  0.934839  335.5759  172.3196   37.8720  20261222  13.5  4.0"
    "  C/1942 EA (Vaisala)                                      MPEC 2026-Y00\n"
)
COMET_B = (
    "    CJ47X01b  1947 10 27.6590  0.124937  0.999437  197.0126  338.1379  141.0109  20261222   9.0  4.0"
    "  C/1947 X1-B (Southern Comet)                             MPEC 2026-Y00\n"
)


def _load(text):
    return mpc.load_comets_dataframe(io.BytesIO(text.encode()))


def test_the_placeholder_row_is_dropped_and_real_comets_kept():
    comets = drop_malformed_comets(_load(PLACEHOLDER + COMET_A + COMET_B))

    assert list(comets["designation"]) == ["C/1942 EA (Vaisala)", "C/1947 X1-B (Southern Comet)"]


def test_every_kept_comet_gets_an_orbit():
    ts = load.timescale()
    comets = drop_malformed_comets(_load(PLACEHOLDER + COMET_A + COMET_B))

    for _, comet in comets.iterrows():
        mpc.comet_orbit(comet, ts, GM_SUN)


def test_a_clean_file_is_left_alone():
    comets = drop_malformed_comets(_load(COMET_A + COMET_B))

    assert len(comets) == 2
