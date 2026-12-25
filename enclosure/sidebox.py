"""M25 remote, side version, DRAFT. Run: python enclosure/sidebox.py

The geometry below describes a LEFT-hand mount. main() mirrors it to the RIGHT-hand side (SIDE).

X = outward from the wheelchair (0 = back plane of the metal channel), Y = front(-)/back(+), Z = up.
z 0 is the inside floor. Two index buttons in front, one thumb button behind, all at one height.
"""
import cadquery as cq
import enclosure as e

bx = e._bx
# offsets below assume the channel sits as on a 50 mm module, whatever the module footprint is now
e.W, e.MNT_Y = 50.0, -25.0 + e.CH_T
_STEM = e.mount_stem()
SIDE = "right"                              # side of the wheelchair, seen by the person sitting in it
LX, LY, H = 84.0, 78.0, 80.0
T, TS, C = 3.0, 1.6, 0.2
FL = 4.0                                    # floor plate, sits inside the shell's drip skirt
JX = 29.5                                   # joystick and thumb button
IDX = [JX - 12.2, JX + 12.2]
BZ = 20.0                                   # button centres
BTN_LEN = 34.0
LED_X, LED_Y = 6.0, (-24, -12, 0, 12, 24)
# pocket for USB port and ESP32, hangs below the floor outside the metal channel
PX0, PX1, PY, PZ = 50.4, 79.4, 29.7, -19.0
PW, PF = 1.8, 3.0
USB = (64.9, -15.4)                         # hole 22, rim and nut 28, 30 deep
USB_D = 22.4
SW = 30.6                                   # sled
SY = 14.2
SX0, SX1 = 76.4, 79.2
ESP_Z = PZ + 1.0 + 1.5
GAP = 4.0
PIN = 17.0
STEM_SCR = [(10, -14), (10, 14), (30, -14), (30, 14)]
SHELL_SCR = [(8.5, 32), (43, 32), (76, 34.4)]
SHELL_SCR += [(x, -y) for x, y in SHELL_SCR]


def rb(x0, x1, hy, z0, z1, r):
    return bx(x0, x1, -hy, hy, z0, z1).edges("|Z").fillet(r)


def zc(d, x, y, z0, z1):
    return cq.Workplane("XY", origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)


def shell():
    s = rb(0, LX, LY / 2, -FL, H, 6).faces(">Z").edges().fillet(2.0)
    s = s.cut(rb(T, LX - T, LY / 2 - T, -FL - 1, H - T, 3))
    s = s.cut(rb(TS, LX - TS, LY / 2 - TS, -FL - 1, 0, 4.4))
    for x, y in SHELL_SCR:
        k = 1 if y > 0 else -1
        y0, y1 = sorted((k * (abs(y) - 3.4), k * (LY / 2 - 1)))
        b = bx(x - 4.3, x + 4.3, y0, y1, 0, 8.2)
        s = s.union(b)
    for x, y in SHELL_SCR:
        s = s.cut(zc(e.INSERT_D, x, y, -1, 7.2))
    for x in IDX:
        s = s.cut(e.y_cyl(e.BTN_HOLE_D, -LY, -LY / 2 + T + 1, x, BZ))
    s = s.cut(e.y_cyl(e.BTN_HOLE_D, LY / 2 - T - 1, LY, JX, BZ))
    s = s.cut(zc(e.SMC_CUTOUT_D, JX, 0, H - 9, H + 1))
    for i in (-14, 14):
        for j in (-14, 14):
            s = s.cut(zc(e.SMC_SCREW_D, JX + i, j, H - 9, H + 1))
    for y in LED_Y:
        s = s.cut(zc(e.LED_HOLE_D, LED_X, y, H - 9, H + 1)).cut(zc(e.LED_FLANGE_D, LED_X, y, H - 9, H - T + 1.2))
    for y in (SY - 8, SY + 4):                                                               # holds the sled top
        s = s.union(bx(SX0 - 2.2, SX0 - .25, y, y + 4, H - T - 5, H - T + .5))
    # buzzer in the wall towards the wheelchair, 1.2 mm skin, no holes for water
    s = s.union(e.x_cyl(15, T - .5, T + 5.5, 0, 52)).cut(e.x_cyl(e.BUZZER_D, 1.2, T + 6, 0, 52))
    return s


def floor():
    c = TS + C
    f = rb(c, LX - c, LY / 2 - c, -FL, 0, 4.2)
    f = f.union(rb(PX0 - PW, PX1 + PW, PY + PW, PZ - PF, -1, 3))
    f = f.cut(bx(PX0, PX1, -PY, PY, PZ, 1))
    f = f.intersect(rb(c, LX - c, LY / 2 - c, -60, 1, 4.2))
    f = f.cut(zc(USB_D, *USB, PZ - PF - 1, PZ + 1))
    f = f.union(bx(73.5, PX1 + .5, SY - SW / 2 - 1.6, SY - SW / 2 - .25, PZ - .5, -1))     # sled side stop
    f = f.union(bx(SX0 - GAP - 6.2, SX0 - GAP - 3.6, SY + 11.5, PY + .5, PZ - .5, PZ + 4.5))  # keeps the foot in
    for x, y in STEM_SCR:
        f = f.cut(zc(3.4, x, y, -FL - 1, 1))
        f = f.cut(cq.Workplane("XY", origin=(x, y, -1.9)).circle(1.7).workplane(offset=2.0).circle(3.5).loft())
    for x, y in SHELL_SCR:
        f = f.cut(zc(3.4, x, y, -FL - 1, 1))
    f = f.cut(zc(BAT_D + 1, BAT_X, 0, -FL - 1, 1))                              # battery goes in here, the stem closes it
    for x, y in SHELL_SCR:
        f = f.cut(zc(6.6, x, y, PZ - 9, -FL + 1.6))
    return f


def sled():
    top = H - T - .6
    p = bx(SX0, SX1, SY - SW / 2, SY + SW / 2, PZ + .3, top)
    p = p.cut(bx(SX0 - 1, SX1 + 1, SY - 9, SY + 9, ESP_Z + 57, top - 6))
    xp = SX0 - GAP
    for k in (-1, 1):
        def s(a, b, x0, x1, z0, z1):
            y0, y1 = sorted((SY + k * a, SY + k * b))
            return bx(x0, x1, y0, y1, z0, z1)
        p = p.union(s(9.2, 11.8, xp, SX0 + .5, ESP_Z + 3, ESP_Z + 52))
        p = p.union(s(14.3, SW / 2, xp - 1.6, SX0 + .5, PZ + .3, ESP_Z + 54))
        p = p.union(s(6, SW / 2, xp - 3.3, SX0 + .5, PZ + .3, ESP_Z))
        p = p.union(s(6, 10, xp - 3.3, xp - 1.8, ESP_Z - .5, ESP_Z + 1.5))
        p = p.cut(s(13.7, 17, xp - 3, SX1 + 1, ESP_Z + 50.6, ESP_Z + 54.1))
    return p


def core(z_top):
    """Plain channel profile without the 50 mm module's ramp, stem coordinates, screw holes included."""
    p = _STEM.intersect(bx(-60, 60, -60, 60, -200, -30))
    p = p.union(_STEM.intersect(bx(-60, 60, -60, 60, -75, -45)).translate((0, 0, 40)).intersect(bx(-60, 60, -60, 60, -30.01, z_top)))
    yb = e.MNT_Y + e.MNT_C
    zi = e.MNT_Z0 + e.MNT_HOLE_END + e.MNT_HOLE_PITCH_Z
    for k in (-1, 1):
        x = k * e.MNT_HOLE_PITCH_X / 2
        p = p.cut(e.y_cyl(e.INSERT_D, yb - 1, yb + e.MNT_INSERT_DEPTH, x, zi))
        p = p.cut(e.y_cyl(5.4, yb - 1, yb + e.MNT_INSERT_SINK, x, zi))
    return p


def stem():
    xl, yb = e.CH_W_LIP / 2 - e.MNT_C, e.MNT_Y + e.MNT_C
    ys, ya = e.MNT_Y + e.MNT_D_SHOULDER, e.MNT_Y + e.MNT_D_APEX
    zt = -e.MNT_FLARE
    s0 = e.mount_section(zt - 12, xl, yb, ys, ya - ys, .6, .8)
    s1 = e.mount_section(zt, xl, yb, 21 - e.MNT_FLARE - 2.5, 2.5, .6, 3)
    s2 = e.mount_section(0, 25, -23, 21, .001, 6, 6)
    p = core(zt + .01)
    for a, b in ((s0, s1), (s1, s2)):
        p = p.union(cq.Workplane(cq.Solid.makeLoft([a, b], True)))
    zi = e.MNT_Z0 + e.MNT_HOLE_END + e.MNT_HOLE_PITCH_Z
    for k in (-1, 1):
        p = p.cut(e.y_cyl(e.INSERT_D, yb - 1, yb + e.MNT_INSERT_DEPTH, k * e.MNT_HOLE_PITCH_X / 2, zi))
        p = p.cut(e.y_cyl(5.4, yb - 1, yb + e.MNT_INSERT_SINK, k * e.MNT_HOLE_PITCH_X / 2, zi))
    p = p.rotate((0, 0, 0), (0, 0, 1), -90).translate((25, 0, -FL))
    for x, y in STEM_SCR:
        p = p.cut(zc(e.INSERT_D, x, y, -FL - 7.5, 1))
    return p


# Second stem: the same box hangs beside the channel instead of on top of it.
BES_X, BES_Y, BES_H = 22.5, -27.0, 51.0     # box offset outward and forward, floor underside above the lower mount end


def stem_beside():
    """Stem with a side shelf, in box coordinates."""
    p = core(-e.MNT_FLARE - e.MNT_TOP_GAP)
    p = p.rotate((0, 0, 0), (0, 0, 1), -90).translate((25, 0, -e.MNT_Z0))      # lower end at z 0
    p = p.intersect(bx(-1, 27.6, -30, 30, -1, BES_H).union(bx(-1, BES_X - .2, -30, 30, BES_H - 1, 200)))   # flat towards the box
    lo = cq.Workplane("XY", origin=(21.75, 0, BES_H - 47)).center(0, -6).rect(1.5, 11)
    x0, x1, y0, y1 = 21.0, BES_X + 46, -52.0, -0.5
    g = lo.workplane(offset=47).center((x0 + x1) / 2 - 21.75, (y0 + y1) / 2 + 6).rect(x1 - x0, y1 - y0).loft(ruled=True)
    p = p.union(g).translate((-BES_X, -BES_Y, -FL - BES_H))
    for x, y in STEM_SCR:
        p = p.cut(zc(e.INSERT_D, x, y, -FL - 7.5, -FL + .01))
    return p


def channel_beside():
    return e.channel_dummy().rotate((0, 0, 0), (0, 0, 1), -90).translate(
        (25 - BES_X, -BES_Y, -e.MNT_Z0 - FL - BES_H))


BAT_D, BAT_X = 19.0, 16.6                   # bore for one 18650 cell in the stem
BAT_Z = 6.0                                 # bore end above the lower mount end


def stem_battery():
    zl = e.MNT_Z0 - FL
    p = stem().union(zc(24, BAT_X, 0, zl, -FL - 12).intersect(bx(21, 60, -20, 20, -200, 0)))
    return p.cut(zc(BAT_D, BAT_X, 0, zl + BAT_Z, 5))


def channel():
    return e.channel_dummy().rotate((0, 0, 0), (0, 0, 1), -90).translate((25, 0, -FL))


def dummies():
    z = H - T
    d = {"joystick": bx(JX - 19, JX + 19, -19, 19, z - 6, z).union(zc(e.SMC_BODY_D, JX, 0, z - 39, z - 6)).union(
        bx(JX, JX + e.SMC_TAB_R, -9, 9, z - 39, z - 31))}
    yi = LY / 2 - T
    for n, x in zip(("index_l", "index_r"), IDX):
        d[n] = e.y_cyl(19, -yi, -yi + BTN_LEN, x, BZ).union(e.y_cyl(22, -yi + .01, -yi + 4, x, BZ))
    d["thumb"] = e.y_cyl(19, yi - BTN_LEN, yi, JX, BZ).union(e.y_cyl(22, yi - 4, yi - .01, JX, BZ))
    d["usb"] = zc(22, *USB, PZ, PZ + 27).union(zc(28, *USB, PZ + .01, PZ + 7)).union(zc(28, *USB, PZ - PF - 3, PZ - PF - .01))
    xp = SX0 - GAP
    esp = bx(xp - 1.6, xp, SY - 14, SY + 14, ESP_Z, ESP_Z + 55)
    for k in (-1, 1):
        y0, y1 = sorted((SY + k * 11.4, SY + k * 14))
        esp = esp.union(bx(xp - 1.6 - PIN, xp - 1, y0, y1, ESP_Z + 3.4, ESP_Z + 51.6))
    d["esp"] = esp
    d["plug"] = bx(xp - 4, xp + 3.4, SY - 5, SY + 5, ESP_Z + 55, ESP_Z + 85)
    for i, y in enumerate(LED_Y):
        d[f"led{i}"] = zc(3, LED_X, y, H - T - 5, H + 2)
    d["buzzer"] = e.x_cyl(12, 1.3, 9.5, 0, 52)
    return d


def vol(a, b):
    return sum(q.Volume() for q in a.intersect(b).vals() if hasattr(q, "Volume"))


def sided(d):
    return {k: v.mirror("XZ") for k, v in d.items()} if SIDE == "right" else d


def check(it, suffix):
    ks, bad = list(it), False
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            v = vol(it[a], it[b])
            if v > .05:
                bad = True
                print("  OVERLAP", suffix, a, "/", b, round(v, 2))
    asm = cq.Assembly()
    for k, p in it.items():
        asm.add(p, name=k)
    asm.export(str(e.OUT / f"assembly_side{suffix}.step"))
    return bad


def main():
    P = sided({"shell": shell(), "floor": floor(), "sled": sled(), "stem": stem(), "stem_battery": stem_battery(), "stem_beside": stem_beside()})
    D = sided(dummies())
    ax = {"shell": ((1, 0, 0), 180), "floor": ((1, 0, 0), 180), "sled": ((0, 1, 0), 90)}
    for n, p in P.items():
        q = p.rotate((0, 0, 0), *ax[n]) if n in ax else p
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(p, str(e.OUT / f"side_{n}.step"))
        cq.exporters.export(q, str(e.OUT / f"side_{n}.stl"), tolerance=.02, angularTolerance=.1)
        print(n, "solids", p.solids().size(), "valid", p.val().isValid(), round(p.val().Volume() / 1000, 1), "cm3")
    bad = False
    variants = {"": (("stem_beside", "stem_battery"), sided({"c": channel()})["c"]),
                "_battery": (("stem_beside", "stem"), sided({"c": channel()})["c"]),
                "_beside": (("stem", "stem_battery"), sided({"c": channel_beside()})["c"])}
    for suffix, (skip, ch) in variants.items():
        it = {**{k: v for k, v in P.items() if k not in skip}, "channel": ch, **D}
        bad |= check(it, suffix)
    low = [P["floor"], P["sled"], D["esp"], D["usb"], D["plug"]]
    up = [P["shell"]] + [v for k, v in D.items() if k not in ("esp", "usb", "plug")]
    for dz in (2, 8, 20, 40, 60, 90):
        v = sum(vol(a.translate((0, 0, -dz)), b) for a in low for b in up)
        if v > .05:
            bad = True
            print("  OPENING", dz, round(v, 2))
    print("clearance check:", "FAIL" if bad else "ok")


if __name__ == "__main__":
    main()
