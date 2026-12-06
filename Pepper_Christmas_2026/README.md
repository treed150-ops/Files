# Pepper · Christmas 2026

A four-color, face-up relief ornament for the Bambu Lab P2S with a 0.4 mm nozzle. The portrait follows Pepper’s floppy black ears, asymmetric white blaze, long speckled muzzle, rounded nose and front paws. The composition follows the supplied ornament reference, with a red bow, snowy firs, snowflakes, a bone-shaped nameplate and holly.

![Front render of Pepper’s Christmas ornament](Pepper_Front.png)

| File | Contents |
| --- | --- |
| [Pepper_Christmas_2026.3mf](Pepper_Christmas_2026.3mf) | Bambu Studio project with one assembled object, 16 named parts and four filament assignments |
| [Pepper_Christmas_2026.stl](Pepper_Christmas_2026.stl) | Full single-color model |
| [STL_Color_Groups](STL_Color_Groups) | Four aligned STLs, one per AMS slot |
| [Pepper_Christmas_2026.blend](Pepper_Christmas_2026.blend) | Editable Blender scene with individually selectable meshes and a millimeter scale |
| [Source](Source) | Editable geometry generator, Bambu profile, fonts, rendering and mesh validation scripts |
| [Front](Pepper_Front.png) · [Angled](Pepper_Angled.png) | Renders of the exported 3MF meshes |
| [Geometry and slicing checks](Geometry_Validation.json) | Geometry dimensions, export checks and Bambu Studio slicing results |

## Print setup

Open the 3MF as a **project** in Bambu Studio. The supplied profile uses the P2S 0.4 mm nozzle, 0.12 mm layers, Arachne walls, Textured PEI and a prime tower. Print flat back down, with supports disabled. Map the four project filaments to the matching AMS colors before printing.

| AMS slot | Color | Features |
| --- | --- | --- |
| 1 | White | Base, snow, nameplate, blaze, chest, eyeshine and paws |
| 2 | Black | Ears, coat markings, eyes, nose, speckles, lettering and paw prints |
| 3 | Red | Frame, bow, bone outline and holly berries |
| 4 | Green | Fir trees and holly leaves |

The main circle is 100 mm in diameter. With the loop, the model measures 100 × 106.4 × 5.5 mm. The base is 2.4 mm thick with a flat back. The outer red border is 2.5 mm wide and rises 0.8 mm. The white nameplate rises 1.05 mm and carries 0.6 mm raised lettering. The 4.5 mm loop hole has at least 2.5 mm of material around it.

For the color-separated STLs, select all four files together and import them as **one object with multiple parts**. Assign AMS slots by filename and preserve the shared coordinates.

## Edit and regenerate

The Blender file contains the 16 print meshes in the ornament collection. The preview lights, camera and backdrop have their own collection. Edit the vector outlines, color masks or relief functions in `Source/ornament.py` to regenerate aligned print files after design changes.

```sh
python -m pip install 'manifold3d>=3.5.4' 'shapely>=2.1' numpy fonttools
python Source/ornament.py --output export
python Source/check_export.py export
blender -b -P Source/render.py -- "$(pwd)/export"
```

The geometry generator uses millimeters. The lettering is outlined in the print meshes, and the two font files and their licenses are included in the source folder.

## Verification

Bambu Studio 2.9.2.62 loaded the project as one object with 16 mesh volumes and sliced it for the P2S with four filaments and no support toolpaths. The indexed 3MF meshes and all five STLs passed closed-edge, face orientation, duplicate face and degenerate face checks. The fused model has a single shell. At the 46 sampled layer sections, each layer sits on material immediately below it within numerical tolerance. Each connected lettering component contains a 0.85 mm core. Some tapered strokes and serif details are finer. Both inscriptions were checked in the sliced top view. A physical print and hanging load test remain unperformed.
