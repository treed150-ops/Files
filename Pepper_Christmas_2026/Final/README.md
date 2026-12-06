# Pepper Christmas 2026 · Final ornament

[Download the Bambu Studio project](Pepper_Christmas_2026_Final.3mf) · [Single-color STL](Pepper_Christmas_2026_Final.stl) · [Four aligned STLs](STL_Color_Groups)

![Front render of the final ornament](Pepper_Final_Front.png)

[45° render](Pepper_Final_45_Degree.png) · [Editable Blender scene](Pepper_Christmas_2026_Final.blend) · [Approved SVG](Pepper_Christmas_2026_Artwork.svg) · [Approved four-color PNG](Pepper_Christmas_2026_Four_Color.png)

## Print setup

Open the 3MF as a project in Bambu Studio. The embedded profile is for the **Bambu Lab P2S with a 0.2 mm nozzle** and **0.08 mm layers**, including the first layer. The ornament is already flat-back down. Supports are off, Arachne walls are enabled, and the plate uses a prime tower and the Textured PEI setting.

| AMS slot | Filament |
| --- | --- |
| 1 | White |
| 2 | Black |
| 3 | Red |
| 4 | Green |

For the STL version, select the four aligned files together and import them as one object with multiple parts. Assign slots by filename.

## Artwork and height

The model uses the approved SVG contours directly, including the facial speckling, eye highlights, ear accents and lettering. No artwork was simplified or redrawn in the geometry conversion. All adjacent colors within Pepper’s face have the same 3.20 mm surface height. The 3.0 mm tree and snowflake target uses the closest upper 0.08 mm layer boundary, at 3.04 mm.

| Feature | Height from the flat back |
| --- | --- |
| Base and background | 2.40 mm |
| Low decorations | 2.80 mm |
| Snowflakes and fir trees | 3.04 mm |
| Pepper and nameplate | 3.20 mm |
| Lettering and paw-print icons | 3.60 mm |
| Outer border and bow | 4.00 mm |

The main body is 100 mm wide. The outline with the hanging loop measures 100 × 108.58 × 4.00 mm. The hole is 4.50 mm and has 4.22 mm of surrounding material at its narrowest point.

## Verification

See [geometry and slicer checks](Geometry_Validation.json) and the [toolpath top view](Pepper_Final_Toolpath_Check.png). Digital checks cover all five STLs, the four indexed 3MF volumes, their shared boundaries, and support at every layer. Bambu Studio generated print paths for both inscriptions and all 11 small accents below the 0.45 mm target. The 50-layer slice completed with zero support extrusions and no plate warnings. Bambu Studio logged Arachne wall-direction reversals during slicing. The slice still completed successfully and the resulting toolpaths were checked. The artwork remains unchanged and a physical print has yet to be tested.

## Editable source

The folder includes the approved vector and an editable four-part Blender mesh. The [source scripts](Source) regenerate the aligned meshes from the approved SVG with the bundled Bambu profile.

```sh
python -m pip install 'manifold3d>=3.5' 'shapely>=2.1' numpy pillow
python Source/build.py --output export
python Source/check_export.py export
python Source/verify_material_sections.py export/Pepper_Christmas_2026_Final.3mf
blender -b -P Source/render.py -- "$(pwd)/export"
```
