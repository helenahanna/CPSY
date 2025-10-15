from compass import Compass
import pytest


def deg_close(a, b, tol=0.5):
    # shortest-angle difference, then check magnitude
    d = (a - b + 180) % 360 - 180
    return abs(d) <= tol


def test_magnetic_north_level():
    hdg = Compass.compute_heading(0, 0, 9.81, 50, 0, 0, decl_deg=0.0)
    assert deg_close(hdg, 0.0)

def test_magnetic_north_tilted():
    hdg = Compass.compute_heading(4.905, 0, 8.495, 50, 0, 0, decl_deg=0.0)
    assert deg_close(hdg, 0.0)

def test_random_heading_ne_level():     
    hdg = Compass.compute_heading(0, 0, 9.81, 50, 50, 0, decl_deg=0.0)
    assert deg_close(hdg, 45.0)

def test_random_heading_ne_tilted():
    hdg = Compass.compute_heading(4.905, 0, 8.495, 57.735, 50, 0, decl_deg=0.0)
    assert deg_close(hdg, 45.0)

def test_declination_correction():
    hdg = Compass.compute_heading(0, 0, 9.81, 50, 0, 0, decl_deg=10.0)
    assert deg_close(hdg, 10.0)

def test_declination_correction_tilted():
    hdg = Compass.compute_heading(4.905, 0, 8.495, 50, 0, 0, decl_deg=10.0)
    assert deg_close(hdg, 10.0)

def test_shortest_angle():
    s = Compass._shortest_angle_deg
    assert s(10, 350) == -20
    assert s(350, 10) == 20
    assert s(0, 180) == -180
    assert s(180, 0) == -180
    assert s(90, 270) == -180
    assert s(270, 90) == -180
    assert s(0, 0) == 0
    assert s(45, 45) == 0
    assert s(359, 1) == 2
    assert s(1, 359) == -2


@pytest.mark.parametrize("heading", [0.0, 360.0, 5.0, 355.0, 345.0, 15.0])
def test_is_facing_north(heading):
    assert Compass.is_facing_north(heading)

@pytest.mark.parametrize("heading", [15.01, 344.99, 90.0, 180.0, 270.0])
def test_is_not_facing_north(heading):
    assert not Compass.is_facing_north(heading)

