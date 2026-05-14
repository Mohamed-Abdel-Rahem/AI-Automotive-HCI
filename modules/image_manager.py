# =============================================================================
# image_manager.py — Safe, dynamic image loading with fallback handling
#
# Loads all car images from the legacy "Car phaseII" folder.
# Returns a fallback placeholder instead of None so the rest of the
# application never has to null-check images.
# =============================================================================

import cv2
import os
import logging

from utils.config    import ASSET_DIR, ASSETS_DIR, CAMERA_WIDTH, CAMERA_HEIGHT
from utils.helpers   import safe_imread, make_fallback_image, setup_logger
from utils.constants import (VIEW_FRONT, VIEW_BACK, VIEW_LEFT,
                              VIEW_RIGHT, VIEW_INTERIOR,
                              GENDER_MALE, GENDER_FEMALE)
from utils.config    import LOGS_DIR

_log = setup_logger("image_manager", os.path.join(LOGS_DIR, "errors.log"))

# ── Fallback singleton ────────────────────────────────────────────────────────
_FALLBACK = make_fallback_image(CAMERA_WIDTH, CAMERA_HEIGHT)


def _load(filename: str) -> "cv2.Mat":
    path = os.path.join(ASSET_DIR, filename)
    img  = safe_imread(path)
    return img if img is not None else _FALLBACK


class ImageManager:
    """
    Loads and caches all car images at startup.
    Provides safe access methods that always return a valid image.
    """

    def __init__(self):
        self.car_views: dict[str, list] = {}
        self.gender_images: dict[str, list] = {}
        self.ad_video_path: str = ""
        self._loaded = False

    def load_all(self):
        """Call once at startup to preload everything."""
        self._load_car_views()
        self._load_gender_images()
        self._locate_ad_video()
        self._loaded = True
        _log.info("ImageManager: all assets loaded.")

    # ── Car view images ───────────────────────────────────────────────────────

    def _load_car_views(self):
        view_files = {
            VIEW_FRONT:    ["front1.jpg", "front2.jpg", "front3.jpg", "front4.jpg"],
            VIEW_BACK:     ["back 1.jpg", "back 2.jpg", "back 3.jpg", "back 4.jpg"],
            VIEW_LEFT:     ["left 1.jpg", "left 2.jpg", "left 3.jpg"],
            VIEW_RIGHT:    ["right1.jpg", "right2.jpg", "right3.jpg", "right 4.jpg"],
            VIEW_INTERIOR: [f"interior {i}.jpg" for i in range(1, 15)],
        }
        for view, files in view_files.items():
            images = []
            for f in files:
                img = _load(f)
                images.append(img)
                if img is _FALLBACK:
                    _log.warning(f"Missing asset: {f} — using fallback.")
            self.car_views[view] = images
            _log.info(f"View '{view}': {len(images)} images loaded.")

    # ── Gender-based images ───────────────────────────────────────────────────

    def _load_gender_images(self):
        male_files   = ["man1.jpg", "man2.png"]
        female_files = ["girl1.jpg", "girl2.jpg"]

        self.gender_images[GENDER_MALE]   = [_load(f) for f in male_files]
        self.gender_images[GENDER_FEMALE] = [_load(f) for f in female_files]
        _log.info("Gender images loaded.")

    # ── Advertisement video ───────────────────────────────────────────────────

    def _locate_ad_video(self):
        path = os.path.join(ASSET_DIR, "Honda Car.mp4")
        if os.path.isfile(path):
            self.ad_video_path = path
            _log.info(f"Ad video found: {path}")
        else:
            self.ad_video_path = ""
            _log.warning("Ad video not found.")

    # ── Public accessors ──────────────────────────────────────────────────────

    def get_car_image(self, view: str, index: int) -> "cv2.Mat":
        images = self.car_views.get(view, [])
        if not images:
            return _FALLBACK
        return images[index % len(images)]

    def get_gender_image(self, gender: str, index: int) -> "cv2.Mat":
        images = self.gender_images.get(gender, [])
        if not images:
            return _FALLBACK
        return images[index % len(images)]

    def view_length(self, view: str) -> int:
        return len(self.car_views.get(view, []))

    def gender_length(self, gender: str) -> int:
        return len(self.gender_images.get(gender, []))


# Global singleton
image_manager = ImageManager()
