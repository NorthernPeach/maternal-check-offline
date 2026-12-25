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
# These only change the eyelid (anaemia) check.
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


def combine(check, advice, answers, protein_found=False):
    """Photo advice plus answers -> (advice, reasons).

    check: 'strip', 'eyelid' or 'nail'. protein_found: the strip showed any protein.
    A reason is (key, fields), turned into words by the app in the chosen language.
    """
    reasons = []
    keys = warning_keys(answers)
    if keys:
        advice = pipeline.worst(advice, "urgent")
        reasons.append(("why_warning", {"signs": keys}))
    reading = blood_pressure(answers)
    if reading and reading[2] != "invalid":
        top, bottom, level = reading
        shown = {"sys": top, "dia": bottom}
        if level == "severe":
            advice = pipeline.worst(advice, "urgent")
            reasons.append(("why_bp_severe", shown))
        elif level == "high" and check == "strip":
            if protein_found:
                advice = pipeline.worst(advice, "urgent")
                reasons.append(("why_bp_protein", shown))
            else:
                advice = pipeline.worst(advice, "lab")
            reasons.append(("why_bp_high", shown))
    if check == "eyelid":
        if answers.get("pregnant"):
            advice = pipeline.worst(advice, "lab")
            reasons.append(("why_pregnant", {}))
        symptoms = [key for key, _ in ANAEMIA_SIGNS if answers.get(key)]
        if symptoms:
            advice = pipeline.worst(advice, "lab")
            reasons.append(("why_symptoms", {"signs": symptoms}))
    return advice, reasons
