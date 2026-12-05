# Brooke · Essex High School Graduation 2026

A face-up, four-color graduation ornament with an open circular frame, a reinforced eyelet, a hand-drawn hornet, and a flat softball. The model was reconstructed from the supplied reference. The embroidery, surface texture, and lighting in the photograph are represented by flat filament colors and two relief levels.

## Files

- `Brooke_Essex_Graduation_2026.3mf` contains one assembled ornament for Bambu Studio, with seven named mesh parts assigned to four filament slots.
- `Brooke_Essex_Graduation_2026.stl` is the fused single-color model. `STL_Color_Groups/` contains four aligned STLs. Import the four together as one multipart object. The common origin is the center of the main circle on the rear surface.
- `Artwork.svg` contains the closed vector artwork in stacking order. Each path carries a descriptive label, part name, and height. The front and angled PNGs show the design and relief.
- `ornament.py`, `geometry.py`, the included fonts, and `P2S_profile.json` are the editable source. `Geometry_Validation.json` records the geometry checks.

## Dimensions and printing

- Circular body diameter 120 mm. Overall envelope 120 × 131.05 × 4.0 mm including the hanging loop. Eyelet bore 5.5 mm with a nominal radial wall of 3.25 mm. Softball face 31.1 mm across.
- Flat rear at Z = 0, base to Z = 2.4 mm, secondary relief to Z = 3.2 mm, and uppermost relief to Z = 4.0 mm.
- Bambu Lab P2S, AMS 2, 0.4 mm nozzle, 0.16 mm first and subsequent layers, Arachne walls, PLA, textured PEI, face-up, support disabled.
- In the Bambu Studio filament picker, map the four project slots to the actual AMS spools before printing.

| AMS slot | Filament | Named parts and features |
| --- | --- | --- |
| 1 | White | White base and outer frame, wing faces, gloves, diploma, outlines, Brooke and Class of |
| 2 | Navy | Recessed border, school lettering, mascot linework and jersey, cap, diploma ribbon, jersey number |
| 3 | Golden yellow | Hornet, softball face, graduation year, cap trim and tassel |
| 4 | Red | Softball seam curves and stitches |

## Edit personalization

Install Python 3.11 or newer and Inkscape. Run the following from this directory.

```sh
python -m pip install numpy shapely manifold3d fonttools
python ornament.py --name Brooke --number 10 --year 2026 --diameter 120 --output regenerated
```

Names use the included Playball glyph outlines, the school copy uses DejaVu Serif Bold, and the varsity lettering uses Graduate. The generator retains the 5.5 mm bore and the three Z intervals when resizing the ornament. The available diameter range is 105–175 mm. Long names shrink horizontally to fit. Check the preview after personalizing and slice the resulting project before printing. The 3MF names the personalization meshes separately. Regenerate from source to change the underlying letters and numbers.

## Validation

The geometry checks verify the 120 mm footprint, measured eyelet bore, one connected assembled solid, structural connectivity after 0.8 mm boundary erosion, watertight mesh topology, and full support and non-overlapping color coverage at all three Z intervals. The nominal seam and stitch widths are 0.85 mm and 0.88 mm. Curved endpoints and converging letter or illustration outlines taper below their nominal widths.

Bambu Studio 2.9.2.62 opened and sliced the project as one object with seven parts, 25 layers, and four PLA filaments. The slice completed without plate warnings and generated no support toolpaths. `Toolpath_Check.png` overlays the extrusion paths at Z = 3.2 and 4.0 mm. The preview shows the school name, Brooke, Class of, #10, 2026, and the red softball stitches. The G-code was inspected without running a physical print. Dimensional tolerances, color appearance, and hanging strength have yet to be tested on hardware.

## Final refinement

Open `Brooke_Essex_Graduation_2026_Final.3mf` for the refined four-color project. The original project and its exports are retained. To regenerate the revised design from the current source, add `--final` to the personalization command.

- Closed the mortarboard perimeter with a nominal 1.12 mm gold stroke. Brooke, the Class of backing, and the tassel cover the trim at their original overlaps.
- Spaced the red stitches, kept clearance around the #10 and the ball rim, and widened the number's white keyline to 0.80 mm nominal.
- Removed isolated slivers at the wing, glove, diploma and frame overlaps. The artwork's structural footprint and intentional openings match the working project.

Bambu Studio sliced the Final project in 25 layers using the P2S 0.4 mm profile, Arachne, and all four colors, with no support toolpaths or plate warnings. The extrusion preview confirms the cap trim, softball stitching, and number keyline. Two small white paths remain at the Class of lettering and rim beside the ribbon, each backed by the lower layer. The eyelet's minimum modeled wall is 3.25 mm. Physical print quality and hanging strength have yet to be tested. See `Final_Toolpath_Check.png` and `Final_Geometry_Validation.json`.
