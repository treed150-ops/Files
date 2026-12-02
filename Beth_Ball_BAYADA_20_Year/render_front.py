"""Render the exported pendant meshes from directly above the print bed."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw
import trimesh

from generate import COLOR_NAMES, COLORS

HERE = Path(__file__).resolve().parent
SCALE = 16
MARGIN = 8


def render():
    layers = []
    width = height = 0.0
    for name, color in zip(COLOR_NAMES, COLORS):
        mesh = trimesh.load_mesh(HERE / f"Beth_Ball_Pendant_{name}.stl")
        width = max(width, mesh.bounds[1, 0])
        height = max(height, mesh.bounds[1, 1])
        horizontal = np.flatnonzero(mesh.face_normals[:, 2] > 0.99)
        for triangle in mesh.triangles[horizontal]:
            layers.append((float(triangle[0, 2]), ImageColor.getrgb(color), triangle[:, :2]))

    canvas = Image.new("RGB", (round((width + 2 * MARGIN) * SCALE),
                               round((height + 2 * MARGIN) * SCALE)), "#e5e3df")
    draw = ImageDraw.Draw(canvas)
    for _, color, triangle in sorted(layers, key=lambda face: face[0]):
        points = [((x + MARGIN) * SCALE, (height + MARGIN - y) * SCALE)
                  for x, y in triangle]
        draw.polygon(points, fill=color)
    canvas.resize((canvas.width // 2, canvas.height // 2), Image.Resampling.LANCZOS).save(
        HERE / "Beth_Ball_Pendant_Production_Front.png"
    )


if __name__ == "__main__":
    render()
