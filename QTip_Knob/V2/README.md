# Oak lid V2 | P2S print guide

Open Wood_Lid_P2S_Print_Plates_V2.3mf as a project in Bambu Studio. Confirm the P2S 0.4 mm preset and choose the actual filament. The assembly file is for viewing the glued position. The STL files contain geometry only.

1. Print plate 1 first. The 30 × 30 × 2.4 mm sample uses the actual knot region. The separate socket and peg gauge should slide together without force. The peg gauge prints tip up, so check the real peg again after removing supports.
2. Plate 2 prints the lid face up and knob peg down. Use 0.12 mm layers, three walls, six top layers and 18% gyroid. Optional adaptive layers down to 0.08 mm on the knob can improve the dome. For wood PLA use a grade rated for 0.4 mm and its own filament preset.
3. Keep normal automatic supports from the bed enabled. Check Preview for a continuous interface under the annular ledge around Z 2.22–2.62 mm and beneath the knob foot at Z 3 mm. The original ledge extends about 3.4 mm beyond the fitting. The teal ring in the review represents this support area. Slicer-generated support follows the varying height and preserves the seat. Do not print with missing perimeter support. Verify the recessed lines in the last two lid layers.
4. Remove support and clean the shoulder and peg. Dry fit on the container before applying a small amount of PLA-compatible adhesive to the peg sides. Press the foot flat and let it cure.

## Measurements in millimeters

| Feature | Source | V2 |
|---|---:|---:|
| Outside X × Y |80.074 × 80.082|80.074 × 80.082|
| Fitting X × Y at Z 1 |73.208 × 73.225|73.208 × 73.225|
| Shoulder elevation |2.221–2.617|2.221–2.617|
| Peak lid height |8.964|8.964|
| Assembled height |24|24|
| Knob head diameter |20|20.007|

The lower geometry is retained below Z 3.9. A full 45° bevel would change the seat. A smooth upper face at the old peak height carries 0.24 deep channels with 0.68–0.83 nominal widths. Typical center spacing is 1.62–2.64. The centered 5 × 3 peg has a 0.35 lead-in. The 5.3 × 3.2 socket leaves 5.764 below it and 0.2 axial clearance.

## Verification

[Checks](checks.txt) lists STL dimensions, connected body counts and intersecting face counts, then six horizontal slice bounds each for the export and reference, followed by reloaded 3MF bounds. The fit coupon intentionally has two solids. All components passed closed-volume and connectivity checks. Bambu Studio toolpaths and physical fit remain untested. The print project contains settings and geometry only.

[Approved renders](../V2_review/README.md) · [Original](../Lid_with_knob.3mf)

To rebuild, run draft.py in ../V2_review followed by release.py here in the same environment.
