"""Photo -> card -> corrected colours -> strip result.

Computer vision and colour correction only; there is no trained model.
"""
from dataclasses import dataclass, field

import cv2
import numpy as np

from .color import delta_e, to_lab, to_linear, to_srgb

PX_PER_MM = 10          # resolution of the flattened card
MAX_SIDE = 2000         # photos are shrunk to this before detection
RING_MM = (0.25, 0.9)   # bare paper is sampled this far outside each patch

# Quality limits, set on the 2026-12-26 photos of the printed MOCK set (one phone).
MIN_CARD_PX = 700       # distance between top markers in the photo
MAX_TILT = 1.35         # ratio of opposite card edges
MIN_SHARPNESS = 20.0    # variance of Laplacian on the flattened card
MIN_WHITE = 90          # brightness of the white patch
MAX_PATCH_GLARE = 0.05  # share of blown-out pixels on any non-white patch
MAX_CARD_GLARE = 0.25   # share of blown-out pixels on the whole card
MAX_OVEREXPOSED = 0.03  # share of card pixels with two or more channels blown out
MAX_PAD_GLARE = 0.15
MAX_GRAY_ERROR = 15.0   # mean colour error (Delta E) left on the gray patches
MAX_FIT_ERROR = 12.0    # same, over all patches
PAD_SEEN = 10.0         # Delta E from the paper for a pad to count as visible
MIN_PADS_SEEN = 4       # fewer visible pads than this: there is no strip
MAX_PAD_SPREAD = 12.0   # pad area mixes two colours: strip not lined up

# Reading limits.
MAX_MATCH = 18.0        # further than this from every chart colour: unsure
MIN_MARGIN = 2.0        # two levels with different advice this close: unsure

ADVICE = {
    "normal": "Normal",
    "unsure": "Unsure — get a lab test",
    "lab": "Get a lab test",
    "urgent": "See a doctor urgently",
}
SEVERITY = ["normal", "unsure", "lab", "urgent"]


def worst(*advices):
    return max(advices, key=SEVERITY.index)


class Retake(Exception):
    """The photo is not good enough to read."""


@dataclass
class Reading:
    analyte: str
    level: str          # chart label, or "unsure"
    advice: str         # key of ADVICE
    nearest: str        # closest chart label, even when unsure
    distance: float
    corrected: tuple    # RGB after card correction
    seen: tuple = None  # RGB as photographed


@dataclass
class Result:
    problem: str = None
    readings: dict = field(default_factory=dict)
    advice: str = None
    gray_error: float = None
    card: np.ndarray = None       # flattened card, RGB
    corrected: np.ndarray = None  # flattened card after correction, RGB
    squares: dict = field(default_factory=dict)  # where each pad was found, mm

    @property
    def ok(self):
        return self.problem is None


def decode(data):
    """Bytes of a JPEG or PNG to an RGB image, or None."""
    if not data:
        return None
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None
    scale = MAX_SIDE / max(image.shape[:2])
    if scale < 1:
        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def marker_dictionary(spec):
    """The card's own four markers, described in card_layout.json ('#' is white)."""
    mats = [np.array([[c == "#" for c in row] for row in spec["bits"][key]], np.uint8)
            for key in spec["markers"]]
    patterns = np.concatenate([cv2.aruco.Dictionary.getByteListFromBits(m) for m in mats])
    return cv2.aruco.Dictionary(patterns, len(mats[0]), 1)


def flatten_card(image, layout):
    """Find the four corner markers and warp the card to a fixed-size image."""
    spec = layout["aruco"]
    params = cv2.aruco.DetectorParameters()
    params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    detector = cv2.aruco.ArucoDetector(marker_dictionary(spec), params)
    corners, ids, _ = detector.detectMarkers(gray)
    seen = [] if ids is None else [int(i) for i in ids.ravel()]
    if any(seen.count(i) > 1 for i in range(4)):
        raise Retake("more than one card in the picture")
    found = {i: c[0] for i, c in zip(seen, corners)}
    if any(i not in found for i in range(4)):
        raise Retake("card not fully visible")

    size = spec["marker_mm"]
    source, target = [], []
    for i, (x, y) in enumerate(spec["markers"].values()):  # top-left, then clockwise
        source.extend(found[i])
        # Corner order: top-left, top-right, bottom-right, bottom-left.
        square = np.array([[x, y], [x + size, y], [x + size, y + size], [x, y + size]])
        target.extend(square * PX_PER_MM)

    centre = [found[i].mean(axis=0) for i in range(4)]
    edge = [np.linalg.norm(centre[i] - centre[(i + 1) % 4]) for i in range(4)]
    if max(edge[0], edge[2]) < MIN_CARD_PX:
        raise Retake("move closer, the card is too small in the photo")
    for a, b in ((0, 2), (1, 3)):
        if max(edge[a], edge[b]) / min(edge[a], edge[b]) > MAX_TILT:
            raise Retake("hold the phone flat above the card")

    matrix, _ = cv2.findHomography(np.array(source), np.array(target))
    width, height = (int(round(v * PX_PER_MM)) for v in layout["card_mm"])
    return cv2.warpPerspective(image, matrix, (width, height), flags=cv2.INTER_LINEAR)


def area(card, x0, y0, x1, y1):
    """Pixels of a rectangle given in millimetres, as an N x 3 array."""
    x0, y0, x1, y1 = (max(0, int(round(v * PX_PER_MM))) for v in (x0, y0, x1, y1))
    return card[y0:y1, x0:x1].reshape(-1, 3)


def size_of(shape):
    """(width, height) in mm of a square {"size"} or a rectangle {"w", "h"}."""
    return (shape["size"], shape["size"]) if "size" in shape else (shape["w"], shape["h"])


def crop(card, shape):
    """Central 60% of a square or rectangle given in millimetres, as an N x 3 array."""
    x, y = shape["x"], shape["y"]
    w, h = size_of(shape)
    return area(card, x + w * 0.2, y + h * 0.2, x + w * 0.8, y + h * 0.8)


def paper_white(*regions):
    """Colour of bare paper; the high percentile ignores a clipped line or edge."""
    return np.percentile(np.concatenate(regions), 70, axis=0)


def patch_white(card, patch):
    """The paper just around one card patch."""
    x, y = patch["x"], patch["y"]
    w, h = size_of(patch)
    near, far = RING_MM
    return paper_white(area(card, x, y - far, x + w, y - near),
                       area(card, x, y + h + near, x + w, y + h + far),
                       area(card, x - far, y, x - near, y + h),
                       area(card, x + w + near, y, x + w + far, y + h))


def pad_white(card, square):
    """The bare strip left and right of one pad (the strip is too narrow above and below)."""
    x, y, s = square["x"], square["y"], square["size"]
    return paper_white(area(card, x - 1.5, y + s * 0.2, x - 0.4, y + s * 0.8),
                       area(card, x + s + 0.4, y + s * 0.2, x + s + 1.5, y + s * 0.8))


def glare_share(pixels):
    return float(np.mean(np.all(pixels >= 250, axis=-1)))


def read_patches(card, layout):
    return np.array([np.median(crop(card, p), axis=0) for p in layout["patches"]])


def balance(rgb, white):
    """Colour relative to the paper beside it, plus a constant term.

    Dividing the light by that of nearby paper removes the colour of the lamp,
    shadows and flash falloff. The result is put back in the camera's sRGB
    encoding, where the constant can absorb lifted or crushed dark colours.
    """
    ratio = to_linear(rgb) / np.maximum(to_linear(white), 0.02)
    encoded = to_srgb(ratio) / 255
    return np.concatenate([encoded, np.ones(encoded.shape[:-1] + (1,))], axis=-1)


def corrected_light(features, matrix):
    """Apply a fitted matrix: balanced colours to reference linear light."""
    return to_linear(np.clip(features @ matrix, 0, 1) * 255)


@dataclass
class Correction:
    matrix: np.ndarray    # 4x3, from balanced colour to reference sRGB (0..1)
    white: np.ndarray     # typical bare paper in this photo, RGB

    def __call__(self, rgb, white=None):
        """Corrected linear light. white: the paper beside these pixels."""
        return corrected_light(balance(rgb, self.white if white is None else white), self.matrix)


def check_card(card, layout):
    """Quality checks. Returns the patch colours and the paper beside each."""
    measured = read_patches(card, layout)
    for patch, value in zip(layout["patches"], measured):
        if patch["name"] == "white" and value.mean() < MIN_WHITE:
            raise Retake("too dark, use more light (not the flash)")
    if glare_share(card.reshape(-1, 3)) > MAX_CARD_GLARE or any(
            glare_share(crop(card, p)) > MAX_PATCH_GLARE
            for p in layout["patches"] if p["name"] != "white"):
        raise Retake("glare on the card, change the angle")
    if np.mean((card >= 253).sum(axis=-1) >= 2) > MAX_OVEREXPOSED:
        raise Retake("too bright, turn the flash off")
    gray = cv2.cvtColor(card, cv2.COLOR_RGB2GRAY)
    if cv2.Laplacian(gray, cv2.CV_64F).var() < MIN_SHARPNESS:
        raise Retake("blurry photo, hold the phone still")
    return measured, np.array([patch_white(card, p) for p in layout["patches"]])


def correct_card(card, layout):
    """Run the checks and return (correction, gray error)."""
    measured, whites = check_card(card, layout)
    reference = to_linear(np.array([p["rgb"] for p in layout["patches"]], dtype=float))
    features = balance(measured, whites)
    matrix, *_ = np.linalg.lstsq(features, to_srgb(reference) / 255, rcond=None)
    errors = delta_e(to_lab(corrected_light(features, matrix)), to_lab(reference))
    grays = [bool(p.get("gray")) for p in layout["patches"]]
    gray_error = float(errors[grays].mean())
    if gray_error > MAX_GRAY_ERROR or errors.mean() > MAX_FIT_ERROR:
        raise Retake("card colours cannot be corrected, avoid shadows and coloured light")
    return Correction(matrix, np.median(whites, axis=0)), gray_error


def find_pads(card, layout):
    """Where the ten pads really lie: the strip is placed by hand, a little off.

    Every pad has a thin printed frame, so this looks for ten square outlines in a
    row, trying a slight tilt too. Pale pads have the same frame as dark ones.
    """
    strip = layout["strip"]
    k = PX_PER_MM
    pads = list(layout["pads"].values())
    size = pads[0]["size"]
    first, last = pads[0]["x"], pads[-1]["x"]
    reach_x, reach_y, tilt = strip["search_x"], strip["search_y"], strip["tilt"]
    left, top = max(0.0, first - reach_x), max(0.0, pads[0]["y"] - reach_y - tilt / 2)
    right, bottom = last + size + reach_x, pads[0]["y"] + size + reach_y + tilt / 2
    region = card[int(top * k):int(bottom * k), int(left * k):int(right * k)]
    gray = cv2.cvtColor(region, cv2.COLOR_RGB2GRAY).astype(np.float32)
    edges = np.minimum(cv2.magnitude(cv2.Sobel(gray, cv2.CV_32F, 1, 0),
                                     cv2.Sobel(gray, cv2.CV_32F, 0, 1)), 150)

    def down(pad, lean):  # how far this pad sits below the left end, mm
        return lean * ((pad["x"] - first) / (last - first) - 0.5) + abs(lean) / 2

    best = None
    for lean in np.arange(-tilt, tilt + 0.01, 0.25):
        template = np.zeros((int((size + abs(lean)) * k) + 4, int((last - first + size) * k) + 4),
                            np.float32)
        for pad in pads:
            x, y = int((pad["x"] - first) * k) + 2, int(down(pad, lean) * k) + 2
            cv2.rectangle(template, (x, y), (x + int(size * k), y + int(size * k)), 1.0, 3)
        _, value, _, where = cv2.minMaxLoc(cv2.matchTemplate(edges, template, cv2.TM_CCOEFF_NORMED))
        if best is None or value > best[0]:
            best = (value, where, float(lean))
    _, (column, row), lean = best
    return {name: {"x": int(left * k) / k + (column + 2) / k + pad["x"] - first,
                   "y": int(top * k) / k + (row + 2) / k + down(pad, lean),
                   "size": size}
            for name, pad in layout["pads"].items()}


def read_pad(card, square, correction):
    """One pad: (as photographed, corrected, Delta E from the paper beside it)."""
    pixels = crop(card, square)
    if glare_share(pixels) > MAX_PAD_GLARE:
        raise Retake("glare on the strip, blot it and change the angle")
    seen = np.median(pixels, axis=0)
    white = pad_white(card, square)
    corrected = correction(seen, white)
    lab = to_lab(corrected)
    spread = np.percentile(delta_e(to_lab(correction(pixels, white)), lab), 85)
    contrast = float(delta_e(lab, to_lab(correction(white, white))))
    return seen, corrected, contrast, float(spread)


def read_strip(card, layout, correction):
    """Every pad's colour. Raises Retake when there is no strip or it is askew."""
    squares = find_pads(card, layout)
    values = {name: read_pad(card, square, correction) for name, square in squares.items()}
    if sum(contrast > PAD_SEEN for _, _, contrast, _ in values.values()) < MIN_PADS_SEEN:
        raise Retake("no strip found, lay the strip on the marked spot")
    if sum(spread > MAX_PAD_SPREAD for _, _, _, spread in values.values()) > 1:
        raise Retake("the strip is not lined up with the marks")
    return squares, {name: (seen, corrected) for name, (seen, corrected, _, _) in values.items()}


def classify(analyte, corrected, levels):
    """Nearest chart colour in Lab space."""
    lab = to_lab(corrected)
    ranked = sorted(
        (float(delta_e(lab, to_lab(to_linear(lv["rgb"])))), i) for i, lv in enumerate(levels))
    distance, best = ranked[0]
    level = levels[best]
    unsure = distance > MAX_MATCH
    if len(ranked) > 1 and not level.get("info"):
        second_distance, second = ranked[1]
        if second_distance - distance < MIN_MARGIN and levels[second]["advice"] != level["advice"]:
            unsure = True
    return Reading(
        analyte=analyte,
        level="unsure" if unsure else level["label"],
        # An "info" pad (pH, specific gravity) is shown but never changes the advice.
        advice="normal" if level.get("info") else "unsure" if unsure else level["advice"],
        nearest=level["label"],
        distance=distance,
        corrected=tuple(int(round(v)) for v in to_srgb(corrected)),
    )


def analyze(image, layout, chart):
    """Full pipeline for one RGB photo."""
    result = Result()
    try:
        result.card = flatten_card(image, layout)
        correction, result.gray_error = correct_card(result.card, layout)
        result.squares, colours = read_strip(result.card, layout, correction)
        for analyte, (seen, corrected) in colours.items():
            reading = classify(analyte, corrected, chart["analytes"][analyte])
            reading.seen = tuple(int(round(v)) for v in seen)
            result.readings[analyte] = reading
    except Retake as problem:
        result.problem = str(problem)
        result.readings = {}
        return result
    result.advice = worst(*(r.advice for r in result.readings.values()))
    result.corrected = to_srgb(correction(result.card)).round().astype(np.uint8)
    return result


def analyze_bytes(data, layout, chart):
    image = decode(data)
    if image is None:
        return Result(problem="this file is not a JPEG or PNG photo")
    return analyze(image, layout, chart)


def outline(card, layout, squares=None):
    """Copy of the flattened card with every sampled area marked."""
    marked = card.copy()
    for shape in [*layout["patches"], *(squares or layout["pads"]).values()]:
        x, y = shape["x"], shape["y"]
        w, h = size_of(shape)
        a = (int((x + w * 0.2) * PX_PER_MM), int((y + h * 0.2) * PX_PER_MM))
        b = (int((x + w * 0.8) * PX_PER_MM), int((y + h * 0.8) * PX_PER_MM))
        cv2.rectangle(marked, a, b, (255, 0, 255), 3)
    return marked
