"""EXPERIMENTAL eyelid, sclera and fingernail colour checks.

The cut-offs (config/tissue.json) are set halfway between printed swatches: they
were not derived from patient data and have no medical validity. They use the
same colour card as the strips.
"""
from dataclasses import dataclass

import numpy as np

from . import config, pipeline
from .color import to_lab, to_srgb

_CUT = config.load_tissue() if config.TISSUE_PATH.exists() else {}
PALE_BELOW = _CUT.get("eyelid_pale_below", 30.0)             # CIELAB a*, card-corrected
VERY_PALE_BELOW = _CUT.get("eyelid_very_pale_below", 18.0)
YELLOW_ABOVE = _CUT.get("sclera_yellow_above", 20.0)         # CIELAB b*
NAIL_PALE_BELOW = _CUT.get("nail_pale_below", 22.0)          # CIELAB a*
SPOT = 0.012            # radius of the sampled circle, as a share of photo width


@dataclass
class Spot:
    seen: tuple         # RGB as photographed
    corrected: tuple    # RGB after card correction
    value: float        # a* (eyelid, nail) or b* (sclera)
    finding: str        # eyelid: normal/pale/very_pale; sclera: white/yellow; nail: pale/unsure


def card_correction(image, layout):
    """The colour correction from the card in the photo. Raises pipeline.Retake."""
    correction, _ = pipeline.correct_card(pipeline.flatten_card(image, layout), layout)
    return correction


def sample_spot(image, correction, point):
    """Median colour around point = (x, y), as shares of width and height.

    Returns (seen, corrected linear light, Lab). Raises pipeline.Retake on glare or shadow.
    """
    height, width = image.shape[:2]
    cx, cy, radius = point[0] * width, point[1] * height, SPOT * width
    ys, xs = np.ogrid[:height, :width]
    pixels = image[(xs - cx) ** 2 + (ys - cy) ** 2 <= radius ** 2]
    usable = (pixels.max(axis=1) >= 35) & (pixels.min(axis=1) < 245)  # no shadow or glare
    if not len(pixels) or usable.mean() < 0.6:
        raise pipeline.Retake("that spot has glare or shadow, tap another one")
    seen = np.median(pixels[usable], axis=0)
    corrected = correction(seen)
    return seen, corrected, to_lab(corrected)


def _spot(seen, corrected, value, finding):
    return Spot(seen=tuple(int(round(v)) for v in seen),
                corrected=tuple(int(round(v)) for v in to_srgb(corrected)),
                value=float(value), finding=finding)


def read_eyelid(image, correction, point):
    """The inner lower eyelid around point = (x, y), as shares of width and height."""
    seen, corrected, (lightness, a, b) = sample_spot(image, correction, point)
    if not (25 < lightness < 97 and a > 2 and -12 < b < 25):
        raise pipeline.Retake("that does not look like inner eyelid, tap another spot")
    finding = "very_pale" if a < VERY_PALE_BELOW else "pale" if a < PALE_BELOW else "normal"
    return _spot(seen, corrected, a, finding)


def read_sclera(image, correction, point):
    """The white of the eye around point: does it look yellow?"""
    seen, corrected, (lightness, a, b) = sample_spot(image, correction, point)
    if not (55 < lightness and -12 < a < 14 and b < 75):
        raise pipeline.Retake("that does not look like the white of the eye, tap another spot")
    return _spot(seen, corrected, b, "yellow" if b > YELLOW_ABOVE else "white")


def read_nail(image, correction, point, cold_hands=False):
    """The nail bed around point. It only ever finds "pale" or says it is not sure."""
    seen, corrected, (lightness, a, b) = sample_spot(image, correction, point)
    if not (40 < lightness < 97 and a > 2 and -12 < b < 25):
        raise pipeline.Retake("that does not look like a nail bed, tap the middle of the nail")
    # Cold hands make nail beds pale for no medical reason, so then it is never a finding.
    return _spot(seen, corrected, a, "pale" if a < NAIL_PALE_BELOW and not cold_hands else "unsure")
