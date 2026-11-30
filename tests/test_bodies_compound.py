"""A body assembly.py builds as a Compound of parts (a frame of extrusions, a bank of heaters) is described by its
members (bodies._members), and an extrusion blank weighs what its profile does, not its solid box."""
import textwrap

import pytest
from build123d import Box, export_step

from cad_agent import materials
from cad_agent import state as st
from cad_agent.parts import EXTRUSION

SLUG = "comp"

BLOCK = textwrap.dedent('''\
    """A block."""
    from build123d import Box

    MATERIAL = "aluminium"
    PROCESS = "cnc"
    PARAMS = {}


    def build():
        return Box(10, 10, 10)
''')

PLATE = BLOCK.replace('"aluminium"', '"petg"').replace("Box(10, 10, 10)", "Box(40, 30, 4)")

RAIL = textwrap.dedent('''\
    """A 2020 rail."""
    from cad_agent.parts import extrusion_blank

    MATERIAL = "aluminium"
    PROCESS = "extrusion_cut"
    PARAMS = {}


    def build():
        return extrusion_blank("2020", 500.0, "x")
''')

SENSOR = textwrap.dedent('''\
    """A sensor."""
    from build123d import Box

    SOURCE = "datasheet p.2"
    VENDOR = "Example"
    VERIFIED = True
    MASS_G = 4.5
    MASS_SOURCE = "datasheet p.2"
    MATERIAL = "fr4"
    MAX_TEMP_C = 85
    MAX_TEMP_SOURCE = "datasheet p.1"
    PARAMS = {}


    def build():
        return Box(6, 6, 2)
''')

ASSEMBLY = textwrap.dedent('''\
    from build123d import Box, Compound, Pos
    from cad_agent.state import build_part, bought_solid

    SLUG = "comp"


    def parts():
        p = lambda n: build_part(SLUG, n)[0]
        s = lambda: bought_solid(SLUG, "sensor")
        return {
            "blocks": Pos(0, 0, 50) * Compound(children=[Pos(x, 0, 0) * p("block") for x in (0, 20, 40)]),
            "sensors": Compound(children=[Pos(x, 80, 0) * s() for x in (0, 10)]),
            "mixed": Compound(children=[Pos(0, 200, 0) * p("block"), Pos(0, 230, 0) * p("plate")]),
            "loose": Compound(children=[Pos(0, 300, 0) * p("block"), Pos(0, 330, 0) * Box(5, 5, 5)]),
            "fused": Pos(0, 400, 0) * p("block") + Pos(5, 400, 0) * p("block"),
            "rail": Pos(0, 500, 0) * p("rail"),
        }
''')


@pytest.fixture()
def bodies(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "ROOT", tmp_path)
    d = st.project_dir(SLUG, create=True)
    for name, text in (("block", BLOCK), ("plate", PLATE), ("rail", RAIL)):
        (d / "parts" / f"{name}.py").write_text(text)
    (d / "bought" / "sensor.py").write_text(SENSOR)
    (d / "assembly.py").write_text(ASSEMBLY)
    return st.load_machine(SLUG).bodies


def _al_temp():
    return materials.prop("aluminium", "max_service_temp_c").value


def test_build_part_marks_the_solid_with_its_module(bodies):
    solid, _ = st.build_part(SLUG, "block")
    assert getattr(solid, st.MADE_TAG) == {"project": SLUG, "name": "block"}


def test_a_compound_of_made_parts_takes_their_material_mass_and_rating(bodies):
    b = bodies["blocks"]
    assert b.kind == "stock" and b.material == "aluminium"
    assert b.mass_g == pytest.approx(3 * bodies_mass_one(), rel=1e-6)
    assert b.max_temp_c == _al_temp()
    assert b.notes[0] == "a Compound of 3 parts: 3 x block"


def bodies_mass_one():
    from cad_agent.geom import mass_g
    return mass_g(Box(10, 10, 10), "aluminium")


def test_a_compound_of_bought_parts_sums_their_declared_masses(bodies):
    b = bodies["sensors"]
    assert (b.material, b.mass_g, b.max_temp_c) == ("fr4", 9.0, 85)
    assert b.max_temp_source == "datasheet p.1"


def test_members_of_two_materials_leave_the_material_unset_but_rate_by_the_lowest(bodies):
    b = bodies["mixed"]
    petg = materials.prop("petg", "max_service_temp_c")
    assert b.material is None and any("not all of one material" in n for n in b.notes)
    if petg is not None:
        assert b.max_temp_c == min(petg.value, _al_temp())
        assert any("lowest-rated member, plate" in n for n in b.notes)


def test_a_member_that_is_not_a_part_leaves_plain_stock(bodies):
    b = bodies["loose"]
    assert b.kind == "stock" and b.material is None and b.mass_g is None and b.max_temp_c is None


def test_a_fused_sum_is_plain_stock_as_before(bodies):
    assert bodies["fused"].material is None and bodies["fused"].max_temp_c is None


def test_an_extrusion_blank_weighs_its_profile_not_its_box(bodies):
    from cad_agent.geom import mass_g
    rail = bodies["rail"]
    box = mass_g(Box(500, 20, 20), "aluminium")
    assert rail.mass_g == pytest.approx(box * EXTRUSION["2020"]["area"] / 400.0, rel=1e-6)
    assert "extrusion blank (2020)" in rail.mass_source


def test_the_catalog_areas_are_the_ones_the_frame_kind_uses():
    from cad_agent.speckinds.frame import SECTIONS
    for kind, (area, _, _) in SECTIONS.items():
        assert EXTRUSION[kind]["area"] == area
