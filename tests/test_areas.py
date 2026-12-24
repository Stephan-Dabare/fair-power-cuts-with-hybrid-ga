"""Check that the simulated areas follow the agreed rules."""

import pytest

from scripts.simulation.areas import make_areas


def test_there_are_60_areas_and_9_are_essential():
    areas = make_areas()
    assert list(areas.index) == list(range(1, 61))
    assert areas["essential"].sum() == 9


def test_areas_hold_70_percent_of_demand():
    areas = make_areas()
    assert areas["share"].sum() == pytest.approx(0.70)
    assert (areas["share"] > 0).all()


def test_same_seed_gives_the_same_areas():
    assert make_areas(seed=0).equals(make_areas(seed=0))
    assert not make_areas(seed=0).equals(make_areas(seed=1))


def test_changing_the_essential_number_keeps_the_sizes():
    six, nine = make_areas(essential_areas=6), make_areas()
    assert six["essential"].sum() == 6
    assert six["share"].equals(nine["share"])
