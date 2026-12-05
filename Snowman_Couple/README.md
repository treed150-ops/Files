# Snowman Couple Christmas Ornament

A four-color, face-up PLA ornament for the Bambu Lab P2S with a 0.4 mm nozzle. The circular body is 100 mm in diameter, and the full model is 109.6 mm tall with the loop. The back is flat. The 1.8 mm base carries up to 1.2 mm of relief, for a total thickness of 3.0 mm. The side-by-side snowmen, open frame, three frame snowflakes, knit cap, bow, scarves and holly follow the reference. The 12 mm hanging loop has a 6 mm opening and a widened connection to the frame.

| File | Use |
| --- | --- |
| [Customizable 3MF](Snowman_Couple_Customizable.3mf) | Native Bambu Studio text parts with **Name & Name** and **Christmas 2026** |
| [Blank-banner 3MF](Snowman_Couple_Blank_Banner.3mf) | Same ornament with an empty personalization area |
| [Front preview](Snowman_Couple_Front.png) and [angled preview](Snowman_Couple_Angled.png) | Renders of the default print geometry |
| [Parametric source](ornament.py) | Edit wording, size, font and XY placement and regenerate both projects |
| [Four aligned STLs](STL_Color_Groups) | Backup with the default lettering included in the black and red groups |
| [Geometry checks](Geometry_Validation.json) | Dimensions, layer intervals and closed mesh shells |

## Change the names and year in Bambu Studio

1. Install the included [Lobster font](Lobster-Regular.ttf) on your computer and restart Bambu Studio so it can regenerate the same script.
2. Open **Snowman_Couple_Customizable.3mf** as a **project**. In **Prepare → Process → Objects**, expand the ornament. Select **Names**, then right-click it and choose **Edit Text**. The **Text Shape** toolbar button also opens the editor for a selected text part. Replace the wording in the text box.
3. Keep the text center-aligned. Start with size **10–11** for the names and **8** for the year. Reduce the size for longer names and use the text tool’s position handle to center the line on the blank white area. The names can use up to 80 mm of width. Keep the ends clear of the banner edge and keep the lettering off the holly and curved border.
4. Keep **Thickness** at **0.60 mm**, **Embedded depth** at **0.00 mm**, **Angle** at **0°**, and **Operation** at **Part**. The white banner surface is at 2.4 mm, so the top of text placed there is at 3.0 mm. Keep the lettering on that flat surface. **Surround surface** is the mode saved in the template.
5. Use **Return** in the editor, then right-click **Christmas → Edit Text** and change the second line independently. The **Names** and **Christmas** parts use filament **2** and **3**, respectively.
6. Save the project with a new name. Slice it and zoom in on the upper five layers of Preview to check small strokes, counters, and clearance. Long names and thin alternative fonts may require a shorter line, a heavier font, or increased boldness.

## Add text to the blank banner

1. Open **Snowman_Couple_Blank_Banner.3mf** as a project. In **Prepare**, select the ornament. Choose **Top** on the view cube and zoom in on the banner.
2. Open **Text Shape** (the **Ta** icon, which may be in the toolbar overflow). Set Lobster, center alignment and **Part**. Set **Thickness** to **0.60 mm**, **Embedded depth** to **0.00 mm**, and **Angle** to **0°**.
3. Place the text anchor on the upper half of the white banner. If Studio starts with a placeholder part in the middle of the ornament, drag its text anchor onto the banner before entering the names. The names' center is approximately **29.1 mm below the center of the circular body**. On the supplied plate layout the target is **X 128.0, Y 94.1 mm**. Assign the names to **filament 2** in the object list.
4. Exit the text editor and use **Text Shape** again to create a second text part. Place it about **8.0 mm below the names**, at plate **X 128.0, Y 86.1 mm**. Use size **8** and assign it to **filament 3**. Measure these positions again if you move or auto-arrange the ornament.
5. Save the new project and use **Edit Text** on either part when you want to change it. Confirm both pieces sit on the flat 2.4 mm banner and that the sliced model stays within 3.0 mm.

## Print setup

| AMS slot | PLA color | Geometry |
| --- | --- | --- |
| 1 | White | Backing, loop, frame, snow, banner and pom-pom |
| 2 | Black | Top hat, faces and names |
| 3 | Red | Bow, scarves, winter hat, hatband, noses, berries and year |
| 4 | Green | Holly leaves |

Use the included P2S project profile, with **Textured PEI**, **0.12 mm** for all layers, **Arachne** walls and supports off. Print it with its flat back down. Map the four project colors to the corresponding physical AMS slots before printing. The prime tower is enabled.

To use the STL backup, select all four STL files together and import them **as one object with multiple parts**. Keep their relative XYZ positions and assign slots by filename. The STL group geometry includes the example lettering as mesh geometry.

## Regenerate from source

The source runs on Python with the listed packages. Run it from this folder, with the bundled font and profile beside the script.

```sh
python -m pip install 'manifold3d>=3.5.4' 'shapely>=2.1' numpy fonttools
python ornament.py --output export --names "John & Emily" --christmas "Christmas 2027"
```

Run `python ornament.py --help` for separate size, position and font options. XY coordinates are in millimeters relative to the circular body center, with positive Y toward the bow. The source checks both text lines against the banner and nearby decorations. Use the bundled Lobster font for native text metadata. Alternative fonts still work through the source and export as separate mesh parts.

## Verification

Both 3MFs sliced successfully in Bambu Studio 2.9.2.62 for the P2S on a 0.12 mm layer height. Each used four filaments, 25 layers and 29 filament changes with no support toolpaths. The indexed 3MF parts and reimported STL backup were checked for closed edges. The layer profiles were checked for overlapping color area and unsupported area, and the backing remained connected after a 0.8 mm inward offset. Decorative strokes are sized for a 0.4 mm nozzle. Curved tips taper at their ends, and the loaded script was checked in the slicer. I changed the two native text parts independently to “John & Emily” and “Christmas 2027” in Studio, then sliced the edited version at the same 3.0 mm height. Physical fit and print quality have not been tested on a printer.
