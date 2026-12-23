# Christmas lighthouse | Design review 01

Review Front, Angled, Rear and Exploded before production. These are shaded height fields with simulated edge rounding. Exploded separates the parts for identification and mixes front and angled views. The flat white back includes the integrated loop. The 120 mm circle excludes projecting details. Nominal maximum height is 6 mm.

## Fit check

Print Alignment_Fit_Coupon.stl as supplied in PLA on textured PEI using a 0.4 mm nozzle, 0.20 mm first layer and 0.12 mm subsequent layers. Both pieces lie on the bed. Use Arachne, three walls, no supports, no ironing. Cool fully and dry fit the key with the round end toward the round pocket end. It should drop in without force. The pocket is 0.20 mm larger per side and 0.60 mm deep. With the key seated dry it projects 0.68 mm. A 0.12 mm adhesive bed would raise that to 0.80 mm. The coupon tests lateral clearance only. Record any binding or rocking.

## Proposed assembly

1. Landscape with backing, tower and trees uses white, light blue, gray and green.
2. Seat the lantern with rays and the cottage with fence on the landscape. These parts use black, yellow, white and brown.
3. Fit the four tower swags from top to bottom, then the gable wreath and finally the outer vine with bow. These use green, red, white and brown.

Dry fit everything before bonding. After fit is confirmed, use a thin layer of PLA-compatible adhesive away from edges and let cure flat according to the adhesive instructions.

## Source and limits

Run python relief.py with NumPy, Shapely 2 and opencv-python-headless. Run python coupon.py with trimesh, manifold3d, mapbox-earcut, NumPy and Shapely. XY uses 8.5 drawing units per mm. Relief heights use mm.

The nine projected footprints each form one polygon after a 0.05 drawing-unit buffer. This does not verify joint strength. Production pockets, solids, material partitions, plate layouts and slicing remain pending visual approval. Only the coupon is an STL. No production print has been tested.
