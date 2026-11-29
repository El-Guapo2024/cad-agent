"""[[profile]]: a board ridden through a conveyor oven's zones at a belt speed, and the temperature curve it gets
(the reflow profile), held to the solder paste's limits. A lumped board on the real zone layout.

    [[profile]]
    board = "board_oven"          # the board body: its mass (bodies.py, or volume x density) and footprint
    heaters = "oven_heaters"      # the heater body: its solids, grouped by where they sit along `axis`, are the zones
    chamber = "oven_chamber"      # the hot box: its extent along `axis` is where the zones begin and end
    axis = "x"                    # optional, default x: the way the belt carries the board
    speed_mm_s = 6.0              # the belt speed
    zones_c = [170, 205, 255]     # one per zone in order along +axis: the temperature a board parked there settles to
    h_w_m2k = 25                  # heat transfer to the board per side in the zones (radiation linearised + convection)
    h_source = "..."              # where h comes from; required
    sides = 2                     # optional, default 2: heated from above and below
    cp_j_kgk = 1100               # the board's specific heat
    cp_source = "..."             # required
    ambient_c = 25                # optional, default 25
    cool_h_w_m2k = 10             # optional, default 10 (still air): per side after the exit; a fan raises it
    # the paste's limits (any of them), and where they come from:
    ramp_max_c_s = 3.0            # the steepest heating, over ramp_window_s (default 10 s)
    soak_c = [150, 200]           # the soak band ...
    soak_s = [60, 120]            # ... and the time the board spends in it before it melts
    liquidus_c = 217
    tal_s = [30, 90]              # time above liquidus
    peak_c = [235, 250]
    cool_max_c_s = 6.0            # the steepest cooling, over the same window
    limits_source = "..."         # required with any limit

How. The board is one temperature (a 1.6 mm board's Biot number is far under 0.1). Its thermal mass per square
metre is its mass over its footprint across `axis` (copper and parts included when the body's mass declares
them). A zone spans the heaters grouped in it, out to midway to the next zone; the first starts at the chamber's
entry face and the last ends at its exit face. At every step the board's footprint is split over the zones and the
air outside by length, and

    m'' cp dT/dt = sides * sum(fraction_i * h_i * (T_i - T))

is stepped exactly (an exponential over each step, stable at any step). Outside the chamber before it the board
sees ambient at h 10, after it ambient at cool_h. Rows: each limit given, then the band of belt speeds (1 to 30
mm/s) at which all of them hold, so a failing speed says which way to go.

What this is not. zones_c is the temperature a board settles to, not the controller's set point: an IR oven's
emitters run far hotter. Calibrate both it and h on the heat-test rig: park a thermocoupled board in the zone and
the curve's end is zones_c, its time constant m'' cp / (sides h). No shadowing by tall parts, no edge-to-centre
difference across the board, no heat carried by the belt. Every row says "lumped board model".
"""
from __future__ import annotations

import math

from ..registry import spec_kind
from .kit import Unusable as _Unusable, get_body as _body, row as _row

KEYS = ("board", "heaters", "chamber", "axis", "speed_mm_s", "zones_c", "h_w_m2k", "h_source", "sides", "cp_j_kgk",
        "cp_source", "ambient_c", "cool_h_w_m2k", "ramp_max_c_s", "ramp_window_s", "soak_c", "soak_s", "liquidus_c",
        "tal_s", "peak_c", "cool_max_c_s", "limits_source", "dt_s")
LIMITS = ("ramp_max_c_s", "soak_c", "soak_s", "liquidus_c", "tal_s", "peak_c", "cool_max_c_s")
MODEL = "lumped board model"
AXES = {"x": 0, "y": 1, "z": 2}
STILL_H = 10.0
SCAN = [1.0 + 0.25 * i for i in range(117)]          # 1 to 30 mm/s


@spec_kind("profile", order=86)
def profile(entry: dict, ctx):
    """The reflow profile a board gets riding through the oven's zones, against the paste's limits."""
    unknown = sorted(set(entry) - set(KEYS))
    if unknown:
        raise _Unusable(f"[[profile]] does not take {', '.join(unknown)} (keys: {', '.join(KEYS)})")
    for k in ("board", "heaters", "chamber"):
        if not isinstance(entry.get(k), str):
            raise _Unusable(f"[[profile]] needs `{k}`, a body name")
    for k in ("h_source", "cp_source"):
        if not isinstance(entry.get(k), str) or not entry[k].strip():
            raise _Unusable(f"[[profile]] needs `{k}`: where the number comes from")
    if any(k in entry for k in LIMITS) and not (isinstance(entry.get("limits_source"), str)
                                                and entry["limits_source"].strip()):
        raise _Unusable("[[profile]] needs `limits_source` with its limits: the paste's datasheet")
    axis = entry.get("axis", "x")
    if axis not in AXES:
        raise _Unusable("axis must be x, y or z")
    i = AXES[axis]
    speed = _num(entry, "speed_mm_s", least=1e-3)
    h = _num(entry, "h_w_m2k", least=1e-3)
    cool_h = _num(entry, "cool_h_w_m2k", least=1e-3, default=STILL_H)
    sides = _num(entry, "sides", least=1, default=2.0)
    cp = _num(entry, "cp_j_kgk", least=1.0)
    amb = _num(entry, "ambient_c", default=25.0)
    dt = _num(entry, "dt_s", least=0.01, default=0.5)
    window = _num(entry, "ramp_window_s", least=dt, default=10.0)
    temps = entry.get("zones_c")
    if not isinstance(temps, list) or not temps or not all(_isnum(t) for t in temps):
        raise _Unusable("zones_c must be a list of temperatures, one per zone")
    limits = _limits(entry)

    board = _body(ctx.parts, entry["board"])
    bb = board.bounding_box()
    size = (bb.size.X, bb.size.Y, bb.size.Z)
    length = size[i]
    across = [size[j] for j in range(3) if j != i]
    footprint_m2 = max(across) * length * 1e-6           # the board lies flat: its two larger sides
    if i == 2:
        raise _Unusable("a board carried along z is not a conveyor")
    info = ctx.bodies.get(entry["board"])
    mass_g, mass_src = (info.mass_g, info.mass_source) if info is not None and info.mass_g else (None, None)
    if mass_g is None:
        from .. import materials
        mat = info.material if info is not None else None
        rho = materials.prop(mat, "density_g_cm3") if mat else None
        if rho is None:
            yield _row(entry["board"], "profile", "UNCHECKED", "the board's mass is unknown (no mass, no material "
                       "with a density)", MODEL)
            return
        mass_g, mass_src = board.volume / 1000.0 * rho.value, f"volume x density of {mat}"
    m_area = mass_g / 1000.0 / footprint_m2               # kg/m2

    zones = _zones(_body(ctx.parts, entry["heaters"]), i)
    if len(zones) != len(temps):
        raise _Unusable(f"{entry['heaters']} has {len(zones)} zones along {axis} "
                        f"({', '.join(f'{a:.0f}-{b:.0f}' for a, b in zones)}) and zones_c gives {len(temps)}")
    cb = _body(ctx.parts, entry["chamber"]).bounding_box()
    c0, c1 = (cb.min.X, cb.min.Y, cb.min.Z)[i], (cb.max.X, cb.max.Y, cb.max.Z)[i]
    bands = _bands(zones, c0, c1, [float(t) for t in temps], h)
    oven = Oven(bands, c0, c1, amb, cool_h, sides, m_area, cp, length)

    curve = oven.ride(speed, dt)
    got = measure(curve, limits, window)
    basis = (f"{speed:g} mm/s; zones {', '.join(f'{a:.0f}-{b:.0f}' for a, b, _, _ in bands)} at "
             f"{', '.join(f'{float(t):g}' for t in temps)} C; board {m_area:.2f} kg/m2 ({mass_g:.0f} g, {mass_src}) x "
             f"cp {cp:g} ({entry['cp_source']}), h {h:g} per side x {sides:g} ({entry['h_source']}); {MODEL}")
    src = entry.get("limits_source", "")
    for name, (state, measured, limit) in got.items():
        yield _row(entry["board"], "profile", state, f"{measured} ({basis})", f"{limit} ({src}), {MODEL}")
    if not got:
        yield _row(entry["board"], "profile", "PASS", f"peak {max(T for _, _, T in curve):.0f} C ({basis})",
                   f"no limits given, {MODEL}")
        return
    ok = [s for s in SCAN if all(v[0] == "PASS" for v in measure(oven.ride(s, max(dt, 1.0)), limits, window).values())]
    if ok:
        runs = _runs(ok)
        yield _row(entry["board"], "profile", "PASS" if any(a <= speed <= b for a, b in runs) else "FAIL",
                   f"every limit holds at {', '.join(f'{a:g}-{b:g}' for a, b in runs)} mm/s; set {speed:g}",
                   f"the belt speed within that band, {MODEL}")
    else:
        hint = _hint(oven, limits, window)
        yield _row(entry["board"], "profile", "FAIL", f"no belt speed from 1 to 30 mm/s meets every limit with these "
                   f"zone temperatures ({hint})", f"some speed that meets them, {MODEL}")


class Oven:
    """The oven as the board sees it along the belt: bands (start, end, temperature, h) between the chamber's faces."""

    def __init__(self, bands, c0, c1, amb, cool_h, sides, m_area, cp, length):
        self.bands, self.c0, self.c1, self.amb = bands, c0, c1, amb
        self.cool_h, self.sides, self.m_area, self.cp, self.length = cool_h, sides, m_area, cp, length

    def _env(self, s):
        """(sum f h, sum f h T) over the board's footprint with its centre at s."""
        a, b = s - self.length / 2, s + self.length / 2
        segs = [(-math.inf, self.c0, self.amb, STILL_H)] + list(self.bands) + [(self.c1, math.inf, self.amb, self.cool_h)]
        fh = fht = 0.0
        for lo, hi, T, h in segs:
            f = max(0.0, min(b, hi) - max(a, lo)) / self.length
            fh += f * h
            fht += f * h * T
        return fh, fht

    def ride(self, speed, dt):
        """[(t s, centre mm, T C)] from the board wholly before the entry until it has cooled outside."""
        s = self.c0 - self.length / 2 - 5.0
        t, T = 0.0, self.amb
        out = [(t, s, T)]
        rate = self.sides / (self.m_area * self.cp)
        exit_s = self.c1 + self.length / 2
        while True:
            fh, fht = self._env(s + speed * dt / 2)
            k = rate * fh
            target = fht / fh
            T = target + (T - target) * math.exp(-k * dt)
            s += speed * dt
            t += dt
            out.append((t, s, T))
            if s > exit_s and (T < 100.0 or T < self.amb + 5.0):
                return out
            if t > 7200.0:
                return out


def measure(curve, limits: dict, window: float) -> dict:
    """name -> (state, measured, limit) for each limit given."""
    ts = [c[0] for c in curve]
    Ts = [c[2] for c in curve]
    dt = ts[1] - ts[0]
    n = max(1, int(round(window / dt)))
    ipk = max(range(len(Ts)), key=Ts.__getitem__)
    peak = Ts[ipk]
    out = {}
    if "ramp_max_c_s" in limits:
        r = max(((Ts[j + n] - Ts[j]) / (n * dt) for j in range(0, max(1, ipk - n + 1))), default=0.0)
        out["ramp"] = (_st(r <= limits["ramp_max_c_s"]), f"heats {r:.2f} C/s at the steepest (over {window:g} s)",
                       f"<= {limits['ramp_max_c_s']:g} C/s")
    liq = limits.get("liquidus_c")
    if "soak_s" in limits or "soak_c" in limits:
        lo, hi = limits.get("soak_c", (150.0, 200.0))
        end = next((j for j, T in enumerate(Ts) if liq is not None and T >= liq), ipk)
        soak = sum(dt for T in Ts[:end] if lo <= T <= hi)
        if "soak_s" in limits:
            a, b = limits["soak_s"]
            out["soak"] = (_st(a <= soak <= b), f"{soak:.0f} s between {lo:g} and {hi:g} C before melting",
                           f"{a:g}-{b:g} s")
    if "tal_s" in limits:
        if liq is None:
            raise _Unusable("tal_s needs liquidus_c")
        tal = sum(dt for T in Ts if T >= liq)
        a, b = limits["tal_s"]
        out["tal"] = (_st(a <= tal <= b), f"{tal:.0f} s above {liq:g} C", f"{a:g}-{b:g} s")
    if "peak_c" in limits:
        a, b = limits["peak_c"]
        out["peak"] = (_st(a <= peak <= b), f"peaks at {peak:.1f} C", f"{a:g}-{b:g} C")
    if "cool_max_c_s" in limits:
        c = max(((Ts[j] - Ts[j + n]) / (n * dt) for j in range(ipk, len(Ts) - n)), default=0.0)
        out["cool"] = (_st(c <= limits["cool_max_c_s"]), f"cools {c:.2f} C/s at the steepest (over {window:g} s)",
                       f"<= {limits['cool_max_c_s']:g} C/s")
    return out


def _zones(heaters, i):
    """(start, end) along axis i of each group of the heater body's solids that overlap along it, in order."""
    spans = []
    for s in heaters.solids():
        b = s.bounding_box()
        spans.append(((b.min.X, b.min.Y, b.min.Z)[i], (b.max.X, b.max.Y, b.max.Z)[i]))
    spans.sort()
    out = []
    for a, b in spans:
        if out and a <= out[-1][1] + 1e-6:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _bands(zones, c0, c1, temps, h):
    """(start, end, T, h): each zone out to midway to its neighbours, the ends at the chamber's faces."""
    edges = [c0] + [(zones[k][1] + zones[k + 1][0]) / 2 for k in range(len(zones) - 1)] + [c1]
    return [(edges[k], edges[k + 1], temps[k], h) for k in range(len(zones))]


def _hint(oven, limits, window):
    """What goes wrong at the slowest and the fastest speed, for a FAIL that no speed fixes."""
    slow = [k for k, v in measure(oven.ride(SCAN[0], 1.0), limits, window).items() if v[0] == "FAIL"]
    fast = [k for k, v in measure(oven.ride(SCAN[-1], 1.0), limits, window).items() if v[0] == "FAIL"]
    return f"at {SCAN[0]:g} mm/s {', '.join(slow) or 'nothing'} fails; at {SCAN[-1]:g} mm/s {', '.join(fast) or 'nothing'}"


def _runs(xs):
    out = []
    for x in xs:
        if out and abs(x - out[-1][1] - 0.25) < 1e-9:
            out[-1] = (out[-1][0], x)
        else:
            out.append((x, x))
    return out


def _limits(entry):
    out = {}
    for k in ("ramp_max_c_s", "liquidus_c", "cool_max_c_s"):
        if k in entry:
            out[k] = _num(entry, k)
    for k in ("soak_c", "soak_s", "tal_s", "peak_c"):
        if k in entry:
            v = entry[k]
            if not (isinstance(v, list) and len(v) == 2 and all(_isnum(x) for x in v) and v[0] <= v[1]):
                raise _Unusable(f"{k} must be [low, high]")
            out[k] = (float(v[0]), float(v[1]))
    return out


def _st(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def _isnum(v) -> bool:
    return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v)


def _num(entry: dict, key: str, least: float | None = None, default=...):
    if key not in entry:
        if default is not ...:
            return default
        raise _Unusable(f"[[profile]] is missing `{key}`")
    v = entry[key]
    if not _isnum(v):
        raise _Unusable(f"{key} must be a number, got {v!r}")
    if least is not None and v < least:
        raise _Unusable(f"{key} must be at least {least:g}, got {v:g}")
    return float(v)
