import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
SECONDS = 8
TOTAL_FRAMES = FPS * SECONDS

FRAMES_DIR = Path("frames")
FRAMES_DIR.mkdir(exist_ok=True)


def make_panel(idx: int, title: str, bg: tuple, accent: tuple, face_color: tuple) -> Image.Image:
    img = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(img)

    for x in range(0, W, 90):
        draw.line([(x, 0), (x, H)], fill=(255, 255, 255, 20), width=2)
    for y in range(0, H, 90):
        draw.line([(0, y), (W, y)], fill=(255, 255, 255, 20), width=2)

    pad_x, top_y, bot_y = 70, 360, 1520
    draw.rounded_rectangle([pad_x, top_y, W - pad_x, bot_y], radius=36, outline=accent, width=14)

    cx, cy = W // 2, 920
    draw.ellipse([cx - 210, cy - 230, cx + 210, cy + 230], fill=face_color, outline=(25, 25, 35), width=10)
    eye_y = cy - 45
    draw.ellipse([cx - 105, eye_y - 24, cx - 45, eye_y + 24], fill=(25, 25, 35))
    draw.ellipse([cx + 45, eye_y - 24, cx + 105, eye_y + 24], fill=(25, 25, 35))

    if idx == 0:
        draw.arc([cx - 90, cy + 20, cx + 90, cy + 120], 10, 170, fill=(25, 25, 35), width=12)
    elif idx == 1:
        draw.ellipse([cx - 45, cy + 35, cx + 45, cy + 125], fill=(25, 25, 35))
    elif idx == 2:
        draw.line([(cx - 80, cy + 85), (cx + 80, cy + 85)], fill=(25, 25, 35), width=12)
    else:
        draw.arc([cx - 110, cy + 5, cx + 110, cy + 135], 15, 165, fill=(25, 25, 35), width=14)

    font = ImageFont.load_default()
    label = f"{idx + 1}/4  {title}"
    draw.rounded_rectangle([240, 1580, W - 240, 1710], radius=28, fill=accent)
    draw.text((340, 1630), label, fill=(255, 255, 255), font=font)
    return img


def main():
    specs = [
        ("ANGLE 1", (28, 72, 138), (94, 234, 212), (242, 185, 150)),
        ("ANGLE 2", (92, 45, 145), (251, 191, 36), (235, 195, 130)),
        ("ANGLE 3", (22, 101, 96), (244, 114, 182), (248, 205, 175)),
        ("ANGLE 4", (127, 29, 29), (129, 140, 248), (225, 175, 145)),
    ]
    panels = [make_panel(i, *s) for i, s in enumerate(specs)]

    slat_w = 18
    gap_w = 10
    stride = slat_w + gap_w

    for f in range(TOTAL_FRAMES):
        t = f / TOTAL_FRAMES
        phase = (1 - math.cos(2 * math.pi * t)) / 2 * 3.999
        active_idx = int(phase) % 4
        shift = int((phase - int(phase)) * stride)

        canvas = panels[active_idx].copy()
        draw = ImageDraw.Draw(canvas)

        for x in range(-stride, W + stride, stride):
            sx = x + shift
            draw.rectangle([sx, 360, sx + gap_w, 1520], fill=(15, 23, 42))

        canvas.save(FRAMES_DIR / f"frame_{f:04d}.png")

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-framerate",
            str(FPS),
            "-i",
            str(FRAMES_DIR / "frame_%04d.png"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "20",
            "output_4in1.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
