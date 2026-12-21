# Oak lid V2 | Design review only

Reference [original 3MF](../Lid_with_knob.3mf) at c76ab21. Dimensions in mm.

| Measurement | Original | Draft |
|---|---:|---:|
| Outside X × Y |80.0736 × 80.0816|80.0736 × 80.0816|
| Fitting X × Y at 1 above bed |73.2078 × 73.2250|same|
| Seat height at radii 36.8–39.7 |2.221–2.617|same|
| Lid height at highest grain point |8.964|8.964|
| Overall height |24|24|
| Knob head diameter |20|20.007|

The original is irregular. The new face uses the old peak height, so more material sits above the seat than at the old grain valleys. The original lower mesh is retained below 3.9. The upper sidewall transitions to a smooth oval matching the measured bounds. The knob foot is blended to the new face. A centered 5 × 3 peg with 0.35 lead-in seats in a 5.3 × 3.2 bore. Allow 0.15 radial clearance and 0.2 axial clearance for adhesive.

![Assembly](Assembly.png)
![Face](Top.png)
![Bottom](Underside.png)
![Section](Section.png)

Teal represents temporary support. A full bevel would consume the flat seat or extend beyond the outside diameter. The illustrated level ring leaves variable gaps. Use a conforming interface under the lip for plate preparation. Check the knob foot for local support with the peg down. No physical fit or slice validation yet.

The new rounded channels are 0.68–0.83 wide and 0.24 deep with fades at the rim and mounting pad. At 0.12 layers the depth spans two increments. Check toolpaths with a 0.4 nozzle before release. Color and shading are illustrative.

Run draft.py then render.py from this folder with Python, numpy, scipy, trimesh, manifold3d, lxml, pymeshlab, vtk and Pillow. Intermediate meshes go to /tmp. The log records spacing percentiles, bounds, volume checks and intersecting face counts. Coupon solids are preliminary.
