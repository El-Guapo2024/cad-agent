"""[[wall_heat]], [[expansion]], an axis's `flexes`, and a hand-moved axis in MECHANISM (smt_line oven, 2026-11-29).

Each kind is called straight on solids with a stand-in context (the parts and what bodies.py would say of them), so
the numbers can be held against a hand calculation.
"""
from types import SimpleNamespace

import pytest
from build123d import Box, Cylinder, Pos, Rot

from cad_agent.motion import load_axes, sweep_axis
from cad_agent.speckinds.expansion import expansion
from cad_agent.speckinds.kit import Unusable
from cad_agent.speckinds.wall_heat import wall_heat


def _ctx(parts, bodies=None):
    return SimpleNamespace(parts=parts, bodies=bodies or {})


def _rows(gen):
    return list(gen)


CUBE = {"bodies": ["box"], "inside_c": 250, "k_w_mk": 0.08, "k_source": "test", "h_w_m2k": 10}


def test_wall_heat_closed_cube_matches_hand_calculation():
    # 340 cube, 40 walls: q = 225 / (0.04/0.08 + 1/10) = 375 W/m2 over 0.6936 m2 = 260 W; surface 25 + 37.5
    box = Box(340, 340, 340) - Box(260, 260, 260)
    rows = _rows(wall_heat(dict(CUBE, max_surface_c=70, power_w=1000, max_duty=0.5), _ctx({"box": box})))
    assert rows[0].state == "PASS" and "62.5 C" in rows[0].measured
    assert rows[1].state == "PASS" and "loses 260 W" in rows[1].measured and "26% of 1000 W" in rows[1].measured


def test_wall_heat_fails_thin_wall_and_low_power():
    box = Box(280, 280, 280) - Box(260, 260, 260)            # 10 mm walls
    rows = _rows(wall_heat(dict(CUBE, max_surface_c=70, power_w=500, max_duty=0.5), _ctx({"box": box})))
    assert [r.state for r in rows[:2]] == ["FAIL", "FAIL"]


def test_wall_heat_openings_radiate_and_inside_faces_seen_through_them_are_not_walls():
    # a tunnel: slots through both ends, and a thin baffle inside that shows through them
    box = Box(400, 340, 340) - Box(320, 260, 260) - Box(402, 260, 40)
    box += Box(1, 260, 100)
    plain = _rows(wall_heat(dict(CUBE), _ctx({"box": box})))
    assert "walls 40 mm at the thinnest" in plain[0].measured
    opened = _rows(wall_heat(dict(CUBE, openings_mm2=2 * 260 * 40), _ctx({"box": box})))
    assert "radiated from 20800 mm2" in opened[1].measured


def test_wall_heat_holds_touching_bodies_to_the_surface_temperature():
    box = Box(340, 340, 340) - Box(260, 260, 260)
    foot = Pos(0, 0, -175) * Box(50, 50, 10)                  # under the box, touching
    bodies = {"foot": SimpleNamespace(max_temp_c=50.0)}
    rows = _rows(wall_heat(dict(CUBE), _ctx({"box": box, "foot": foot}, bodies)))
    assert rows[-1].subject == "foot" and rows[-1].state == "FAIL"


def test_wall_heat_needs_a_conductivity_source():
    with pytest.raises(Unusable):
        _rows(wall_heat({"bodies": ["box"], "inside_c": 250, "k_w_mk": 0.08}, _ctx({"box": Box(1, 1, 1)})))


WALLS = Pos(-5, 0, 0) * Box(10, 50, 50) + Pos(105, 0, 0) * Box(10, 50, 50)
ROD = {"body": "rod", "against": ["walls"], "axis": "x", "grows": "both", "temp_c": 250, "alpha_per_c": 17.3e-6,
       "alpha_source": "test"}


@pytest.mark.parametrize("gap, state", [(0.1, "FAIL"), (1.0, "PASS")])
def test_expansion_rod_between_walls(gap, state):
    # 100 mm at 225 C over ambient grows 0.39 mm, 0.19 each way
    rod = Pos(50, 0, 0) * Rot(0, 90, 0) * Cylinder(3, 100 - 2 * gap)
    rows = _rows(expansion(ROD, _ctx({"rod": rod, "walls": WALLS})))
    assert rows[0].state == state


def test_expansion_held_at_one_end_grows_toward_the_other():
    rod = Pos(49.625, 0, 0) * Rot(0, 90, 0) * Cylinder(3, 99.15)        # 0.05 from the left wall, 0.8 from the right
    plus = _rows(expansion(dict(ROD, grows="+"), _ctx({"rod": rod, "walls": WALLS})))
    assert plus[0].state == "PASS"
    minus = _rows(expansion(dict(ROD, grows="-"), _ctx({"rod": rod, "walls": WALLS})))
    assert minus[0].state == "FAIL"


def test_flexing_body_is_not_swept_against_the_axis():
    idler = Pos(0, 0, 10) * Box(10, 10, 10)
    belt = Pos(0, 0, 0) * Box(30, 30, 10)                     # touching the idler from below
    mod = SimpleNamespace(AXES={"t": {"moves": ("idler",), "direction": (0, 0, -1), "travel": (0.0, 4.0),
                                      "flexes": ("belt",)}})
    axis = load_axes(mod)["t"]
    assert axis.flexes == ("belt",)
    hits = sweep_axis({"idler": idler, "belt": belt}, axis, {}, set())
    assert ("belt", "idler") not in hits
    axis.flexes = ()
    hits = sweep_axis({"idler": idler, "belt": belt}, axis, {}, set())
    assert hits[("belt", "idler")].overlap > 0


def test_hand_moved_axis_needs_a_description():
    from cad_agent.ruleset.mechanism import _axis
    ok = list(_axis("lid", {"manual": "lifted off by hand, located by the walls"}, {"lid": Box(1, 1, 1)}, ("lid",)))
    assert ok[0].state == "PASS"
    bad = list(_axis("lid", {"manual": "hand"}, {"lid": Box(1, 1, 1)}, ("lid",)))
    assert bad[0].state == "FAIL"
