# Beth Ball · BAYADA 20-year hype chain

[![Production pendant viewed from the front](Beth_Ball_Pendant_Production_Front.png)](Beth_Ball_Pendant_Production_Front.png)

The pendant measures 180 × 126.3 × 6.08 mm. The white backing is 4.00 mm thick and prints face up. It has two integrated 10 mm bores with approximately 4.1 mm of surrounding material at the narrowest section.

## Print files

| File | Contents |
| --- | --- |
| [Full project](Beth_Ball_BAYADA_20_Year_Hype_Chain.3mf) | Plate 1 pendant, plate 2 eight gold links and two connectors, plate 3 eight red links and one rear clasp |
| [Pendant only](Beth_Ball_Pendant_Multicolor.3mf) | One assembled four-part object, centered on its plate |
| [Snap-fit test](Hype_Chain_Link_Fit_Test.3mf) | Four complete body-and-gate samples at 0.20, 0.25, 0.30 and 0.35 mm pin-to-socket diametral clearance |
| [White](Beth_Ball_Pendant_White.stl), [red](Beth_Ball_Pendant_Red.stl), [gold](Beth_Ball_Pendant_Gold.stl), [dark gray](Beth_Ball_Pendant_Dark_Gray.stl) | Four STLs in the same coordinate system. Import together as a multipart object to preserve alignment |
| [Link](Hype_Chain_Link.stl), [pendant connector](Hype_Chain_Connector.stl), [rear clasp](Hype_Chain_Quick_Release.stl) | Individual printable body-and-gate pairs at the nominal 0.30 mm clearance |

Open the 3MF as a **project** in Bambu Studio. The slots are **1 White PLA**, **2 Red PLA**, **3 Metallic Gold Silk PLA**, and **4 Dark Gray PLA**. Map them to the corresponding spools in the AMS 2 Pro when sending the job. The project is set up for the Bambu Lab P2S with a 0.4 mm nozzle, 0.16 mm first and subsequent layers, Arachne, three walls, five top and four bottom layers, 15% gyroid, textured PEI, and supports disabled.

## Fit and assembly

1. Print the fit plate with the intended silk gold and red PLA before printing the full chain. In Bambu Studio's top view, the row nearest the front of the bed is 0.20 mm left and 0.25 mm right. The rear row is 0.30 mm left and 0.35 mm right. Keep each gate with its matching body.
2. Flip the flat-printed gate so its split pins face into the sockets. Press it evenly into the recess until seated. Choose a clearance that seats without cracking and holds through repeated opening and closing. The production link uses 0.30 mm. To use another clearance, change the three production calls to `print_pair` in [generate.py](generate.py) and regenerate.
3. With the connector gates removed, feed one connector through each pendant bore. Thread alternating red and gold links onto each connector, starting with red. Use the pull-tab clasp to join the two gold end links at the rear.
4. Check that each connector pivots freely and that the rear tab releases by hand before wearing. The clasp provides manual quick release. Release force and breakaway behavior require physical testing.

## Source and validation

The [approved artwork](Beth_Ball_Front_Preview.svg) is editable. [Outlined artwork](artwork_paths.svg) contains the corresponding font-independent paths. Run the following from this directory with Python 3.12 to regenerate the printable files and production preview.

```sh
python -m pip install manifold3d==3.5.5 numpy==2.5.5 trimesh==5.2.2 svgpathtools==1.7.2 Pillow
python generate.py
python render_front.py
```

All exported meshes passed watertightness and winding checks. The four pendant colors share their interface surfaces and had zero pairwise overlap within numerical tolerance. The backing has only the two attachment bores, and each raised layer is supported by the cross-section underneath it. The 5 × 5 mm connector stock has a 7.07 mm maximum section diagonal through the 10 mm bore. Printed fit and articulation remain to be tested.

Bambu Studio 02.09.02.62 opened and sliced all three projects. It reported no out-of-bed paths or printed supports. The full project used slots 1–4 on the pendant, slot 3 on the gold chain plate, and slot 2 on the red chain plate. The fit-test plate sliced as four gold samples. The P2S preset emitted a non-blocking `T65535` message from its stock end G-code. The gray toolpaths retain the dove’s wings, head, eye, tail feathers, olive branch and five leaves. The production 3MFs contain models and project settings for reslicing.
