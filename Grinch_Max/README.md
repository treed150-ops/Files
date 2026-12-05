# Max for the six-head Grinch ornament

Open [Six_Grinch_Heads_with_Max.3mf](Six_Grinch_Heads_with_Max.3mf) as a project in Bambu Studio to print the full ornament. Max overlaps the two rightmost heads at a similar scale. The shared backing fills the gaps at the join. All six Grinch faces are blank for personalization. The project uses five colors, including golden tan for Max. For a four-slot AMS, map golden tan to the same spool as white.

Open `Max.3mf` for the earlier standalone Max design. The three-color relief is approximately 42 × 47 × 4 mm. Assign white, black, and red to its parts if your slicer does not import the material assignments.

To build the combined ornament locally, use Python 3.12 and your original `6_head_grinch(3).3mf`:

```sh
python -m pip install 'shapely>=2.1,<3' 'trimesh>=4.7,<6' numpy lxml pillow matplotlib
python repair_grinch.py '6_head_grinch(3).3mf' 'Six_Grinch_Heads_with_Max.3mf'
```

Open the generated 3MF as a project in Bambu Studio. It keeps the source printer and filament presets. Check the filament mapping and slice the project before printing.

The original ornament is *Personalized Grinch family Ornament 2–6 heads* by Sh^ts'N'Giggles3d. The generator requires the supplied edition with the “mom” label.
