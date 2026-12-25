"""Compact M25 remote body, DRAFT: 66 x 66 mm, buttons side by side, ESP32 behind them.

Run:  python enclosure/compact.py
Built for on-site choices: swappable button fronts, body turns on the stem in 90 deg steps.
Axes as in enclosure.py: Y front(-)/back(+), Z up, body floor at z 0, body centre at x 0 / y 0.
"""

import cadquery as cq

import enclosure as e

# designed around the original 50 mm module: channel position and 3 mm wall joint
e.W, e.MNT_Y = 50.0, -25.0 + e.CH_T
e.T, e.TS, e.FUNNEL = 3.0, 1.4, 1.6
_STEM = e.mount_stem()          # before the footprint changes below

e.W, e.IN, e.FLOOR_T = 66.0, 60.0, 4.0
e.SCREW_OFF = 21.0              # lid screws, moved out so the sled passes between the bosses
W, IN, FT, C = e.W, e.IN, e.FLOOR_T, 0.2
H = 90.0                        # body
H_LID = 12.0                    # lid with joystick
bx = e._bx

JOY_Y = -10.5                   # joystick sits towards the front, connector side left or right
BX = 12.2                       # half pitch of two buttons side by side
Z1, Z2 = 19.0, 45.0             # button rows
LAYOUTS = {
    "front_pair_low": [(-BX, Z1), (BX, Z1), (0, Z2)],
    "front_pair_high": [(-BX, Z2), (BX, Z2), (0, Z1)],
    "front_blank": [],          # drill on site
}
BTN_LEN = 34.0                  # 31 behind the panel plus 3 for the wires
FRONT_W = 53.0                  # front plate, flush with the front face
LIP_X = 23.6
FS_X, FS_Z = 23.0, 32.0         # the two screws in the front plate

BASE_Y = 10.0                   # body centre in stem coordinates: the body stays behind the channel's back plane
BASE_P = 12.5                   # 25 x 25 screw pattern
PORT_D = 14.0                   # cable port on the body axis, lets a USB-C plug through

SL_Y0, SL_T, SL_HW = 27.0, 2.8, 15.6
ESP_Z = 27.0
GAP = 4.0                       # sled plate to PCB component side, module can is 3.3
PIN_LEN = 17.0                  # header plus plugged-in jumper housing


def window(c=0.0):
    return bx(-FRONT_W / 2 - c, FRONT_W / 2 + c, -W, -IN / 2 + (0 if c else 0), FT - c, H + 5)


def _shell():
    return e.shell(H, skirt=False, floor=True)


def body():
    s = _shell()
    boss = bx(11.0, 27.0, -IN / 2 - 0.0, -IN / 2 + 8, H - 26, H + 1)      # front lid boss belongs to the plate
    b = s.cut(window(C)).cut(boss)
    for k in (-1, 1):
        x0, x1 = sorted((k * LIP_X, k * (IN / 2 + 0.5)))
        b = b.union(bx(x0, x1, -IN / 2, -IN / 2 + 2, FT - 0.5, H - 28))
        pts = [(k * (FS_X - 3.5), FS_Z - 4), (k * (FS_X - 3.5), FS_Z + 4), (k * (IN / 2 + .5), FS_Z + 4),
               (k * (IN / 2 + .5), FS_Z - 4 - (IN / 2 + .5 - FS_X + 3.5))]
        b = b.union(cq.Workplane("XZ", origin=(0, -IN / 2 + 8, 0)).polyline(pts).close().extrude(8))
        b = b.cut(e.y_cyl(e.INSERT_D, -IN / 2 - 1, -IN / 2 + 7, k * FS_X, FS_Z))
        # sockets for the sled feet
        x0, x1 = sorted((k * 9.5, k * (SL_HW + 2.2)))
        blk = bx(x0, x1, SL_Y0 - 2.2, IN / 2 + 0.5, FT - 0.5, FT + 5)
        x0, x1 = sorted((k * 9.0, k * (SL_HW + 0.25)))
        b = b.union(blk.cut(bx(x0, x1, SL_Y0 - 0.2, IN / 2, FT, FT + 6)))
        for j in (-1, 1):
            p = (k * BASE_P, j * BASE_P)
            b = b.cut(cq.Workplane("XY").center(*p).circle(1.7).extrude(FT + 1))
            b = b.cut(cq.Workplane("XY", origin=(0, 0, FT - 1.9)).center(*p).circle(1.7).workplane(offset=2.0).circle(3.7).loft())
    b = b.union(bx(-LIP_X, LIP_X, -IN / 2 + C, -IN / 2 + 2, FT - 0.5, FT + 2.5))     # stops the plate at the bottom
    return b.cut(cq.Workplane("XY").circle(PORT_D / 2).extrude(FT + 1))


def front(layout):
    s = _shell().intersect(window(0.0).union(bx(11.0, 26.3, -IN / 2 - 0.1, -IN / 2 + 8, H - 26, H + 1)))
    s = cq.Workplane(max(s.solids().vals(), key=lambda q: q.Volume()))
    for x, z in layout:
        s = s.cut(e.button_hole(z, "front", x))
    for k in (-1, 1):
        s = s.cut(e.y_cyl(3.4, -W, 0, k * FS_X, FS_Z))
    return s


def lid():
    """Joystick lid. Its two forks hold the top of the sled."""
    b = e.joint_bottom(e.rbox(W, H_LID, e.R)).cut(e.rbox(IN, H_LID - e.TOP_PLATE_T + 9, e.R_IN, -9))
    fork_z = -3.0
    for k in (-1, 1):
        x0, x1 = sorted((k * 9.5, k * 15.0))
        f = bx(x0, x1, SL_Y0 - 2.2, IN / 2, fork_z, H_LID - 1)
        b = b.union(f.cut(bx(-40, 40, SL_Y0 - 0.2, 40, fork_z - 1, 0.3)))
        b = b.cut(cq.Workplane("XY").center(k * 14, 17).circle(e.LED_HOLE_D / 2).extrude(H_LID + 1))
        for j in (-1, 1):
            b = b.cut(cq.Workplane("XY").center(k * 14, JOY_Y + j * 14).circle(e.SMC_SCREW_D / 2).extrude(H_LID + 1))
    b = b.cut(cq.Workplane("XY").center(0, JOY_Y).circle(e.SMC_CUTOUT_D / 2).extrude(H_LID + 1))
    return b


def sled():
    y0, y1, hw = SL_Y0, SL_Y0 + SL_T, SL_HW
    p = bx(-hw, hw, y0, y1, FT + 0.2, H).cut(bx(-9, 9, y0 - 1, y1 + 1, FT, ESP_Z - 4))
    yp = y0 - GAP
    yl = yp - e.ESP_PCB_T - 1.7
    top = ESP_Z + e.ESP_LEN
    for s in (-1, 1):
        def add(xa, xb, ya, yb, za, zb):
            a, b = sorted((s * xa, s * xb))
            return bx(a, b, ya, yb, za, zb)
        p = p.union(add(9.2, 11.8, yp, y0 + .5, ESP_Z + 3, top - 1))
        p = p.union(add(e.ESP_W / 2 + 0.3, hw, yp - e.ESP_PCB_T, y0 + .5, ESP_Z - 3, top - 1))
        p = p.union(add(7, hw, yl, y0 + .5, ESP_Z - 3, ESP_Z))
        p = p.union(add(7, 11, yl, yl + 1.5, ESP_Z - .5, ESP_Z + 1.5))
        p = p.cut(add(e.ESP_W / 2 - 0.4, hw + 1, yp - 3, y1 + 1, top - 4, top - .5))
    zc = top + 8.5
    p = p.union(bx(-7.5, 7.5, y0, y1, H - 1, zc)).union(e.y_cyl(15, y0, y1, 0, zc))
    p = p.union(e.y_cyl(15, y0 - 7, y0 + .5, 0, zc)).cut(e.y_cyl(e.BUZZER_D, y0 - 8, y0, 0, zc))
    return p.cut(e.y_cyl(8, y0 - 1, y1 + 1, 0, zc))


def stem_base():
    """Channel stem with a flat screw-on top. Body centre is BASE_Y further out than the 50 mm module centre."""
    xl, yb = e.CH_W_LIP / 2 - e.MNT_C, e.MNT_Y + e.MNT_C
    ys, ya = e.MNT_Y + e.MNT_D_SHOULDER, e.MNT_Y + e.MNT_D_APEX
    zt = -e.MNT_FLARE
    y_front = BASE_Y + 25
    s0 = e.mount_section(zt - 23, xl, yb, ys, ya - ys, 0.6, 0.8)
    s1 = e.mount_section(zt, xl, yb, y_front - e.MNT_FLARE - 2.5, 2.5, 0.6, 3.0)
    s2 = e.mount_section(0, 25, -23.0, y_front, 0.001, 6, 6)
    p = _STEM.intersect(bx(-60, 60, -60, 60, -200, zt - 5))
    for a, b in ((s0, s1), (s1, s2)):
        p = p.union(cq.Workplane(cq.Solid.makeLoft([a, b], True)))
    zi = e.MNT_Z0 + e.MNT_HOLE_END + e.MNT_HOLE_PITCH_Z
    for k in (-1, 1):       # the ramp must not close the stem's own screw holes
        p = p.cut(e.y_cyl(e.INSERT_D, yb - 1, yb + e.MNT_INSERT_DEPTH, k * e.MNT_HOLE_PITCH_X / 2, zi))
        for j in (-1, 1):
            p = p.cut(cq.Workplane("XY", origin=(k * BASE_P, BASE_Y + j * BASE_P, -7.5)).circle(e.INSERT_D / 2).extrude(9))
    p = p.cut(cq.Workplane("XY", origin=(0, BASE_Y, -60)).circle(PORT_D / 2).extrude(61))
    return p.translate((0, -BASE_Y, 0))


def dummies(layout):
    z = H + H_LID - e.TOP_PLATE_T
    joy = bx(-19, 19, JOY_Y - 19, JOY_Y + 19, z - 6, z).union(
        cq.Workplane("XY", origin=(0, JOY_Y, z - 39)).circle(e.SMC_BODY_D / 2).extrude(33)).union(
        bx(0, e.SMC_TAB_R, JOY_Y - 9, JOY_Y + 9, z - 39, z - 31))
    yp = SL_Y0 - GAP
    pcb = bx(-14, 14, yp - e.ESP_PCB_T, yp, ESP_Z, ESP_Z + e.ESP_LEN).union(bx(-9, 9, yp - .1, yp + 3.3, ESP_Z + 28, ESP_Z + e.ESP_LEN))
    for k in (-1, 1):
        x0, x1 = sorted((k * 11.4, k * 14))
        pcb = pcb.union(bx(x0, x1, yp - e.ESP_PCB_T - PIN_LEN, yp - 1, ESP_Z + 3.4, ESP_Z + 51.7))
    d = {"joystick": joy, "esp32": pcb, "cable": cq.Workplane("XY").circle(2.25).extrude(8)}
    for i, (x, zz) in enumerate(layout):
        d[f"button{i}"] = e.y_cyl(e.BTN_BODY_D, -IN / 2, -IN / 2 + BTN_LEN, x, zz).union(
            e.y_cyl(e.BTN_NUT_D, -IN / 2 + .01, -IN / 2 + e.BTN_NUT_T, x, zz))
    return d


def vol(a, b):
    return sum(q.Volume() for q in a.intersect(b).vals() if hasattr(q, "Volume"))


def main():
    parts = {"compact_body": body(), "compact_lid": lid(), "compact_sled": sled(), "compact_stem": stem_base(),
             **{f"compact_{n}": front(l) for n, l in LAYOUTS.items()}}
    turn = {"compact_lid": ((1, 0, 0), 180), "compact_sled": ((1, 0, 0), -90)}
    turn.update({f"compact_{n}": ((1, 0, 0), 90) for n in LAYOUTS})
    for n, p in parts.items():
        q = p.rotate((0, 0, 0), *turn[n]) if n in turn else p
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(p, str(e.OUT / f"{n}.step"))
        cq.exporters.export(q, str(e.OUT / f"{n}.stl"), tolerance=0.02, angularTolerance=0.1)
        print(f"{n:26s} solids {p.solids().size()} valid {p.val().isValid()} {p.val().Volume()/1000:6.1f} cm3")
    bad = False
    ch = e.channel_dummy().translate((0, -BASE_Y, 0))
    for n, l in LAYOUTS.items():
        it = {"body": parts["compact_body"], "front": parts[f"compact_{n}"], "lid": parts["compact_lid"].translate((0, 0, H)),
              "sled": parts["compact_sled"], "stem": parts["compact_stem"], "channel": ch, **dummies(l)}
        ks = list(it)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                v = vol(it[a], it[b])
                if v > 0.05:
                    bad = True
                    print("  OVERLAP", n, a, "/", b, round(v, 2))
        if l:
            asm = cq.Assembly()
            for k, p in it.items():
                asm.add(p, name=k)
            asm.export(str(e.OUT / f"assembly_compact_{n[6:]}.step"))
    d = dummies([])
    carrier = parts["compact_sled"].union(d["esp32"])
    for dz in (1, 3, 6, 15, 30, 50, 80):
        v = vol(carrier.translate((0, 0, dz)), parts["compact_body"].union(parts["compact_front_blank"]))
        top = parts["compact_lid"].translate((0, 0, H + dz)).union(d["joystick"].translate((0, 0, dz)))
        v2 = sum(vol(top, q) for q in (parts["compact_body"], parts["compact_front_blank"], carrier))
        if v > .05 or v2 > .05:
            bad = True
            print("  LIFT-OUT", dz, round(v, 2), round(v2, 2))
    print("clearance check:", "FAIL" if bad else "ok")


if __name__ == "__main__":
    main()
