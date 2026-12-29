# Ornament80 V7.1 | Production collection

**Visual design approved. Physical approval pending.** The smooth PETG latch, flat finishing lid, full-size support foundations and repeated-cycle durability still need testing. No load rating has been established.

[0.4 mm projects](plates/04/) · [0.6 mm projects](plates/06/) · [Nine individual STLs](stl/) · [Toolpath estimates](Filament.md) · [Validation](Validation.txt)

![Completed stack](images/Closed.png)

## Choose a stack

| Project name | Upper catches | Lower hinge rails | Use |
|---|---|---|---|
| PLA_Bottom_30, 80, 120 | Two | None | First box on a shelf |
| PLA_Stackable_30, 80, 120 | Two | Two | Any box position |
| PLA_Universal_Lid | Two, turned 90° | Two | Close a box and continue the stack |
| PLA_Finishing_Lid | None | Two | Smooth terminal cover, 9 mm overall, 6 mm added when seated |
| PETG_Smooth_S_2x or 6x | — | — | One pair per connection |

[Six box options](Boxes.png) · [Both lids and smooth latch](Lids.png) · [Assembly](Assembly.png) · [Support paths](Support.png)

Use one bottom or stackable box at the base. Leave the lowest rails empty. Each higher box must be stackable. All rail and catch mounts are integral. Reuse V7 dividers of matching height and the original label. Body, lid, divider mount, intersection and label clearances remain 0.20, 0.10, 0.20, 0.20 and 0.35 mm per side, respectively. Insertion is 3 mm.

With the thumb tab down, smooth side out and locking lip inward, press both C clips evenly onto each upper module's axle. Rotate open before seating the plug. Close both sides independently. To stack above a universal lid, turn the next box a quarter turn. Keep the finishing lid uppermost. Release the upper seam first on shallow stacks to leave room for fingers. Support the base when moving the stack.

## P2S print setup

Open one 3MF **as a project** from the folder matching the installed nozzle. Each file contains one plate. Check machine, build surface, material and nozzle after import. Keep 100% scale, calibrated flow and zero extra XY compensation. Slice and inspect before printing. The project files are unsliced and contain no printer commands.

| Setting | 0.4 mm | 0.6 mm |
|---|---:|---:|
| Line width | 0.42 | 0.60 |
| Layer and first layer | 0.20 | 0.30 |
| Top and bottom layers each | 6 | 4 |
| PLA walls / PETG walls | 3 / 4 | 3 / 3 |
| Support contact gap | 0.20 | 0.30 |
| Disposable pad thickness | 0.40 | 0.60 |

* **PLA bodies and universal lid** — Upright, 15% gyroid, no skirt, tower or model brim. Check the large flat footprint for adhesion. Keep tall catch supports connected, especially on the 120 mm versions. Preview the label pocket and the underside of the locking ledge. Trim only disposable material.
* **Finishing lid** — Flat exterior down on a clean smooth PLA-compatible plate. The 9 mm section uses 1.2 mm skins and 12% gyroid. Inspect both hinge ends in the first millimeter. There is only 0.42 mm from bed to axle at the lowest point. Start with 0.4 mm for finer support control. Do not add a pad below this inverted rail. Wait for full cooling before lifting the lid.
* **Smooth S** — Start with the 0.4 mm two-piece project and dry PETG. Use the supplied 45° tilt, 100% rectilinear infill and 4 mm brim. Normal supports at 37° with two interface layers. Support the projecting tab and clip shoulders. Use support blockers in Prepare if plastic would be trapped in a bore, throat or transverse flexure slot. Keep both C openings and the locking lip clean.
* **PLA support settings** — Normal automatic, 32° threshold, 1.6 mm base spacing, three interface layers and 0.4 mm XY separation. Leave support on model surfaces enabled. Check that generated paths remain on the bed. Increase adhesion locally if needed.

## Rail foundation check

![Support cross-check](Support.png)

After the reported lower support failure, the three stackable projects and upright universal lid include two disposable 43 × 8 mm first-layer pads, each two layers thick, spanning the full rail. These are disconnected shells deliberately grouped with the model in the project. Do not split, rearrange or delete them. The part STLs omit them. Bottom boxes have no rail to support. The finishing lid uses the inverted orientation above.

The pads give the automatic supports a shared footprint under both axle ends. Step through Preview to confirm each pad sticks, support starts over it, both axle ends are covered and the rail is separated from support by a removable interface. Stop if a pad curls or the nozzle drags support. Remove the foot and supports together after cooling, bracing the rail. Never use the axle as a pry point. The support illustration in Assembly.png is schematic. Support.png uses reference toolpaths. The original failure cause is unconfirmed.

## Acceptance before batch printing

See [original latch measurements](Latch-reference.txt) for the byte-identical smooth paddle. Its 38 mm width, 5.04 mm bore and 4.16 mm throat mate with the 4.66 mm axles. The transverse opening is functional. Leave it clear.

1. Inspect a pair for open slots and throats. Test clip seating, retention, rotation and release on an existing rail. Compare feel with the original S.
2. Inspect the full-size finishing lid for flatness and seating without rocking. Confirm both catches retain with no corner lift. Test a box connection separately.
3. Inspect the first full-size rail supports, especially on the deep box. Record nozzle, filament, settings and any defects. Exercise the empty stack repeatedly and check after an overnight closed dwell. Stop for whitening, cracks, binding, loss of capture or permanent set.

## Rebuild in the repository

The original [V7](../V7/Production/) and [smooth latch](../V7/V7.1/) inputs remain unchanged. Install the V7 Production source requirements. From Ornament80/V7.1 run the commands below. The optional scratch directory enables combined plate meshes for PrusaSlicer estimates. Use generated G-code only for measurement.

```sh
export PYTHONPATH="$PWD/../V7/Production/source:$PWD/../V7/V7.1"
mkdir -p /tmp/slice71
python3 source/release.py
python3 source/check.py > Validation.txt
(cd /tmp/slice71 && bash -s) < source/estimate.sh
python3 source/toolpaths.py | python3 source/report.py > Filament.md
python3 source/toolpaths.py draw
```
