# Max for the six-head Grinch ornament

Open [Six_Grinch_Heads_with_Max.3mf](Six_Grinch_Heads_with_Max.3mf) as a project in Bambu Studio to print the full ornament. Max overlaps the two rightmost heads at a similar scale. The shared backing fills the gaps at the join. All six Grinch faces are blank for personalization. The project uses five colors, including golden tan for Max. For a four-slot AMS, map golden tan to the same spool as white.

## P2S with one four-slot AMS 2

Open [Six_Grinch_Heads_with_Max_P2S_One_Swap.3mf](Six_Grinch_Heads_with_Max_P2S_One_Swap.3mf) as a project. It uses the P2S 0.4 mm nozzle profile and 0.20 mm layers. The model is 3.0 mm thick, with a 2.0 mm white backing, 0.6 mm of artwork and white foundation, and 0.4 mm of golden tan over the foundation. The original 3MF is available at the link above.

1. Start with white, black, green, and red PLA. In the send dialog, map project filaments 1–4 to those spools in that order.
2. Check the pause marker at layer 14 in Preview. Layer 13 finishes with white loaded, so the green slot is free at the pause.
3. When the printer pauses, replace green with compatible golden-tan PLA in the same AMS slot. Let the feeder accept it, then resume. The toolpath loads that slot and prints both remaining artwork layers with it.

Bambu Studio 02.09.02.62 sliced this project into 15 layers with four filament assignments and no support paths. The sliced preview shows the last two layers in green because they use the same assignment as the green spool.

## Standalone Max and source

Open `Max.3mf` for the earlier standalone Max design. The three-color relief is approximately 42 × 47 × 4 mm. Assign white, black, and red to its parts if your slicer does not import the material assignments.

To build the combined ornament locally, use Python 3.12 and your original `6_head_grinch(3).3mf`:

```sh
python -m pip install 'shapely>=2.1,<3' 'trimesh>=4.7,<6' numpy lxml pillow matplotlib
python repair_grinch.py '6_head_grinch(3).3mf' 'Six_Grinch_Heads_with_Max.3mf'
```

Open the generated 3MF as a project in Bambu Studio. It keeps the source printer and filament presets. Check the filament mapping and slice the project before printing.

The original ornament is *Personalized Grinch family Ornament 2–6 heads* by Sh^ts'N'Giggles3d. The generator requires the supplied edition with the “mom” label.
