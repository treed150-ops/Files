# Baylee · Bel Air High School · Class of 2025

The ornament uses the supplied photo as registered reference artwork. It has a circular frame, an integrated round hanging eye, and open spaces around the artwork. The center lettering and school mascot were traced from the photo. The cap rim, hanging eye, and fine details such as fang tips and tassel grooves were cleaned up for printing.

## Print files

Open `Baylee_Bel_Air_Graduation_2025.3mf` as a project in Bambu Studio. The plate contains one ornament assembly. The six selectable mesh parts correspond to four filament slots, with **Baylee** and **2025** retained as separately named face meshes. The STL with no color suffix is the fused single-color version. The four color-suffixed STLs share the same millimeter coordinates and can be imported together as parts of one object.

| AMS slot | Filament | Mesh parts and visible details |
| --- | --- | --- |
| 1 | White PLA | White, Baylee, 2025. Frame, eye, structural substrate, diploma, mascot highlights, and lettering faces |
| 2 | Navy blue PLA | Navy Blue. Frame inset, school and BA lettering, mascot outlines, cap, and lettering backings |
| 3 | Red PLA | Red. Border stripes, BA and 2025 outlines, nose and mouth, bow, cap trim, and tassel |
| 4 | Medium-light gray PLA | Gray. Bobcat fur and facial shading |

The 3MF uses Bambu Lab P2S, the 0.4 mm nozzle, textured PEI, PLA, Arachne walls, and supports off. Print face-up. Map the four project filaments to the corresponding physical AMS 2 slots. The included prime tower is positioned to the left of the ornament, inside the bed boundary. Outer-wall and top-surface speeds are capped at 90 mm/s.

| Dimension | Value |
| --- | --- |
| Main body diameter | 120.00 mm |
| Overall height including hanging eye | 129.30 mm |
| Rear surface | Z = 0.00 mm |
| Structural base | 2.40 mm |
| Decorative surface levels | Z = 3.20 mm and 4.00 mm |
| Maximum thickness | 4.00 mm |
| Hanging hole | 5.50 mm diameter |
| Minimum eye wall | 3.35 mm nominal |

The first layer is 0.20 mm. The project includes a height range from Z 2.28 to 2.40 mm for a single 0.12 mm layer. The remaining layers use 0.16 mm. This puts layer boundaries at Z 2.40, 3.20, and 4.00 mm. The lower structural layers use white filament.

## Edit and regenerate

`source/traced_paths.svg` contains named closed vector paths in reference-photo coordinates. Edit the paths in a vector editor or adjust the segmentation in `source/trace.py`. Running the trace script regenerates the traced SVG from `source/reference.jpg`. The assembled SVG at the top level is in millimeters and carries the visible colors and relief heights.

From the project directory, install the dependencies into a Python environment, then build.

```sh
python -m pip install -r source/requirements.txt
python source/build.py
python source/build.py --name "Jordan" --year 2036 --diameter 125 --out Jordan_Ornament
```

The original Baylee and 2025 contours are used for the default values. A changed name uses the bundled Z003 script font converted into closed outlines. A changed year uses generated chamfered block numerals. The permitted diameter range is 105–150 mm. When scaling the artwork, the relief heights and eye dimensions stay fixed in millimeters. The lettering is mesh geometry in Bambu Studio and can be personalized through the source parameters.

`Front.png` shows the registered color outlines. `Angled.png` shows the assembled relief. To regenerate the Blender render after building the STLs, run the following command.

```sh
blender -b -P source/render.py -- "$PWD" Baylee_Bel_Air_Graduation_2025
```

## Validation

The front preview was compared against the supplied photo. It shows **Bel Air High School**, **BA**, **Baylee**, **Class of**, and **2025**. Maryland identifiers, softball imagery, and jersey numbers are absent. The cap rim is covered where the foreground artwork crosses it. The original photo's lighting and surface texture were excluded from the geometry.

The fused STL is a single connected, watertight shell. The four color STLs and six 3MF meshes have consistent winding and closed surfaces. Their union matches the fused volume within 0.001 mm³. Each relief footprint is contained within the footprint directly below it. The 5.5 mm eye hole and the open spaces around the artwork pass through the part. Insetting the footprint by 1 mm left one continuous structural core.

Bambu Studio 2.9.2.62 successfully sliced the delivered project. Inspection of the resulting toolpaths confirmed 25 layers, white alone through Z 2.40 mm, and all four colors in the upper relief. The toolpaths show the lettering, cap trim, tassel, whiskers and fangs. Pointed ends can taper below a full extrusion width. The headless log reported a fine-contour Voronoi diagnostic and flagged the stock P2S end-of-print unload token. The slice completed successfully with the stock AMS commands intact. The headless session did not generate Bambu plate thumbnails; the separate rendered PNGs provide the previews.

Brooke’s project was unavailable in the workspace. Construction and dimensions were based on the supplied specifications. Physical print quality and handling durability have not been tested.
