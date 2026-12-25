"""EXPERIMENTAL eyelid and fingernail colour checks.

The eyelid check is carried over from the first anaemia demo. The redness cut-offs
of both are illustrative only: they were not derived from patient data and have no
medical validity. They use the same colour card as the strips.
"""
from dataclasses import dataclass

import numpy as np

from . import pipeline
from .color import to_lab, to_srgb

PALE_BELOW = 30.0       # CIELAB a* of the card-corrected inner eyelid
VERY_PALE_BELOW = 18.0
SPOT = 0.015            # radius of the sampled circle, as a share of photo width
NAIL_PALE_BELOW = 22.0  # CIELAB a* of the card-corrected nail bed (made up, like the above)

ADVICE = {
    "normal": ("No strong signs of pallor",
               "This cannot rule out anaemia. If you feel unwell, get a blood test."),
    "lab": ("A blood test is recommended", "Ask for a haemoglobin test at a clinic."),
    "urgent": ("See a doctor urgently",
               "Please do not wait: visit a clinic or doctor as soon as you can."),
}


@dataclass
class Eyelid:
    seen: tuple         # RGB as photographed
    corrected: tuple    # RGB after card correction
    redness: float
    advice: str         # key of ADVICE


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


def read_spot(image, correction, point):
    """Read the eyelid colour around point = (x, y), as shares of width and height."""
    seen, corrected, (lightness, a, b) = sample_spot(image, correction, point)
    if not (25 < lightness < 88 and a > 4 and -10 < b < 45):
        raise pipeline.Retake("that does not look like inner eyelid, tap another spot")
    advice = "urgent" if a < VERY_PALE_BELOW else "lab" if a < PALE_BELOW else "normal"
    return Eyelid(
        seen=tuple(int(round(v)) for v in seen),
        corrected=tuple(int(round(v)) for v in to_srgb(corrected)),
        redness=float(a),
        advice=advice,
    )


# The nail check says only one of two things: never "normal", never a number.
NAIL_ADVICE = {
    "lab": ("Possible anaemia: get a blood test", "Ask for a haemoglobin test at a clinic."),
    "unsure": ("Not sure: retake the photo",
               "This check cannot say you are fine. If you feel unwell, get a blood test anyway."),
    "urgent": ADVICE["urgent"],
}


@dataclass
class Nail:
    seen: tuple
    corrected: tuple
    redness: float
    advice: str         # key of NAIL_ADVICE: "lab" or "unsure"


def read_nail(image, correction, point, cold_hands=False):
    """Read the nail bed at point. Raises pipeline.Retake when the spot cannot be used."""
    seen, corrected, (lightness, a, b) = sample_spot(image, correction, point)
    if not (45 < lightness < 94 and a > 2 and -10 < b < 38):
        raise pipeline.Retake("that does not look like a nail bed, tap the middle of the nail")
    # Cold hands make nail beds pale for no medical reason, so then it is never a finding.
    advice = "lab" if a < NAIL_PALE_BELOW and not cold_hands else "unsure"
    return Nail(
        seen=tuple(int(round(v)) for v in seen),
        corrected=tuple(int(round(v)) for v in to_srgb(corrected)),
        redness=float(a),
        advice=advice,
    )
