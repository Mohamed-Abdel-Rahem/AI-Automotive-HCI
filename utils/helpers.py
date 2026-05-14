# =============================================================================
# helpers.py — Shared utility functions
# =============================================================================

import cv2
import os
import time
import logging
import numpy as np


def safe_imread(path: str) -> np.ndarray | None:
    """Load an image safely. Returns None (not a crash) if missing."""
    if not os.path.isfile(path):
        logging.warning(f"Image not found: {path}")
        return None
    img = cv2.imread(path)
    if img is None:
        logging.warning(f"cv2.imread failed for: {path}")
    return img


def make_fallback_image(width: int = 640, height: int = 480,
                        text: str = "Image Not Found") -> np.ndarray:
    """Return a dark placeholder image with centred text."""
    img = np.zeros((height, width, 3), dtype=np.uint8)
    img[:] = (30, 30, 30)
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), _ = cv2.getTextSize(text, font, 0.8, 2)
    x = (width - tw) // 2
    y = (height + th) // 2
    cv2.putText(img, text, (x, y), font, 0.8, (80, 80, 80), 2)
    return img


def overlay_alpha(base: np.ndarray, overlay: np.ndarray,
                  alpha: float, x: int = 0, y: int = 0) -> np.ndarray:
    """Blend overlay onto base at position (x, y) with given alpha."""
    h, w = overlay.shape[:2]
    bh, bw = base.shape[:2]
    x2, y2 = min(x + w, bw), min(y + h, bh)
    ow, oh = x2 - x, y2 - y
    if ow <= 0 or oh <= 0:
        return base
    roi = base[y:y2, x:x2].astype(np.float32)
    ov  = overlay[:oh, :ow].astype(np.float32)
    blended = cv2.addWeighted(roi, 1 - alpha, ov, alpha, 0)
    base[y:y2, x:x2] = blended.astype(np.uint8)
    return base


def draw_text_with_bg(img: np.ndarray, text: str, pos: tuple,
                      font_scale: float = 0.55, thickness: int = 1,
                      text_color=(255, 255, 255), bg_color=(0, 0, 0),
                      bg_alpha: float = 0.5, padding: int = 4) -> None:
    """Draw text with a semi-transparent background rectangle."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    x, y = pos
    x1 = x - padding
    y1 = y - th - padding
    x2 = x + tw + padding
    y2 = y + baseline + padding
    # clamp to image bounds
    h, w = img.shape[:2]
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(w, x2), min(h, y2)
    if x2 > x1 and y2 > y1:
        sub = img[y1:y2, x1:x2].astype(np.float32)
        bg  = np.full_like(sub, bg_color, dtype=np.float32)
        blended = cv2.addWeighted(sub, 1 - bg_alpha, bg, bg_alpha, 0)
        img[y1:y2, x1:x2] = blended.astype(np.uint8)
    cv2.putText(img, text, (x, y), font, font_scale, text_color, thickness,
                cv2.LINE_AA)


def clamp(value, lo, hi):
    return max(lo, min(hi, value))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * clamp(t, 0.0, 1.0)


def current_time() -> float:
    return time.time()


def setup_logger(name: str, log_file: str,
                 level=logging.DEBUG) -> logging.Logger:
    """Create a file logger that doesn't pollute the root logger."""
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:          # avoid duplicate handlers on re-import
        return logger
    logger.setLevel(level)
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(level)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s",
                            datefmt="%Y-%m-%d %H:%M:%S")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger
