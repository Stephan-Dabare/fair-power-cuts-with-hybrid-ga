"""Check that the simulated areas follow the agreed rules."""

import pytest

from app.simulation.areas import make_areas


def test_there_are_60_areas_and_9_are_essential():
    areas = make_areas()
    assert list(areas.index) == list(range(1, 61))
    assert areas["essential"].sum() == 9


def test_areas_hold_70_percent_of_demand():
    areas = make_areas()
    assert areas["share"].sum() == pytest.approx(0.70)
    assert (areas["share"] > 0).all()
