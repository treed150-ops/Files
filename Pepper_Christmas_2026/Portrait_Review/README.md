# Pepper portrait review

This branch holds the approval previews for the rebuilt portrait. The revised print export is pending approval.

| View | Preview |
| --- | --- |
| Head-on | [Front render, 1600 × 1600](Pepper_Review_Front.png) |
| Oblique | [45° render, 1600 × 1600](Pepper_Review_45_Degree.png) |

The original photo guides the uneven ear drop, eye line, irregular blaze and tapered muzzle. The approved design guides the paws over the bone plaque and the surrounding Christmas elements. The eyes, eyelids, cheeks, nostrils, mouth and toes are features of the sculpted surface. Lighting and shadows in the previews show their depth.

The review mesh retains the 100 mm main circle, 2.4 mm flat backing, 4.5 mm hanging hole, 5.5 mm maximum thickness and white, black, red and green assignments. Both camera views show the same mesh. The angled camera is 45° above the plane of the back.

## Reproduce the review

Use the [review source](Source) to regenerate the geometry and renders.

```sh
python -m pip install 'manifold3d>=3.5.4' 'shapely>=2.1' numpy fonttools
python Source/ornament.py --output review
blender -b -P Source/render.py -- "$(pwd)/review"
```
