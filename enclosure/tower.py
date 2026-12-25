"""M25 remote, tower on top of the mount, DRAFT. Run: python enclosure/tower.py

Joystick centred, two index buttons in front, one thumb button centred behind, flat bottom.
Axes as in sidebox.py (X outward from the wheelchair, Y front(-)/back(+), Z up, z 0 inside floor), drawn for a
LEFT-hand mount and mirrored for the right-hand side. The stem sits centred, so the body turns in 90 deg steps.
"""
import cadquery as cq
import enclosure as e
import sidebox as s

bx, zc, rb, vol = s.bx, s.zc, s.rb, s.vol
LX, LY, H = 80.0, 78.0, 98.0
T, TS, C, FL = s.T, s.TS, s.C, s.FL
JX = LX / 2
IDX = [JX - 13.0, JX + 13.0]                 # 26 apart, so the nuts can be turned
BTN_D = 19.0                                 # hole, as specified; prints a touch small, file if needed
JOY_SPACE = 50.0                             # lid underside to the top of the button holes: joystick plus cables
BZ = H - T - JOY_SPACE - BTN_D / 2
LED_X, LED_Y = 12.0, (-22, -11, 0, 11, 22)
LED_D, LED_RIM_D = 5.3, 6.3                  # 5 mm LEDs
LED_CUP = 4.0                                # collar inside: holds the LED straight and takes the sealant
USB = (LX - T - 16.0, LY / 2 - T - 16.0)     # 16 from both inner walls, room to turn the nut
USB_D = 21.0
SY, SW = 17.5, 30.6                          # sled centre and width, inner back corner
SX0, SX1 = 3.2, 6.0                          # sled plate against the inner wall, pins point outward
ESP_Z, GAP, PIN = 2.5, 4.0, 17.0
ESP_L, ESP_W = 54.0, 27.0                    # 30-pin DevKit with USB-C (listing: 54 x 27 x 13), 15 pins a side
SLED_TOP = 86.0
SCR = [(8.5, -32), (JX, -32), (LX - 8.5, -32), (JX, 32), (LX - 6.6, 0)]
STEM_SCR = [(JX - 13, 0), (JX + 13, 0), (JX, -13), (JX, 13)]   # centred cross
BUZ = (12.0, 64.0)


def shell():
    p = rb(0, LX, LY / 2, -FL, H, 6).faces(">Z").edges().fillet(2.0)
    p = p.cut(rb(T, LX - T, LY / 2 - T, -FL - 1, H - T, 3)).cut(rb(TS, LX - TS, LY / 2 - TS, -FL - 1, 0, 4.4))
    for x, y in SCR:
        if y == 0:
            p = p.union(bx(x - 3.4, LX - 1, -4.3, 4.3, 0, 8.2))
            continue
        k = 1 if y > 0 else -1
        y0, y1 = sorted((k * (abs(y) - 3.4), k * (LY / 2 - 1)))
        p = p.union(bx(x - 4.3, x + 4.3, y0, y1, 0, 8.2))
    for x, y in SCR:
        p = p.cut(zc(e.INSERT_D, x, y, -1, 7.2))
    for x in IDX:
        p = p.cut(e.y_cyl(BTN_D, -LY, -LY / 2 + T + 1, x, BZ))
    p = p.cut(e.y_cyl(BTN_D, LY / 2 - T - 1, LY, JX, BZ))
    p = p.cut(zc(e.SMC_CUTOUT_D, JX, 0, H - 9, H + 1))
    for i in (-14, 14):
        for j in (-14, 14):
            p = p.cut(zc(e.SMC_SCREW_D, JX + i, j, H - 9, H + 1))
    for y0, y1 in ((5, 8.5), (28, 32)):       # forks that hold the sled top
        p = p.union(bx(SX1 + .25, SX1 + 2.4, y0, y1, SLED_TOP - 4, H - T + .5))
    for y in LED_Y:
        p = p.cut(zc(LED_D, LED_X, y, H - 9, H + 1)).cut(zc(LED_RIM_D, LED_X, y, H - 9, H - T + 1.2))
    for y in LED_Y:
        p = p.union(zc(10, LED_X, y, H - T - LED_CUP, H - T + .1).cut(zc(6.8, LED_X, y, H - T - LED_CUP - 1, H)))
    y, z = BUZ
    return p.union(e.x_cyl(15, LX - T - 5.5, LX - T + .5, y, z)).cut(e.x_cyl(e.BUZZER_D, LX - T - 6, LX - 1.2, y, z))


def floor():
    c = TS + C
    f = rb(c, LX - c, LY / 2 - c, -FL, 0, 4.2)
    yb = SY - SW / 2
    f = f.union(bx(3.3, 7.0, yb - 1.9, yb - .25, -.5, 8)).union(bx(6.2, 10, SY + SW / 2 + .25, LY / 2 - T - .2, -.5, 8))
    xf = SX1 + GAP + 3.3 + .25
    for y0, y1 in ((10.6, 13), (26, 34)):
        f = f.union(bx(xf, xf + 2.4, y0, y1, -.5, 4.5))
    f = f.union(bx(49, 59, -18, -12, -.5, 5)).cut(bx(48, 60, -17.0, -13.0, 0, 2.2))                 # zip-tie anchor
    f = f.cut(zc(USB_D, *USB, -FL - 1, 1)).cut(zc(8, JX, 0, -FL - 1, 1))      # battery wires, closed by the plain stem
    for x, y in STEM_SCR:
        f = f.cut(zc(3.4, x, y, -FL - 1, 1))
        f = f.cut(cq.Workplane("XY", origin=(x, y, -1.9)).circle(1.7).workplane(offset=2.0).circle(3.5).loft())
    for x, y in SCR:
        f = f.cut(zc(3.4, x, y, -FL - 1, 1)).cut(zc(6.6, x, y, -FL - 1, -FL + 1.6))
    return f


def sled():
    p = bx(SX0, SX1, SY - SW / 2, SY + SW / 2, .2, SLED_TOP)
    p = p.cut(bx(SX0 - 1, SX1 + 1, SY - 9, SY + 9, ESP_Z + 57, SLED_TOP - 6))
    xp = SX1 + GAP
    for k in (-1, 1):
        def q(a, b, x0, x1, z0, z1):
            y0, y1 = sorted((SY + k * a, SY + k * b))
            return bx(x0, x1, y0, y1, z0, z1)
        # pads only behind the four corner holes: the middle carries the module, parts and the EN/BOOT buttons
        p = p.union(q(11, 14.6, SX1 - .5, xp, ESP_Z - .2, ESP_Z + 4.5))
        p = p.union(q(11, 14.6, SX1 - .5, xp, ESP_Z + 46.5, ESP_Z + 54))
        p = p.union(q(14.3, SW / 2, SX1 - .5, xp + 1.6, .2, ESP_Z + 54))
        p = p.union(q(6, SW / 2, SX1 - .5, xp + 3.3, .2, ESP_Z))
        p = p.union(q(6, 10, xp + 1.8, xp + 3.3, ESP_Z - .5, ESP_Z + 1.5))
        p = p.cut(q(13.7, 17, SX0 - 1, xp + 3, ESP_Z + 47.4, ESP_Z + 50.9))
    return p


def stem(battery=False):
    """Channel stem with a cross-shaped top centred under the body. Box coordinates."""
    xl, yb = e.CH_W_LIP / 2 - e.MNT_C, e.MNT_Y + e.MNT_C
    ys, ya = e.MNT_Y + e.MNT_D_SHOULDER, e.MNT_Y + e.MNT_D_APEX
    zt, yf = -e.MNT_FLARE, JX
    s0 = e.mount_section(zt - 27, xl, yb, ys, ya - ys, .6, .8)
    s1 = e.mount_section(zt, xl, yb, yf - e.MNT_FLARE - 2.5, 2.5, .6, 3)
    s2 = e.mount_section(0, 25, -23, yf, .001, 6, 6)
    p = s.core(zt + .01)
    for a, b in ((s0, s1), (s1, s2)):
        p = p.union(cq.Workplane(cq.Solid.makeLoft([a, b], True)))
    zi, zl = e.MNT_Z0 + e.MNT_HOLE_END + e.MNT_HOLE_PITCH_Z, e.MNT_Z0 - FL
    for k in (-1, 1):
        x = k * e.MNT_HOLE_PITCH_X / 2
        p = p.cut(e.y_cyl(e.INSERT_D, yb - 1, yb + e.MNT_INSERT_DEPTH, x, zi)).cut(e.y_cyl(5.4, yb - 1, yb + e.MNT_INSERT_SINK, x, zi))
    p = p.rotate((0, 0, 0), (0, 0, 1), -90).translate((25, 0, -FL))
    dx, dy = USB[0] - JX, USB[1]
    for k in (-1, 1):                         # room for the USB port, whichever way the body is turned
        p = p.cut(zc(30.6, JX + dx, k * dy, -90, 1)).cut(zc(30.6, JX - dx, k * dy, -FL - 4, 1))
    p = p.intersect(zc(44, JX, 0, -120, 1).union(bx(-5, 30, -30, 30, -120, 1)))      # no thin tips
    if battery:                               # three screws: the bore takes the place of the fourth
        p = p.union(zc(24, s.BAT_X, 0, zl, -FL - 12).intersect(bx(21, 60, -20, 20, -200, 0)))
        p = p.cut(zc(s.BAT_D, s.BAT_X, 0, zl + s.BAT_Z, 5)).cut(bx(s.BAT_X, JX, -3, 3, -FL - 4, 1)).cut(zc(8, JX, 0, -FL - 4, 1))
    for x, y in STEM_SCR[1 if battery else 0:]:
        p = p.cut(zc(e.INSERT_D, x, y, -FL - 7.5, 1))
    return p


def turned(p, a):
    return p.rotate((JX, 0, 0), (JX, 0, 1), a)


def dummies():
    z, yi = H - T, LY / 2 - T
    d = {"joystick": bx(JX - 19, JX + 19, -19, 19, z - 6, z).union(zc(e.SMC_BODY_D, JX, 0, z - 39, z - 6)).union(
        bx(JX, JX + e.SMC_TAB_R, -9, 9, z - 39, z - 31))}
    for n, x in zip(("index_l", "index_r"), IDX):
        d[n] = e.y_cyl(19, -yi, -yi + s.BTN_LEN, x, BZ).union(e.y_cyl(22, -yi + .01, -yi + 4, x, BZ))
    d["thumb"] = e.y_cyl(19, yi - s.BTN_LEN, yi, JX, BZ).union(e.y_cyl(22, yi - 4, yi - .01, JX, BZ))
    d["usb"] = zc(USB_D - .1, *USB, 0, 26).union(zc(28, *USB, .01, 7)).union(zc(28, *USB, -FL - 3, -FL - .01))
    xp = SX1 + GAP
    end = ESP_Z + ESP_L
    esp = bx(xp, xp + 1.6, SY - ESP_W / 2, SY + ESP_W / 2, ESP_Z, end)
    esp = esp.union(bx(xp - 3.3, xp + .1, SY - 9.2, SY + 9.2, ESP_Z, ESP_Z + 26))              # radio module
    esp = esp.union(bx(xp - 3.3, xp + .1, SY - 4.6, SY + 4.6, end - 7.5, end + 1.5))          # USB-C socket
    for k in (-1, 1):
        y0, y1 = sorted((SY + k * 11.0, SY + k * 13.5))
        esp = esp.union(bx(xp + 1, xp + 1.6 + PIN, y0, y1, ESP_Z + 7.5, end - 7.5))           # plugged-in jumpers
        esp = esp.union(bx(xp - 1.8, xp + .1, y0, y1, ESP_Z + 7.5, end - 7.5))                # solder tips
        y0, y1 = sorted((SY + k * 5.2, SY + k * 10.4))
        esp = esp.union(bx(xp - 2.8, xp + .1, y0, y1, end - 9, end - 2))                      # EN / BOOT
    d["esp"] = esp
    d["joystick_cable"] = bx(JX - 8, JX + 8, -8, 8, z - 49.5, z - 39.01)      # room kept free for the connector
    d["plug"] = bx(xp - 3.4, xp + 4, SY - 5, SY + 5, ESP_Z + ESP_L + 1.6, ESP_Z + ESP_L + 25)
    for i, y in enumerate(LED_Y):
        d[f"led{i}"] = zc(5, LED_X, y, z - 5, H + 4)
    d["buzzer"] = e.x_cyl(12, LX - T - 6.5, LX - 1.3, *BUZ)
    return d


def main():
    P = s.sided({"shell": shell(), "floor": floor(), "sled": sled(), "stem": stem(), "stem_battery": stem(True)})
    D = s.sided(dummies())
    ax = {"shell": ((1, 0, 0), 180), "sled": ((0, 1, 0), -90)}
    for n, p in P.items():
        q = p.rotate((0, 0, 0), *ax[n]) if n in ax else p
        q = q.translate((0, 0, -q.val().BoundingBox().zmin))
        cq.exporters.export(p, str(e.OUT / f"tower_{n}.step"))
        cq.exporters.export(q, str(e.OUT / f"tower_{n}.stl"), tolerance=.02, angularTolerance=.1)
        print(n, "solids", p.solids().size(), "valid", p.val().isValid(), round(p.val().Volume() / 1000, 1), "cm3")
    ch, bad = s.sided({"c": s.channel()})["c"], False
    for sn in ("stem", "stem_battery"):
        it = {k: P[k] for k in ("shell", "floor", "sled")}
        it.update({"stem": P[sn], "channel": ch, **D})
        ks = list(it)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                v = vol(it[a], it[b])
                if v > .05:
                    bad = True
                    print("  OVERLAP", sn, a, "/", b, round(v, 2))
        asm = cq.Assembly()
        for k, p in it.items():
            asm.add(p, name=k)
        asm.export(str(e.OUT / f"assembly_tower{sn[4:]}.step"))
    low = [P["floor"], P["sled"], D["esp"], D["usb"], D["plug"]]
    up = [P["shell"]] + [v for k, v in D.items() if k not in ("esp", "usb", "plug")]
    for dz in (2, 8, 20, 40, 60, 90):
        v = sum(vol(a.translate((0, 0, -dz)), b) for a in low for b in up)
        if v > .05:
            bad = True
            print("  OPENING", dz, round(v, 2))
    for a in (90, 180, 270):
        v = max(vol(turned(q, a), o) for q in (P["shell"], P["floor"], D["usb"]) for o in (P["stem"], P["stem_battery"], ch))
        print("  turned", a, "overlap", round(v, 2))
        bad |= v > .05
    print("clearance check:", "FAIL" if bad else "ok")


if __name__ == "__main__":
    main()
