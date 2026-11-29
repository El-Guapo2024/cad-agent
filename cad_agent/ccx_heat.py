"""Steady heat through an insulated solid by finite elements: Gmsh meshes it, CalculiX solves it. The second opinion
`[[wall_heat]] fea = true` asks for beside its 1-D wall model.

The solid's faces are split as the 1-D model splits them (speckinds/wall_heat.classify): an outside face is cooled
by a film (h to ambient, CalculiX *FILM), every other face (the cavity, the slots' sides, a baffle) is held at the
inside temperature (*BOUNDARY on temperature, degree of freedom 11), except an opening's sides (a slot through a
wall, a vent hole: an inside face that meets an outside one along an edge), which the gas leaving through it heats
by a film at the inside temperature (lip_h, default 10 W/m2 K): held at it, they would carry the inside
temperature out to the lip, and the outside face beside a slot would read far hotter than it is. The hottest
outside point is given twice: on the walls (farther than lip_band, default 50 mm, from an opening's side) and at
the openings' lips (within it), where the gas leaving makes a hot spot the 1-D model cannot see. The mesh is linear tetrahedra (C3D4), which
carry a linear temperature through a wall exactly, so a plain slab is exact at any mesh size; what the mesh
resolves is the spreading at edges and corners that the 1-D model leaves out. Units are mm and W: k in W/mm K is
k_w_mk / 1000 and h in W/mm2 K is h_w_m2k / 1e6.

Gmsh's surfaces are matched to the solid's faces by the centre of each surface's largest triangle, which lies on
exactly one face. The programs are found on the PATH, as $CAD_GMSH and $CAD_CCX, or in an unpacked FreeCAD
AppImage under the home folder (FreeCAD ships both). Without them the cross-check is UNCHECKED, never a guess.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# C3D4's faces as CalculiX numbers them (ccx manual, section 6.2.4: face 1 is 1-2-3, 2 is 1-4-2, 3 is 2-4-3, 4 is 3-4-1)
TET_FACES = ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))
APPIMAGE_BINS = ("freecad/squashfs-root/usr/bin", "FreeCAD/squashfs-root/usr/bin", "squashfs-root/usr/bin")


class FeaUnavailable(RuntimeError):
    """A program is missing or failed: the cross-check is UNCHECKED, with this as its reason."""


def tool(name: str) -> str | None:
    env = os.environ.get(f"CAD_{name.upper()}")
    if env and Path(env).is_file():
        return env
    found = shutil.which(name)
    if found:
        return found
    home = Path.home()
    for sub in APPIMAGE_BINS:
        p = home / sub / name
        if p.is_file() and os.access(p, os.X_OK):
            return str(p)
    return None


@dataclass
class HeatResult:
    hottest_c: float          # the hottest node on an outside face
    hottest_at: tuple         # where it is, mm
    loss_w: float             # the heat the outside faces' film carries away
    nodes: int
    elements: int
    mesh_mm: float
    lip_c: float | None = None        # the hottest outside node within lip_band of an opening's side (None: no openings)
    lip_at: tuple = ()


def solve(shape, outside_faces, t_in: float, t_amb: float, k_w_mk: float, h_w_m2k: float,
          mesh_mm: float = 20.0, timeout: float = 900.0, lip_faces=(), lip_h_w_m2k: float = 10.0,
          lip_band_mm: float = 50.0) -> HeatResult:
    """Steady conduction through `shape`, its `outside_faces` (build123d faces of it) cooled by h to t_amb, its
    `lip_faces` (an opening's sides, which meet the outside) heated by the gas leaving at t_in through lip_h, and
    every other face held at t_in."""
    gmsh, ccx = tool("gmsh"), tool("ccx")
    if not gmsh or not ccx:
        raise FeaUnavailable("needs gmsh and CalculiX (ccx): " + ", ".join(
            n for n, p in (("gmsh", gmsh), ("ccx", ccx)) if not p) + " not found")
    with tempfile.TemporaryDirectory(prefix="cad_heat_") as tmp:
        d = Path(tmp)
        from build123d import export_step
        export_step(shape, str(d / "body.step"))
        r = subprocess.run([gmsh, str(d / "body.step"), "-3", "-order", "1", "-clmax", f"{mesh_mm:g}",
                            "-clmin", f"{min(mesh_mm, 0.5):g}", "-format", "inp", "-o", str(d / "mesh.inp"),
                            "-setnumber", "Mesh.SaveAll", "1", "-setnumber", "General.Terminal", "0"],
                           capture_output=True, text=True, timeout=timeout, cwd=d)
        if r.returncode != 0 or not (d / "mesh.inp").exists():
            raise FeaUnavailable(f"gmsh could not mesh it: {(r.stderr or r.stdout).strip()[-300:]}")
        nodes, tris, tets = read_inp(d / "mesh.inp")
        if not len(tets):
            raise FeaUnavailable("gmsh made no tetrahedra")
        out_tris, in_tris, lip_tris = split_surfaces(nodes, tris, outside_faces, shape, lip_faces)
        faces = tet_face_map(tets)
        film = []
        for group, sink, h in ((out_tris, t_amb, h_w_m2k), (lip_tris, t_in, lip_h_w_m2k)):
            for tri in group:
                key = tuple(sorted(tri))
                if key not in faces:
                    raise FeaUnavailable("a surface triangle is on no tetrahedron's face")
                film.append((*faces[key], sink, h))
        fixed = sorted({int(n) for t in in_tris for n in t})
        write_deck(d / "job.inp", nodes, tets, fixed, film, t_in, k_w_mk, t_amb)
        env = dict(os.environ, OMP_NUM_THREADS=str(os.cpu_count() or 1))
        r = subprocess.run([ccx, "-i", "job"], capture_output=True, text=True, timeout=timeout, cwd=d, env=env)
        if r.returncode != 0 or not (d / "job.dat").exists():
            raise FeaUnavailable(f"CalculiX failed: {(r.stdout + r.stderr).strip()[-300:]}")
        temps = read_dat_temps(d / "job.dat")
    ids = nodes["ids"]
    xyz = nodes["xyz"]
    index = {int(i): j for j, i in enumerate(ids)}
    T = np.array([temps[int(i)] for i in ids])
    loss = 0.0
    hottest, where = t_amb, (0.0, 0.0, 0.0)
    lip_c, lip_at = None, ()
    held = set(fixed)
    lip_xyz = np.array([xyz[index[int(n)]] for n in {n for t in lip_tris for n in t}]) if lip_tris else None
    near = {}

    def near_lip(k):
        if lip_xyz is None:
            return False
        if k not in near:
            near[k] = bool(np.min(np.linalg.norm(lip_xyz - xyz[k], axis=1)) <= lip_band_mm)
        return near[k]

    for tri in out_tris:
        j = [index[int(n)] for n in tri]
        a = 0.5 * np.linalg.norm(np.cross(xyz[j[1]] - xyz[j[0]], xyz[j[2]] - xyz[j[0]]))
        loss += h_w_m2k * 1e-6 * a * (T[j].mean() - t_amb)
        # an outside face meets a held one at an opening's lip, which is at the inside temperature by assumption:
        # the hottest point is read away from it (triangles touching a held node left out)
        if not held & {int(n) for n in tri}:
            for k in j:
                if near_lip(k):
                    if lip_c is None or T[k] > lip_c:
                        lip_c, lip_at = float(T[k]), tuple(float(v) for v in xyz[k])
                elif T[k] > hottest:
                    hottest, where = float(T[k]), tuple(float(v) for v in xyz[k])
    return HeatResult(hottest, where, loss, len(ids), len(tets), mesh_mm, lip_c, lip_at)


def read_inp(path: Path):
    """Gmsh's Abaqus file: nodes {'ids', 'xyz'}, surface triangles {surface tag: [(n1, n2, n3)]}, tetrahedra [(n1..n4)]."""
    ids, xyz, tris, tets = [], [], {}, []
    mode, tag = None, None
    for line in path.read_text().splitlines():
        if line.startswith("*"):
            up = line.upper().replace(" ", "")
            if up.startswith("*NODE"):
                mode = "node"
            elif up.startswith("*ELEMENT"):
                etype = up.split("TYPE=")[1].split(",")[0]
                eset = line.split("ELSET=")[1].strip() if "ELSET=" in line else ""
                if etype in ("CPS3", "S3", "STRI3"):
                    mode, tag = "tri", eset
                    tris.setdefault(tag, [])
                elif etype == "C3D4":
                    mode = "tet"
                else:
                    mode = None
            else:
                mode = None
            continue
        if not line.strip() or mode is None:
            continue
        v = [s for s in line.replace(" ", "").split(",") if s]
        if mode == "node":
            ids.append(int(v[0]))
            xyz.append([float(v[1]), float(v[2]), float(v[3])])
        elif mode == "tri":
            tris[tag].append(tuple(int(x) for x in v[1:4]))
        elif mode == "tet":
            tets.append(tuple(int(x) for x in v[1:5]))
    return {"ids": np.array(ids), "xyz": np.array(xyz)}, tris, tets


def split_surfaces(nodes, tris: dict, outside_faces, shape, lip_faces=()):
    """The triangles on outside faces, on every other face, and on lip faces. Each Gmsh surface goes to the face its
    largest triangle's centre lies on."""
    from build123d import Vector
    index = {int(i): j for j, i in enumerate(nodes["ids"])}
    xyz = nodes["xyz"]
    faces = list(shape.faces())
    out_keys = {_face_key(f) for f in outside_faces}
    lip_keys = {_face_key(f) for f in lip_faces}
    out_tris, in_tris, lip_tris = [], [], []
    for tag, ts in tris.items():
        if not ts:
            continue
        best, area = None, -1.0
        for t in ts:
            p = [xyz[index[n]] for n in t]
            a = 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
            if a > area:
                best, area = t, a
        c = sum(xyz[index[n]] for n in best) / 3.0
        cv = Vector(*c)
        face = min(faces, key=lambda f: f.distance_to(cv))
        key = _face_key(face)
        (out_tris if key in out_keys else lip_tris if key in lip_keys else in_tris).extend(ts)
    return out_tris, in_tris, lip_tris


def _face_key(face):
    c = face.center()
    return (round(c.X, 3), round(c.Y, 3), round(c.Z, 3), round(face.area, 2))


def tet_face_map(tets):
    """sorted node triple -> (element number, 'F1'..'F4') for every tetrahedron's faces (elements numbered from 1)."""
    out = {}
    for e, t in enumerate(tets, 1):
        for k, (a, b, c) in enumerate(TET_FACES, 1):
            out[tuple(sorted((t[a], t[b], t[c])))] = (e, f"F{k}")
    return out


def write_deck(path: Path, nodes, tets, fixed, film, t_in, k_w_mk, t_amb):
    """film: (element, face, sink temperature, h W/m2 K) each."""
    lines = ["*HEADING", "cad-agent ccx_heat", "*NODE, NSET=NALL"]
    lines += [f"{int(i)}, {x:.6f}, {y:.6f}, {z:.6f}" for i, (x, y, z) in zip(nodes["ids"], nodes["xyz"])]
    lines.append("*ELEMENT, TYPE=C3D4, ELSET=EALL")
    lines += [f"{e}, {a}, {b}, {c}, {d}" for e, (a, b, c, d) in enumerate(tets, 1)]
    lines.append("*NSET, NSET=NIN")
    lines += [", ".join(str(n) for n in fixed[i:i + 16]) for i in range(0, len(fixed), 16)]
    lines += ["*MATERIAL, NAME=WALL", "*CONDUCTIVITY", f"{k_w_mk / 1000.0:.9g}",
              "*SOLID SECTION, ELSET=EALL, MATERIAL=WALL",
              "*INITIAL CONDITIONS, TYPE=TEMPERATURE", f"NALL, {t_amb:g}",
              "*STEP", "*HEAT TRANSFER, STEADY STATE", "*BOUNDARY", f"NIN, 11, 11, {t_in:g}", "*FILM"]
    lines += [f"{e}, {f}, {sink:g}, {h * 1e-6:.9g}" for e, f, sink, h in film]
    lines += ["*NODE PRINT, NSET=NALL", "NT", "*END STEP", ""]
    path.write_text("\n".join(lines))


def read_dat_temps(path: Path) -> dict:
    """node -> temperature from CalculiX's .dat (*NODE PRINT NT)."""
    out = {}
    on = False
    for line in path.read_text().splitlines():
        if "temperatures" in line:
            on = True
            continue
        if on:
            v = line.split()
            if len(v) == 2:
                try:
                    out[int(v[0])] = float(v[1])
                except ValueError:
                    pass
    return out
