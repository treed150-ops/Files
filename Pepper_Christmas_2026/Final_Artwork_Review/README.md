# Pepper Christmas 2026 · Four-color approval proof

[Original approved PNG](Pepper_Original.png) · [Four-color PNG](Pepper_Christmas_2026_Four_Color.png) · [Editable traced SVG](Pepper_Christmas_2026_Artwork.svg) · [Measured checks](Trace_Measurements.json)

![The uploaded original and the four-color conversion at the same scale](Pepper_Comparison.png)

The original PNG is byte-for-byte identical to the approved file in the repository. The conversion uses the uploaded pixels for all artwork contours and lettering. The four SVG layers map to white, black, red, and green in AMS order. Interior white is opaque and the exterior and hanging hole are transparent.

## Simplifications and repairs

| Detail | Treatment |
| --- | --- |
| Eyes | The warm brown irises merge into black. The original white catchlights and lower crescents remain white. |
| Ears, brows and nose | Most gray shading merges into black. Selected areas of the original gray marks become white accents so the ear folds, brows and nose highlight remain visible in the four-color proof. |
| Muzzle, chest and paws | The larger fur marks and toe divisions remain. A local smoothing pass suppresses only fine hair edges, and isolated flecks without a nozzle-sized core were merged into the neighboring color. |
| Tongue and teeth | The original pink tongue maps to red. The white teeth and highlights remain white. |
| Bow, border, nameplate and holly | Red shades merge into one red. The black outlines and original script are traced directly. |
| Snowflakes and trees | The narrow black snowflake and green tree outlines were reinforced by one source pixel where needed, about 0.087 mm. The green shading merges into one green. |
| Outer rim | The bottom of the supplied image clipped the black rim. The local rim curve was continued through the seven missing rows, about 0.61 mm at print scale. The rest of the outside silhouette follows the source. |
| Hanging hole | The opening was normalized to a 4.50 mm circle at the original opening center. Its traced clearance to the outside edge is 4.22 mm at the closest point. |

The main circle is scaled to 100 mm across with uniform XY scale. Traced color regions form a closed partition with no positive-area overlap. A separate render of the SVG agreed with the raster proof at 99.81% of artwork pixels after assigning antialiased edge pixels to their nearest ink.

The 0.45 mm target corresponds to about 5.2 source pixels. The cleanup reassigns 4,351 pixels across all colors, including fine isolated marks and fur-edge pixels. A 0.60 mm round-opening check retains 98.88% of the black area in the name region and 93.20% in the year region. This is a 2D width check. The tapered ends and narrow counters still need verification with Bambu Studio toolpaths for the P2S 0.2 mm nozzle.

## Reproduce the trace

The script uses Python, NumPy, Pillow, SciPy and Shapely 2.1 or later. It reads the original PNG in this directory. Keep intermediate Inkscape renders or 3D exports outside the approval proofs.

```sh
python -m pip install numpy pillow scipy 'shapely>=2.1'
python convert.py
```

Four-color approval is pending. Production geometry and slicing follow approval.
