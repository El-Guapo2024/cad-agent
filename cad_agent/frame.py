"""A space frame of straight members by the direct stiffness method: 3-D Euler-Bernoulli beam elements, six degrees
of freedom a node, solved with numpy. The engine under `[[frame]]` (speckinds/frame.py), with no geometry in sight.

Each element runs along one global axis (an extrusion frame's members do), so its local axes are global ones: x
along it, y and z the next two axes in turn (x -> y, z; y -> z, x; z -> x, y), which keeps them right-handed. The
element stiffness is the textbook 12 x 12 one (Przemieniecki, Theory of Matrix Structural Analysis, 1968, eq. 5.115;
the same as McGuire, Gallagher and Ziemian, Matrix Structural Analysis, 2nd ed., eq. 4.34), with Iy the second
moment that resists displacement along local z and Iz along local y. Shear deformation is left out (members here
are slender: span over depth 10 or more). Joints are rigid, so a frame held by brackets that slip or give reads
stiffer than it is; members' axes that do not meet are tied by a short, very stiff element (a rigid offset).

tests/test_frame_kind.py holds a simply supported and a cantilever member to Roark's closed forms.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

NEXT = {0: (1, 2), 1: (2, 0), 2: (0, 1)}


@dataclass
class Element:
    a: int                    # node numbers
    b: int
    axis: int                 # the global axis it runs along
    E: float                  # MPa (N/mm2)
    G: float
    A: float                  # mm2
    I: tuple                  # (I resisting displacement along local y, along local z), mm4
    J: float
    half: tuple = (10.0, 10.0)   # half its depth along local y and z, mm: the outer fibre for stress
    tag: str = ""


@dataclass
class Model:
    nodes: list = field(default_factory=list)          # (x, y, z) mm
    elements: list = field(default_factory=list)
    fixed: dict = field(default_factory=dict)          # node -> the degrees of freedom held (0-5)
    loads: dict = field(default_factory=dict)          # node -> force (Fx, Fy, Fz) N

    def node(self, p, tol: float = 1e-6) -> int:
        for i, q in enumerate(self.nodes):
            if abs(q[0] - p[0]) < tol and abs(q[1] - p[1]) < tol and abs(q[2] - p[2]) < tol:
                return i
        self.nodes.append(tuple(float(v) for v in p))
        return len(self.nodes) - 1

    def add_load(self, n: int, f):
        old = self.loads.get(n, (0.0, 0.0, 0.0))
        self.loads[n] = tuple(o + v for o, v in zip(old, f))


def local_k(e: Element, L: float) -> np.ndarray:
    E, G, A, J = e.E, e.G, e.A, e.J
    Iz, Iy = e.I                      # Iz: bending in the local x-y plane (displacement along y); Iy: along z
    k = np.zeros((12, 12))
    k[0, 0] = k[6, 6] = E * A / L
    k[0, 6] = k[6, 0] = -E * A / L
    k[3, 3] = k[9, 9] = G * J / L
    k[3, 9] = k[9, 3] = -G * J / L
    # bending in x-y (v, theta_z): dofs 1, 5, 7, 11
    a, b, c, d = 12 * E * Iz / L**3, 6 * E * Iz / L**2, 4 * E * Iz / L, 2 * E * Iz / L
    for (i, j), v in {(1, 1): a, (1, 5): b, (1, 7): -a, (1, 11): b, (5, 5): c, (5, 7): -b, (5, 11): d,
                      (7, 7): a, (7, 11): -b, (11, 11): c}.items():
        k[i, j] = k[j, i] = v
    # bending in x-z (w, theta_y): dofs 2, 4, 8, 10 (the signs of the coupling terms flip)
    a, b, c, d = 12 * E * Iy / L**3, 6 * E * Iy / L**2, 4 * E * Iy / L, 2 * E * Iy / L
    for (i, j), v in {(2, 2): a, (2, 4): -b, (2, 8): -a, (2, 10): -b, (4, 4): c, (4, 8): b, (4, 10): d,
                      (8, 8): a, (8, 10): b, (10, 10): c}.items():
        k[i, j] = k[j, i] = v
    return k


def rotation(axis: int) -> np.ndarray:
    """3 x 3: rows are the local x, y, z in global coordinates."""
    y, z = NEXT[axis]
    R = np.zeros((3, 3))
    R[0, axis] = R[1, y] = R[2, z] = 1.0
    return R


def _T(axis):
    R = rotation(axis)
    T = np.zeros((12, 12))
    for i in range(4):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
    return T


@dataclass
class Result:
    u: np.ndarray             # (nodes, 6): ux uy uz rx ry rz
    stress: list              # per element: the largest outer-fibre stress, MPa (axial + both bendings)


def solve(m: Model) -> Result:
    n = len(m.nodes)
    K = np.zeros((6 * n, 6 * n))
    for e in m.elements:
        L = float(np.linalg.norm(np.subtract(m.nodes[e.b], m.nodes[e.a])))
        T = _T(e.axis)
        kg = T.T @ local_k(e, L) @ T
        idx = list(range(6 * e.a, 6 * e.a + 6)) + list(range(6 * e.b, 6 * e.b + 6))
        K[np.ix_(idx, idx)] += kg
    F = np.zeros(6 * n)
    for node, f in m.loads.items():
        F[6 * node:6 * node + 3] += f
    held = sorted({6 * node + d for node, dofs in m.fixed.items() for d in dofs})
    free = [i for i in range(6 * n) if i not in set(held)]
    Kff = K[np.ix_(free, free)]
    # a free node with no stiffness at all (a node only on rigid offsets' ends, a rotation nothing resists) would make
    # it singular; a mechanism shows as a vanishing pivot
    u = np.zeros(6 * n)
    if free:
        # scaled by its diagonal, so a stiff rigid offset beside a slender member does not hide a real mechanism or
        # fake one
        d = np.sqrt(np.abs(np.diag(Kff)))
        if np.any(d == 0):
            raise np.linalg.LinAlgError("the frame is a mechanism: a joint has nothing holding it")
        if np.linalg.matrix_rank(Kff / np.outer(d, d), tol=1e-10) < len(free):
            raise np.linalg.LinAlgError("the frame is a mechanism: some part of it can move without bending")
        u[free] = np.linalg.solve(Kff, F[free])
    U = u.reshape(n, 6)
    stress = []
    for e in m.elements:
        L = float(np.linalg.norm(np.subtract(m.nodes[e.b], m.nodes[e.a])))
        T = _T(e.axis)
        ue = np.concatenate([u[6 * e.a:6 * e.a + 6], u[6 * e.b:6 * e.b + 6]])
        f = local_k(e, L) @ (T @ ue)
        N = max(abs(f[0]), abs(f[6]))
        Mz = max(abs(f[5]), abs(f[11]))       # bends in x-y: fibre at half-depth along y
        My = max(abs(f[4]), abs(f[10]))
        Iz, Iy = e.I
        stress.append(N / e.A + Mz * e.half[0] / Iz + My * e.half[1] / Iy)
    return Result(U, stress)
