"""[[profile]], [[wall_heat]] fea = true, and [[frame]] (smt_line oven verifiers, 2026-11-29).

Each is held to something worked out by hand: a lumped board's time constant, a slab's 1-D heat flow, and Roark's
closed forms for a simply supported and a cantilever beam.
"""
import math
from types import SimpleNamespace

import numpy as np
import pytest
from build123d import Box, Compound, Pos

from cad_agent import ccx_heat, frame as fr
from cad_agent.parts import extrusion_blank
from cad_agent.speckinds.frame import frame, SECTIONS
from cad_agent.speckinds.kit import Unusable
from cad_agent.speckinds.profile import Oven, measure, profile
from cad_agent.speckinds.wall_heat import wall_heat


def _ctx(parts, bodies=None):
    return SimpleNamespace(parts=parts, bodies=bodies or {})


# --- profile -----------------------------------------------------------------------------------------------------

def test_board_in_one_long_zone_follows_its_time_constant():
    # 3 kg/m2 x 1000 J/kg K / (2 sides x 30) = 50 s; after 50 s in a 225 C rise it is 63.2 % of the way
    oven = Oven([(0.0, 1e6, 250.0, 30.0)], 0.0, 1e6, 25.0, 10.0, 2, 3.0, 1000.0, 1.0)
    curve = oven.ride(1.0, 0.5)
    T50 = next(T for t, s, T in curve if abs(t - 50.0) < 1e-9)
    # the board enters over its first 5.5 mm (5.5 s at 1 mm/s); then it is in the zone
    assert T50 == pytest.approx(250 - 225 * math.exp(-(50 - 5.5) / 50), abs=0.6)


def test_profile_limits_and_speed_band():
    heaters = sum((Pos(x, 0, 30) * Box(60, 200, 10) for x in (300, 500, 700)), start=Box(1, 1, 1).moved(Pos(-1e4, 0, 0)))
    heaters = Pos(300, 0, 30) * Box(60, 200, 10) + Pos(500, 0, 30) * Box(60, 200, 10) + Pos(700, 0, 30) * Box(60, 200, 10)
    chamber = Pos(500, 0, 0) * Box(800, 300, 200) - Pos(500, 0, 0) * Box(720, 260, 160)
    board = Pos(0, 0, 0.8) * Box(150, 140, 1.6)
    parts = {"board": board, "heaters": heaters, "chamber": chamber}
    bodies = {"board": SimpleNamespace(mass_g=62.2, mass_source="test", material="fr4")}
    entry = {"board": "board", "heaters": "heaters", "chamber": "chamber", "speed_mm_s": 4.0,
             "zones_c": [230, 190, 280], "h_w_m2k": 25, "h_source": "t", "cp_j_kgk": 1100, "cp_source": "t",
             "cool_h_w_m2k": 25, "peak_c": [235, 250], "liquidus_c": 217, "tal_s": [30, 90], "limits_source": "t"}
    rows = list(profile(entry, _ctx(parts, bodies)))
    assert {r.state for r in rows} == {"PASS"}
    assert "mm/s; set 4" in rows[-1].measured
    cold = list(profile(dict(entry, zones_c=[150, 150, 180]), _ctx(parts, bodies)))
    assert cold[-1].state == "FAIL" and "no belt speed" in cold[-1].measured


def test_profile_needs_one_temperature_per_zone_and_sources():
    parts = {"b": Box(150, 140, 1.6), "h": Box(60, 200, 10), "c": Box(800, 300, 200)}
    base = {"board": "b", "heaters": "h", "chamber": "c", "speed_mm_s": 4, "zones_c": [200, 250], "h_w_m2k": 25,
            "h_source": "t", "cp_j_kgk": 1100, "cp_source": "t"}
    with pytest.raises(Unusable):
        list(profile(base, _ctx(parts, {"b": SimpleNamespace(mass_g=60, mass_source="t", material="fr4")})))
    with pytest.raises(Unusable):
        list(profile(dict(base, zones_c=[200], peak_c=[235, 250]), _ctx(parts)))     # a limit without its source


def test_ramp_and_cooling_are_measured_over_the_window():
    curve = [(t, 0.0, 25.0 + 2.0 * t if t <= 100 else 225.0 - 4.0 * (t - 100)) for t in np.arange(0, 150, 0.5)]
    got = measure(curve, {"ramp_max_c_s": 3.0, "cool_max_c_s": 3.0}, 10.0)
    assert got["ramp"][0] == "PASS" and "2.00 C/s" in got["ramp"][1]
    assert got["cool"][0] == "FAIL" and "4.00 C/s" in got["cool"][1]


# --- wall_heat fea -----------------------------------------------------------------------------------------------

needs_fea = pytest.mark.skipif(not (ccx_heat.tool("gmsh") and ccx_heat.tool("ccx")), reason="needs gmsh and ccx")


@needs_fea
def test_fea_of_a_closed_cube_is_below_the_1d_model_and_near_the_shape_factor():
    box = Box(340, 340, 340) - Box(260, 260, 260)
    rows = list(wall_heat({"bodies": ["box"], "inside_c": 250, "k_w_mk": 0.08, "k_source": "t", "h_w_m2k": 10,
                           "fea": True, "fea_mesh_mm": 15, "power_w": 1000, "max_surface_c": 70}, _ctx({"box": box})))
    fea = [r for r in rows if r.measured.startswith("FEA")][0]
    assert fea.state == "PASS"
    loss = float(fea.measured.split("loses ")[1].split(" W")[0])
    hot = float(fea.measured.split("hottest outside wall ")[1].split(" C")[0])
    assert 175 <= loss <= 215            # shape-factor method about 200 W; the 1-D model 260 W
    assert hot == pytest.approx(62.5, abs=0.5)     # mid-face is a slab: 25 + 375 / 10


def test_fea_without_the_programs_is_unchecked(monkeypatch):
    monkeypatch.setattr(ccx_heat, "tool", lambda name: None)
    rows = list(wall_heat({"bodies": ["box"], "inside_c": 250, "k_w_mk": 0.08, "k_source": "t", "fea": True},
                          _ctx({"box": Box(340, 340, 340) - Box(260, 260, 260)})))
    assert rows[-1].state == "UNCHECKED" and "not found" in rows[-1].measured


# --- frame -------------------------------------------------------------------------------------------------------

def test_frame_engine_matches_roark_for_a_simple_and_a_cantilever_beam():
    E, I, L, P = 70000.0, 6938.5, 800.0, 100.0
    for support, coef in (("simple", 1 / 48), ("cantilever", 1 / 3)):
        m = fr.Model()
        n = 16
        ids = [m.node((L * k / n, 0, 0)) for k in range(n + 1)]
        for a, b in zip(ids, ids[1:]):
            m.elements.append(fr.Element(a, b, 0, E, E / 2.7, 167.794, (I, I), 2 * I))
        if support == "simple":
            m.fixed[ids[0]] = (0, 1, 2, 3)
            m.fixed[ids[-1]] = (1, 2)
            at = ids[n // 2]
        else:
            m.fixed[ids[0]] = (0, 1, 2, 3, 4, 5)
            at = ids[-1]
        m.add_load(at, (0, 0, -P))
        r = fr.solve(m)
        assert -r.u[at, 2] == pytest.approx(coef * P * L**3 / (E * I), rel=1e-6)


def test_frame_kind_rail_on_two_posts():
    # a 2020 rail 800 long on two 2020 posts 200 tall standing on the bench, a 10 kg box on its middle
    rail = Pos(400, 0, 210) * extrusion_blank("2020", 800, "x")
    posts = [Pos(x, 0, 100) * extrusion_blank("2020", 200, "z") for x in (10, 790)]
    body = Compound(children=[rail, *posts])
    load = Pos(400, 0, 230) * Box(100, 20, 20)
    ctx = _ctx({"frame": body, "load": load},
               {"frame": SimpleNamespace(material="aluminium"), "load": SimpleNamespace(mass_g=10000.0)})
    rows = list(frame({"body": "frame", "loads": ["load"], "self_weight": False, "max_um": 5000}, ctx))
    um = float(rows[0].measured.split("moves ")[1].split(" um")[0])
    # between a fixed-fixed and a simply supported span of 780 (the posts' axes) under 98 N: short posts bolted down
    # hold the rail's ends nearly fixed, and the load spread over 100 mm takes a few percent off the point load's
    simple = 98.0665 * 780**3 / (48 * 70000 * 6938.5) * 1000
    fixed = simple / 4
    assert 0.9 * fixed < um < 1.3 * fixed
    assert rows[0].state == "PASS"


def test_frame_rejects_a_member_that_is_not_an_extrusion():
    body = Compound(children=[Pos(0, 0, 10) * Box(300, 50, 20), Pos(0, 0, 30) * extrusion_blank("2020", 300, "x")])
    rows = list(frame({"body": "f", "max_um": 100, "material": "aluminium"}, _ctx({"f": body})))
    assert rows[0].state == "UNCHECKED" and "not an extrusion" in rows[0].measured


def test_frame_sections_are_the_catalogs():
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1] / "cad_agent" / "library" / "catalog.toml").read_text()
    for kind, (A, I, _) in SECTIONS.items():
        assert f"{A:g} mm2" in text
        for v in set(I):
            assert f"{v:g}" in text


@needs_fea
def test_fea_reads_a_slots_lip_apart_from_the_walls():
    # a tunnel: a slot through both end walls; the walls mid-face are a slab, the slot's lips run hotter
    box = Box(400, 340, 340) - Box(320, 260, 260) - Box(402, 200, 40)
    rows = list(wall_heat({"bodies": ["box"], "inside_c": 250, "k_w_mk": 0.08, "k_source": "t", "fea": True,
                           "max_surface_c": 70, "max_lip_c": 200}, _ctx({"box": box})))
    wall = [r for r in rows if r.measured.startswith("FEA: hottest")][0]
    lip = [r for r in rows if "lips reach" in r.measured][0]
    hot_wall = float(wall.measured.split("wall ")[1].split(" C")[0])
    hot_lip = float(lip.measured.split("reach ")[1].split(" C")[0])
    assert hot_wall < 70 < hot_lip < 200
    assert wall.state == "PASS" and lip.state == "PASS"


@needs_fea
def test_fea_judges_bodies_near_the_lips_and_skips_those_passing_through():
    # the same tunnel (lips hotter than 70 C, by the test above); a plastic guide about 20 mm outside the slot's
    # mouth, a steel bracket about 40 mm off, a belt through it, and a tray far above
    box = Box(400, 340, 340) - Box(320, 260, 260) - Box(402, 200, 40)
    parts = {"box": box,
             "guide": Pos(-230, 0, -30) * Box(20, 150, 10),            # x -240..-220: 20 out from the end face
             "bracket": Pos(-245, 0, 50) * Box(30, 100, 10),           # 25 above the slot's top, 30 out
             "belt": Box(600, 180, 2),
             "tray": Pos(0, 0, 400) * Box(100, 100, 10)}
    rated = lambda t: SimpleNamespace(max_temp_c=t)
    bodies = {"guide": rated(60.0), "bracket": rated(400.0), "tray": rated(60.0)}
    entry = {"bodies": ["box"], "inside_c": 250, "k_w_mk": 0.08, "k_source": "t", "fea": True, "max_lip_c": 200,
             "through": ["belt"]}
    rows = {r.subject: r for r in wall_heat(entry, _ctx(parts, bodies)) if r.subject != "box"}
    assert rows["guide"].state == "FAIL" and "rated 60 C" in rows["guide"].measured
    assert rows["bracket"].state == "PASS"
    assert "belt" not in rows and "tray" not in rows
    with pytest.raises(Unusable):
        list(wall_heat(dict(entry, through=3), _ctx(parts, bodies)))


def test_frame_carries_a_chain_of_loads_and_takes_given_masses():
    rail = Pos(400, 0, 210) * extrusion_blank("2020", 800, "x")
    posts = [Pos(x, 0, 100) * extrusion_blank("2020", 200, "z") for x in (10, 790)]
    box = Pos(400, 0, 230) * Box(100, 20, 20)
    lid = Pos(400, 0, 245) * Box(100, 20, 10)                # on the box, not on the rail
    ctx = _ctx({"frame": Compound(children=[rail, *posts]), "box": box, "lid": lid},
               {"frame": SimpleNamespace(material="aluminium")})
    entry = {"body": "frame", "loads": ["box", "lid"], "self_weight": False, "max_um": 5000}
    rows = list(frame(entry, ctx))
    assert rows[0].state == "UNCHECKED" and "no mass" in rows[0].measured
    with pytest.raises(Unusable):
        list(frame(dict(entry, mass_g={"box": 8000, "lid": 2000}), ctx))           # no mass_source
    rows = list(frame(dict(entry, mass_g={"box": 8000, "lid": 2000}, mass_source="t"), ctx))
    assert "box (with lid) 10.0 kg" in rows[0].measured
    one = list(frame(dict(entry, loads=["box"], mass_g={"box": 10000}, mass_source="t"), ctx))
    um = lambda r: float(r[0].measured.split("moves ")[1].split(" um")[0])
    assert um(rows) == pytest.approx(um(one), rel=1e-6)
