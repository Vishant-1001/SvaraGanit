"""Safe image decoding, polarity correction, Otsu binarisation and quality measurement."""

from __future__ import annotations

import io
import warnings
from dataclasses import dataclass

import numpy as np
from PIL import Image, UnidentifiedImageError

MAX_BYTES, MAX_PIXELS, WORK_SIZE = 4 * 1024 * 1024, 24_000_000, 1100


class ImageError(ValueError):
    def __init__(self, message: str, code: str) -> None:
        super().__init__(message)
        self.code = code


def image_from_bytes(data: bytes) -> np.ndarray:
    """Decode PNG or JPEG to a greyscale array in [0, 1]. Format is taken from content, not from a file name."""
    if len(data) > MAX_BYTES:
        raise ImageError("The image is larger than 4 MB.", "TOO_LARGE")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data), formats=("PNG", "JPEG")) as im:
                if im.width * im.height > MAX_PIXELS:
                    raise ImageError("The image has too many pixels.", "TOO_LARGE")
                im.load()
                if im.mode in ("RGBA", "LA", "P"):
                    rgba = im.convert("RGBA")
                    bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
                    im = Image.alpha_composite(bg, rgba)
                g = im.convert("L")
                if max(g.size) > WORK_SIZE:
                    g.thumbnail((WORK_SIZE, WORK_SIZE), Image.Resampling.LANCZOS)
                return np.asarray(g, dtype=np.float64) / 255.0
    except ImageError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ImageError("This file is not a readable PNG or JPEG image.", "BAD_IMAGE") from exc


@dataclass
class Binary:
    mask: np.ndarray  # True = ink
    contrast: float  # separation of ink and paper, 0..1
    ambiguity: float  # share of ink-adjacent pixels that sit between ink and paper
    inverted: bool


def otsu(g: np.ndarray) -> float:
    hist, _ = np.histogram(g, bins=256, range=(0, 1))
    p = hist / max(1, hist.sum())
    w = np.cumsum(p)
    mu = np.cumsum(p * (np.arange(256) + 0.5) / 256)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = (mu[-1] * w - mu) ** 2 / (w * (1 - w))
    s = np.nan_to_num(s, nan=0.0, posinf=0.0)
    best = np.flatnonzero(s >= s.max() - 1e-12)
    return float((best.mean() + 1) / 256)


def binarise(gray: np.ndarray) -> Binary:
    g = np.asarray(gray, dtype=np.float64)
    if g.ndim != 2 or g.size == 0 or not np.isfinite(g).all():
        raise ImageError("The image must be a non-empty two-dimensional grid.", "BAD_IMAGE")
    if g.max() > 1.0:
        g = g / 255.0
    t = otsu(g)
    dark = g < t
    if not dark.any() or dark.all():
        return Binary(np.zeros_like(dark), 0.0, 1.0, False)
    border = np.concatenate([dark[0], dark[-1], dark[:, 0], dark[:, -1]])
    inverted = bool(border.mean() > 0.5)  # light ink on a dark page
    ink = ~dark if inverted else dark
    lo, hi = float(np.median(g[ink])), float(np.median(g[~ink]))
    contrast = abs(hi - lo)
    mid = np.abs(g - (lo + hi) / 2) < contrast * 0.3
    ambiguity = float(mid.sum() / max(1, ink.sum()))
    return Binary(ink, contrast, ambiguity, inverted)
