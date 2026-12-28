# Corner organizer · Phase 1 Rev C

**Visual approval only · Black PETG · All dimensions in mm**

Two continuous loops surround each tier. The top of the upper loop is 50 above the deck. The lower loop is centered at 25. Both follow the same rounded path, including the rear corner and both front returns.

| Angled | Front |
|---|---|
| ![Angled](Angle.jpg) | ![Front](Front.jpg) |
| Rear | Top |
| ![Rear](Rear.jpg) | ![Top](Top.jpg) |
| Rail close-up | Exploded assembly |
| ![Upright](Joint.jpg) | ![Assembly](Exploded.jpg) |

The upper loop hides the lower one in a straight overhead view. The exploded view separates the two, showing the long stems that nest inside the lower sleeves.

## Comparison with the original photograph

| Visible in the supplied photo | Rev C |
|---|---|
| The black front band arcs across the bottles. A thin rim follows the deck edge. | Two rounded rails echo the curve. The additional band at 25 sits higher than the photographed deck rim. It adds a visible horizontal line across bottle labels. |
| The front has slender vertical ties, including a close pair at the lower shelf center. | The two front ties stay farther apart at Rev B's mounting points. Four more uprights support the straight sides. |
| The frame has two loaded tiers and thin metal supports. Products partly obscure the rear. | Three identical open tiers use Ø20 structural posts. Both rails fully enclose the perimeter, including the obscured rear run. |

The photo does not clearly establish a separate mid-height rail. Its height here follows the requested 25 centerline. The private bathroom photo is not included in the public repository.

## Connection and removal

![Rail heights and section](Section.png)

Place the lower loop on a loose shelf. Pass the six upper stems through the sleeves and deck, then slide the Rev B clips outward from underneath into the stud grooves. The upper shoulders seat on the sleeves. Remove the clips toward the inside to separate the loops. Unstack higher tiers first. No glue or visible rail splices are required.

The 5 × 6 upper band and 5 × 5 lower band have 1.4 radius edges on their main runs. Local guides follow the two outer posts. The 0.30 per-side sleeve clearance is provisional. The [original test piece](https://github.com/treed150-ops/Files/blob/main/Corner_Organizer/Phase1/Fit.stl) still applies to the unchanged structural connectors. It cannot verify the new sleeves or the deck clips.

## Print assessment

- **Bridge risk.** Upright centers are 107 apart on the straight runs. The curved front spans about 122 along the rail, and each side transition runs about 136 along a 97 chord. An unsupported strand across those endpoints would cut inside the curve. A single upside-down assembly would need extensive support under the second band.
- **Proposed orientation.** Print each loop separately with its top face on textured PEI. Stems and sleeves grow vertically. Print the clips flat. Use the 0.6 nozzle and start with 0.24 layers. The 2.2 flat contact strip is narrow. An 8 outer brim gives a total envelope under 221 × 221 on the P2S. Keep the brim and supports clear of the bores.
- **Finish and strength.** Check the slicer for local support under the guide lips, upper upright junctions, edge rounds and stud ends. Keep support contact off the visible spans. Inspect the 1.3 sleeve walls for two continuous extrusion lines. Check stem roots for layer separation during removal. This orientation has not been physically tested.

## Verified geometry and open tests

The modeled assembly measures 205 × 205 × 535 with a maximum front span of 272. Deck surfaces are at 25, 255 and 485. The three reinforced decks, drains, posts, structural keys and pins retain Rev B geometry. The mesh check found no overlap over 0.001 cubic mm involving the new loops or clips. Before release, test six-point alignment, sleeve fit, clip retention, repeated removal, loaded deflection and stability. Visual and connector approvals are pending.

## Review source

Use Python 3.12 with manifold3d 4, trimesh 5, NumPy, SciPy, Shapely and Matplotlib. Run model.py, validate.py, spans.py and section.py, then blender -b -P render.py with Blender 4.3. The temporary scene uses /tmp/revC.json. The scripts generate review geometry and illustrations only.
