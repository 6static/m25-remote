# Modular remote enclosure
A stackable 52 x 52 mm enclosure for testing button layouts. Every module has the same footprint and joint, so you can stack them in any order and turn each one in 90° steps to move its buttons to another face.

![stack with 3-button module](out/preview_stack_btn3.svg)

## Files
`enclosure.py` holds every dimension as a named constant at the top. Edit a value and regenerate:

```
python enclosure/enclosure.py
```

`out/` contains:

| File | Use |
|---|---|
| `*.step` | Open or edit in Fusion (assembly coordinates) |
| `*.stl` | Bambu Studio, already placed in print orientation |
| `assembly_*.step` | Example stacks: ESP32 envelope in green, button bodies and joystick in red |
| `preview_*.svg`, `cutaway_*.svg` | Quick look without CAD |

The script also checks every example stack for overlaps between parts, button bodies (Ø19 x 39 deep, nut Ø22), the SMC30B body and the ESP32 board envelope. A "graze" under 0.05 mm³ is the round nut envelope touching a corner fillet: the real hex nut clears it, at worst turn it a few degrees.

## Parts
| Part | Outer size (mm) | Contents |
|---|---|---|
| `module_top_smc30` | 52 x 52, pitch 50 | Top with fixed plate for the SMC30B joystick, 2 LEDs (3 mm) in the front corners, 28.6 from the stick axis |
| `module_top_smc30_btn` | 52 x 52, pitch 71.5 | Same top with 1 button on the front at z 14.5, below the joystick body (the body fills the interior, so the button can't sit beside it) |
| `module_top` + `lid_ky023` | pitch 30 + 3 plate | Bench-test top for a KY-023: ring plus screw-on lid with Ø24 opening, 2 LEDs, 2 standoffs |
| `module_btn1` | 52 x 52, pitch 36 | 1 button, front face, centre 14.5 above the seam |
| `module_btn2` | 52 x 52, pitch 64 | 2 buttons, front at 14.5 and back at 42.5 |
| `module_btn3` | 52 x 52, pitch 70 | 3 buttons: front lower-right (x +7.5, z 12), front upper-left (x -7.5, z 32), back behind the lower one (x +7.5, z 44), x seen from the front |
| `module_btn3_top` | 52 x 52, pitch 76 | 3 buttons: front diagonal (x ±7.5, z 12 / 32), back centred at z 50 |
| `module_btn2_diag` | 52 x 52, pitch 58 | 2 buttons, front diagonal: lower-right (x +7.5, z 12), upper-left (x -7.5, z 32) |
| `module_btn2_diag_rev` | 52 x 52, pitch 58 | Mirror of `module_btn2_diag`: lower-left, upper-right |
| `module_bottom` | 52 x 52 x 90 | ESP32 holder, buzzer pocket, cable slot, zip-tie anchor |
| `module_bottom_mount` | 52 x 52 x 90 + 102 stem | `module_bottom` with a stem for the metal U-channel of the wheelchair mount, in one piece |
| `mount_test` | 27 x 25 x 14 and 27 x 88 x 4 | Fit gauges for the channel, print these before `module_bottom_mount` |
| `mount_sample` | 52 x 52 x 112 | Full stem plus the first 10 mm of an empty enclosure, a cheap look-and-fit print |
| `module_bottom_sled` | 52 x 52 x 90 + 102 stem | DRAFT: plain bottom shell with mount stem, sockets for the sled, cable port facing down |
| `esp_sled` | 47 x 87 x 11 | DRAFT: removable carrier for ESP32 and buzzer, prints flat on its back. Two ears sit in the rim, the next module holds them down. Set `ESP_LEN` / `ESP_W` to the real board first |

A front and a back button need at least 19 mm between centres (side-to-side and height combined), since both bodies reach 39 mm into the 44 mm interior. Buttons also stay within x ±7.5 so the Ø21.8 head sits on the flat face (flat ends at ±20). That is why the back button in `module_btn3` sits at z 44 and a centred one needs the taller `module_btn3_top`.

"Pitch" is the height a module adds to the stack. Example stacks with 3 buttons each: bottom + btn3 + SMC30B top = 210 mm, bottom + btn3_top + SMC30B top = 216 mm, bottom + btn1 + btn2_diag + SMC30B top = 234 mm.

## Key dimensions
| Item | Value | Source |
|---|---|---|
| Wall | 4.0: skirt 1.9, clearance 0.2, band 1.9 | 4 lines at 0.4 nozzle |
| Interior | 44 x 44, inner corner radius 2 | |
| Button hole | Ø19.4 | Funduino drawing: thread 19, head Ø21.8, nut 22 across corners, max panel 10 |
| Button depth behind wall | ~31 + wires | drawing: 33 overall |
| LED hole | Ø3.2, counterbore Ø4.2 x 1.2 from inside | 3 mm LED flange |
| Buzzer pocket | Ø12.3, 1 x Ø2.5 + 4 x Ø1.5 sound holes | buzzer Ø12 x 8.2 |
| ESP32 slot | PCB 55 x 28 x 1.6, 5 mm behind for components | **measure your board** (`ESP_LEN`, `ESP_W`) |
| Floor to PCB edge | 16 | for a 90° USB-C plug (`USB_CLEAR`) |
| Cable slot | 4.4 wide x 13 high, back wall, open at the bottom | |
| Joint overlap | 7, clearance 0.2 per side | |
| SMC30B cutout | Ø32, 4 x Ø3.4 on 28 x 28 | XL catalogue p.5: flange 38 x 38 x 6 under the plate, body Ø34.9 x 33, boot base Ø31 |
| SMC30B top plate | 3 thick, flange underside 47 above the seam | |
| KY-023 standoffs | 17 long, Ø6, Ø2.6 hole | bench-test lid only |

## Hardware
| Item | Qty |
|---|---|
| M3 heat-set insert, M3 x 5 x Ø5 (hole Ø4.2, 6 deep) | 4 per module, lid excluded |
| M3 x 6 button head screw (ISO 7380) | 4 per joint, lid included |
| M3 x 10 screw + nut (SMC30B: 3 plate + 6 flange) | 4 |
| Small zip tie (≤3.6 wide) | 1 |
| Double-sided foam tape or hot glue | ESP32 |

## Print settings (X1C, PETG)
- 0.2 mm layers, 4 walls, 15% gyroid, no supports.
- `module_top_smc30` and `lid_ky023` print face down. Everything else prints as assembled (skirt on the bed).
- Use a brim on every part that stands on its skirt: "Outer and inner brim", 8 mm. The skirt ring is the only bed contact, and without the brim tall modules come loose mid-print.
- Bottom module is 90 mm tall and stands on its floor, a brim still helps with weak PETG adhesion.
- The Ø19.4 button holes print horizontally. If a button won't go in, run a 19 mm drill or a file through by hand.
- Print one `module_btn1` and the `module_bottom` first to check the joint fit before printing the rest.

## Assembly
1. Press the heat-set inserts horizontally into the insert bosses near the top of each module (from outside, through the thin band under the joint).
2. Bottom module: slide the ESP32 down between the ribs and the front lips until it sits on the shelf, with the pin side facing forward and USB down. Fix it with foam tape on the ribs or a dab of hot glue.
3. Plug in the USB-C cable and lay it into the slot from below. Zip-tie it to the anchor.
4. Press the buzzer into its pocket, face first.
5. Fit the buttons: thread from outside, nut from inside. Turn each module before stacking to put its buttons on the face you want.
6. Stack the modules, then drive the 4 screws from outside through the skirt into the inserts.
7. SMC30B top: press in the LEDs from below, push the joystick up from below until the boot comes through, and fix it with 4 M3 screws from the top, nuts under the flange. Do this before stacking, since you reach the nuts through the open bottom. The connector bump fits facing any side.

## Compact body (DRAFT)
`compact.py` builds a 66 x 66 x 102 mm body with the ESP32 behind the buttons. Regenerate with `python enclosure/compact.py`.

| Part | Use |
|---|---|
| `compact_stem` | Channel stem with a screw-on top, 4 x M3 on 25 x 25, so the body turns in 90° steps |
| `compact_body` | Shell with open front, cable port in the floor |
| `compact_front_*` | Swappable button fronts: pair low, pair high, blank to drill on site |
| `compact_sled` | Carrier for ESP32 and buzzer, lifts out once the lid is off |
| `compact_lid` | SMC30B joystick and 2 LEDs, holds the top of the sled |

The header pins may stick out 17 mm including the plugged-in jumpers (`PIN_LEN`). Buttons get 34 mm behind the panel (`BTN_LEN`).

## Tower (DRAFT, current choice)
`tower.py`: 80 (outward) x 78 (front to back) x 102 mm on top of the mount, flat bottom. Joystick centred, two index buttons in front (26 apart, Ø19), one centred thumb button behind, four LEDs in rubber holders (plain Ø7.6 holes), one per corner, USB port (Ø21) facing down, 16 from both inner walls. The stem is centred, so the body turns in 90° steps. With the USB port on the wheelchair side it can't be reached.

Print `tower_shell` top face down with supports under the screw blocks, `tower_floor` and `tower_sled` flat, one of `tower_stem` / `tower_stem_battery` upright. The stems of `sidebox.py` don't fit the tower.

## Side version (DRAFT, right-hand mount, `SIDE` in the script switches it)
`sidebox.py`: 84 (outward) x 78 (front to back) x 84 mm box. Two index buttons in front, one thumb button behind, five LEDs on top. USB port and ESP32 sit in a pocket outside the metal channel. `side_stem_beside` is an alternative stem that hangs the same box beside the channel, 51 mm lower and 27 mm further forward. `side_stem_battery` is the top stem with a 19 mm bore for one 18650 cell, no electronics or protection included. Parts: `side_shell` (prints top down), `side_floor` (prints pocket up), `side_sled` (flat), `side_stem` (upright).

## Mount stem
The stem slides into the channel from the notched end. The inward lips hold it, 4 M3 countersunk screws from the back stop it sliding: M3 x 8 into heat-set inserts at the top, M3 x 6 straight into the plastic at the bottom. The channel sits at the front wall of the module, the cable exits on the opposite side.

Constants marked `[c]` are calliper readings, `[p]` are scaled from photos. Check with `mount_test` before the full print:
- The 14 mm slice checks the profile, the lips and the hook pocket on the wheelchair side.
- The flat plate checks length and hole positions (`MNT_HOLE_PITCH_Z`, `MNT_HOLE_END`).

Print it upright, stem down, 192 mm tall: wide brim, 6 walls, 40% infill, no supports.

## Open items
- SMC30B: the catalogue says cutout Ø32 and the boot base is Ø31. A 28 mm hole won't let the boot through. Check whether the M3 nuts fit between the flange corners and the Ø34.9 body. If they don't, use screws from below into the plate.
- `ESP_LEN` / `ESP_W`: measure the actual board.
