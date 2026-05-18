import json

import math

import os

import cv2

import numpy as np





BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OUT_DIR = os.path.join(BASE_DIR, "dataset", "phase_iv_videos")

KINDS = ["gesture", "object", "laser"]

SHAPES = ["circle", "square", "triangle", "zigzag"]





def shape_points(shape, n=70):

    if shape == "circle":

        return [

            (0.5 + 0.28 * math.cos(2 * math.pi * i / n),

             0.5 + 0.28 * math.sin(2 * math.pi * i / n))

            for i in range(n)

        ]

    if shape == "square":

        base = [(0.25, 0.25), (0.75, 0.25), (0.75, 0.75), (0.25, 0.75), (0.25, 0.25)]

    elif shape == "triangle":

        base = [(0.5, 0.2), (0.8, 0.75), (0.2, 0.75), (0.5, 0.2)]

    else:

        base = [(0.2, 0.3), (0.35, 0.7), (0.5, 0.3), (0.65, 0.7), (0.8, 0.3)]

    points = []

    for a, b in zip(base[:-1], base[1:]):

        for i in range(max(1, n // (len(base) - 1))):

            t = i / max(1, n // (len(base) - 1))

            points.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))

    return points[:n]





def draw_video(path, kind, shape, variant):

    width, height = 640, 480

    fps = 10

    seconds = 6 + (variant % 5)

    frame_count = fps * seconds

    points = shape_points(shape, frame_count)

    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    trail = []

    for i, p in enumerate(points):

        frame = np.zeros((height, width, 3), dtype=np.uint8)

        frame[:] = (18, 22, 26)

        x, y = int(p[0] * width), int(p[1] * height)

        trail.append((x, y))

        color = (0, 255, 170) if kind == "gesture" else (255, 220, 80) if kind == "object" else (0, 0, 255)

        for j in range(1, len(trail)):

            cv2.line(frame, trail[j - 1], trail[j], color, 2)

        radius = 9 if kind == "object" else 5

        cv2.circle(frame, (x, y), radius, color, -1)

        cv2.putText(frame, f"{kind} {shape} #{variant}", (18, 34),

                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (230, 230, 230), 2, cv2.LINE_AA)

        writer.write(frame)

    writer.release()

    return seconds





def main():

    os.makedirs(OUT_DIR, exist_ok=True)

    manifest = []

    for kind in KINDS:

        for i in range(10):

            shape = SHAPES[i % len(SHAPES)]

            name = f"{kind}_{i + 1:02d}_{shape}.mp4"

            path = os.path.join(OUT_DIR, name)

            seconds = draw_video(path, kind, shape, i)

            manifest.append({

                "file": os.path.relpath(path, BASE_DIR).replace("\\", "/"),

                "type": kind,

                "shape": shape,

                "duration_seconds": seconds,

            })

    with open(os.path.join(OUT_DIR, "manifest.json"), "w", encoding="utf-8") as f:

        json.dump({"videos": manifest}, f, indent=2)

    print(f"Generated {len(manifest)} videos in {OUT_DIR}")





if __name__ == "__main__":

    main()

