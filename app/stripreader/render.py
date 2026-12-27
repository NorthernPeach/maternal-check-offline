"""Draws the card, and simulated photos for testing without one."""
import cv2
import numpy as np

from . import pipeline
from .color import to_linear, to_srgb
from .sheet import key_for

LIGHTS = {
    "daylight": (1.0, 1.0, 1.0),
    "lamp": (1.0, 0.78, 0.52),
    "shade": (0.68, 0.84, 1.0),
}
PHOTO = (1600, 1200)            # width, height of a simulated photo
CARD_LEFT, CARD_WIDTH = 50, 1500
NAIL_MM = (163.0, 41.0)         # middle of the drawn nail, on the finger rest


def draw_card(layout, px_per_mm, guides=True):
    """The card as an RGB image. guides draws the strip slot."""
    s = px_per_mm
    width, height = (int(round(v * s)) for v in layout["card_mm"])
    card = np.full((height, width, 3), 255, np.uint8)
    spec = layout["aruco"]
    dictionary = pipeline.marker_dictionary(spec)
    side = int(round(spec["marker_mm"] * s))
    for index, (x, y) in enumerate(spec["markers"].values()):
        marker = cv2.aruco.generateImageMarker(dictionary, index, side)
        x0, y0 = int(round(x * s)), int(round(y * s))
        card[y0:y0 + side, x0:x0 + side] = marker[..., None]
    for patch in layout["patches"]:
        x0, y0 = int(round(patch["x"] * s)), int(round(patch["y"] * s))
        w, h = (int(round(v * s)) for v in pipeline.size_of(patch))
        card[y0:y0 + h, x0:x0 + w] = patch["rgb"]
    if guides:
        x, y, w, h = (int(round(v * s)) for v in layout["strip"]["box"])
        cv2.rectangle(card, (x, y), (x + w, y + h), (40, 40, 60), max(1, int(s * 0.3)))
    return card


def draw_strip(card, layout, chart, levels, s, shift=(0.3, -0.4)):
    """Lays a strip with the given levels on the card, a little off the slot."""
    x, y, w, h = layout["strip"]["box"]
    dx, dy = shift
    a, b = (int((x + dx) * s), int((y + dy) * s)), (int((x + w + dx) * s), int((y + h + dy) * s))
    card[a[1]:b[1], a[0]:b[0]] = (252, 252, 251)
    for name, pad in layout["pads"].items():
        colour = next(lv["rgb"] for lv in chart["analytes"][name] if lv["label"] == levels[name])
        p = (int((pad["x"] + dx) * s), int((pad["y"] + dy) * s))
        q = (int((pad["x"] + pad["size"] + dx) * s), int((pad["y"] + pad["size"] + dy) * s))
        cv2.rectangle(card, p, q, [int(v) for v in colour], -1)
        cv2.rectangle(card, p, q, (135, 135, 130), max(2, int(s * 0.3)))


def simulate_photo(layout, chart, levels="S1", light="daylight", seed=1, strip=True):
    """A drawn scene: card plus strip. levels: a printed strip name or {pad: level}."""
    s = 20
    card = draw_card(layout, s)
    if strip:
        draw_strip(card, layout, chart, key_for(levels) if isinstance(levels, str) else levels, s)
    return shoot(card, light, seed)


def _card_quad(layout, top):
    height = CARD_WIDTH * layout["card_mm"][1] / layout["card_mm"][0]
    return np.float32([[CARD_LEFT, top + 8], [CARD_LEFT + CARD_WIDTH, top],
                       [CARD_LEFT + CARD_WIDTH + 6, top + height + 4], [CARD_LEFT - 4, top + height]])


def _place(photo, card, layout, top):
    """Warp the card into the photo, slightly tilted."""
    # Shrink first so the warp does not alias.
    shrink = CARD_WIDTH / card.shape[1]
    small = cv2.resize(card, None, fx=shrink, fy=shrink, interpolation=cv2.INTER_AREA)
    h, w = small.shape[:2]
    matrix = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]),
                                         _card_quad(layout, top))
    cv2.warpPerspective(small, matrix, PHOTO, dst=photo, borderMode=cv2.BORDER_TRANSPARENT)
    return photo


def _table():
    return np.full((PHOTO[1], PHOTO[0], 3), (150, 118, 88), np.uint8)


def shoot(card, light="daylight", seed=1, layout=None):
    """A simulated camera: the card on a table, under a light."""
    layout = layout or {"card_mm": [card.shape[1], card.shape[0]]}
    return _light(_place(_table(), card, layout, 320), light, seed)


EYE_POINT = (800 / 1600, 452 / 1200)     # inner eyelid in every simulated eye
SCLERA_POINT = (625 / 1600, 270 / 1200)  # white of that eye


def simulate_eye(layout, tissue, swatches, light="daylight", seed=1, sclera="white"):
    """A drawn eye with its lower eyelid pulled down, above the card.

    tissue: normal, mild, moderate or severe; sclera: white or yellow;
    swatches: the colours in config/tissue.json.
    """
    photo = np.full((PHOTO[1], PHOTO[0], 3), (196, 146, 120), np.uint8)  # skin
    cv2.ellipse(photo, (800, 340), (330, 140), 0, 0, 360, swatches["eyelid"][tissue], -1)
    cv2.ellipse(photo, (800, 270), (310, 115), 0, 0, 360, swatches["sclera"][sclera], -1)
    cv2.circle(photo, (800, 258), 96, (98, 62, 42), -1)
    cv2.circle(photo, (800, 258), 42, (24, 18, 16), -1)
    return _light(_place(photo, draw_card(layout, 20), layout, 600), light, seed)


def nail_point(layout):
    """Where the drawn nail lands in a simulated photo, as shares of width and height."""
    w, h = layout["card_mm"]
    matrix = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]),
                                         _card_quad(layout, 320))
    x, y = cv2.perspectiveTransform(np.float32([[NAIL_MM]]), matrix)[0][0]
    return float(x) / PHOTO[0], float(y) / PHOTO[1]


def simulate_nail(layout, tissue, swatches, light="daylight", seed=1):
    """A drawn finger lying on the card's finger rest, nail up. tissue: normal or pale."""
    s = 20
    card = draw_card(layout, s)
    x, y = (int(v * s) for v in NAIL_MM)
    cv2.ellipse(card, (x, y + 6 * s), (8 * s, 16 * s), 0, 0, 360, (214, 165, 140), -1)  # finger
    cv2.ellipse(card, (x, y), (5 * s, 7 * s), 0, 0, 360, swatches["nail"][tissue], -1)
    return shoot(card, light, seed, layout)


def _light(photo, light, seed):
    linear = to_linear(photo) * np.array(LIGHTS[light]) * 0.85 + 0.004
    noise = np.random.default_rng(seed).normal(0, 1.2, photo.shape)
    return np.clip(to_srgb(linear) + noise, 0, 255).astype(np.uint8)


def to_jpeg(rgb, quality=92):
    ok, data = cv2.imencode(".jpg", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR),
                            [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise ValueError("could not encode the image")
    return data.tobytes()
