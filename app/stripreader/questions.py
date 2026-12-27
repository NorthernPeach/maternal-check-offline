"""The questions asked before a photo, and how answers change the advice.

These rules are a draft: confirm them with a clinician.
"""
from . import pipeline

# (key, label). Any warning sign means urgent, whatever the photo shows.
WARNING_SIGNS = [
    ("headache", "Severe headache or blurred vision"),
    ("rib_pain", "Pain under the ribs"),
    ("swelling", "Sudden swelling of the face or hands"),
    ("fainting", "Fainting, chest pain, or breathless at rest"),
]
# Anaemia signs: they raise the advice to a blood test.
ANAEMIA_SIGNS = [
    ("tired", "Unusually tired or weak"),
    ("dizzy", "Often dizzy"),
    ("periods", "Heavy periods"),
]

# Blood pressure in mmHg, the usual pregnancy cut-offs: confirm with a clinician.
BP_HIGH = (140, 90)      # either number at or above: high
BP_SEVERE = (160, 110)   # either number at or above: very high
BP_LIMITS = ((60, 260), (30, 160))  # numbers outside these are typing mistakes


def warnings_reported(answers):
    return [label.lower() for key, label in WARNING_SIGNS if answers.get(key)]


def warning_keys(answers):
    return [key for key, _ in WARNING_SIGNS if answers.get(key)]


def blood_pressure(answers):
    """(top, bottom, level): level is 'ok', 'high', 'severe' or 'invalid'; None if not entered."""
    top, bottom = answers.get("bp_sys"), answers.get("bp_dia")
    if not top or not bottom:
        return None
    top, bottom = int(top), int(bottom)
    inside = all(low <= value <= high for value, (low, high) in zip((top, bottom), BP_LIMITS))
    if not inside or top <= bottom:
        return top, bottom, "invalid"
    if top >= BP_SEVERE[0] or bottom >= BP_SEVERE[1]:
        return top, bottom, "severe"
    if top >= BP_HIGH[0] or bottom >= BP_HIGH[1]:
        return top, bottom, "high"
    return top, bottom, "ok"


def urgent_from_answers(answers):
    reading = blood_pressure(answers)
    return bool(warnings_reported(answers)) or bool(reading and reading[2] == "severe")


def found_in_urine(levels):
    """Which kinds of finding the strip shows. levels: {pad: level read}."""
    def shows(pad, *normal):
        return levels.get(pad) not in (None, "unsure", "negative", *normal)
    kinds = []
    if shows("pro"):
        kinds.append("protein")
    if shows("glu"):
        kinds.append("glucose")
    if shows("ket", "trace"):
        kinds.append("ketones")
    if shows("leu") or shows("nit"):
        kinds.append("infection")
    if shows("uro", "normal") or shows("blo") or shows("bil"):
        kinds.append("pigments")
    return kinds


def conclude(answers, strip=None, eyelid=None, sclera=None, nail=None):
    """One result from the answers and the three checks -> (advice, reasons).

    strip: (advice, {pad: level}); eyelid: "normal"/"pale"/"very_pale";
    sclera: "white"/"yellow" (optional); nail: "pale"/"unsure". None = not done.
    A reason is (key, fields) for the app to word. The most serious come first.
    """
    found = []  # (advice, key, fields)

    keys = warning_keys(answers)
    if keys:
        found.append(("urgent", "why_warning", {"signs": keys}))

    kinds = []
    if strip:
        advice, levels = strip
        kinds = found_in_urine(levels)
        for kind in kinds:
            # The strip's own advice is the worst of its pads, so it goes with the findings.
            found.append((advice if advice != "unsure" else "lab", "why_" + kind, {}))
        if not kinds and advice != "normal":
            found.append(("unsure", "why_unsure", {}))

    reading = blood_pressure(answers)
    if reading and reading[2] != "invalid":
        top, bottom, level = reading
        shown = {"sys": top, "dia": bottom}
        if level == "severe":
            found.append(("urgent", "why_bp_severe", shown))
        elif level == "high":
            if "protein" in kinds:
                found.append(("urgent", "why_bp_protein", {}))
            found.append(("lab", "why_bp_high", shown))

    if eyelid == "very_pale":
        found.append(("urgent", "eye_very_pale", {}))
    elif eyelid == "pale":
        found.append(("lab", "eye_pale", {}))
    if sclera == "yellow":
        found.append(("urgent", "eye_yellow", {}))
    if nail == "pale":
        found.append(("lab", "why_nail", {}))

    if answers.get("pregnant"):
        found.append(("lab", "why_pregnant", {}))
    symptoms = [key for key, _ in ANAEMIA_SIGNS if answers.get(key)]
    if symptoms:
        found.append(("lab", "why_symptoms", {"signs": symptoms}))

    total = pipeline.worst("normal", *(advice for advice, _, _ in found))
    if strip is None or eyelid is None or nail is None:
        # Something was not looked at, so this can never come out as "normal".
        total = pipeline.worst(total, "unsure")
        found.append(("unsure", "why_incomplete", {}))
    found.sort(key=lambda item: -pipeline.SEVERITY.index(item[0]))
    reasons = [(key, fields) for _, key, fields in found]
    return total, reasons or [("why_clear", {})]
