"""The ten pads of the MOCK URS-10T strips and what each printed strip shows.

The advice per level is a draft: confirm it with a clinician.
"""

# analyte: levels from normal upwards as (label, advice). "info" pads never change the advice.
LEVELS = {
    "leu": [("negative", "normal"), ("large", "lab")],
    "nit": [("negative", "normal"), ("positive", "lab")],
    "uro": [("normal", "normal"), ("++", "lab"), ("+++", "urgent")],
    "pro": [("negative", "normal"), ("+", "lab"), ("++", "urgent"), ("+++", "urgent")],
    "ph": [("5.0", "info"), ("6.0", "info"), ("6.5", "info"), ("7.5", "info")],
    "blo": [("negative", "normal"), ("small", "lab"), ("moderate", "lab"), ("large", "urgent")],
    "sg": [("1.015", "info"), ("1.020", "info"), ("1.025", "info")],
    "ket": [("negative", "normal"), ("trace", "normal"), ("moderate", "lab")],
    "bil": [("negative", "normal"), ("small", "lab"), ("large", "urgent")],
    "glu": [("negative", "normal"), ("++", "lab"), ("++++", "urgent")],
}
NORMAL = {"leu": "negative", "nit": "negative", "uro": "normal", "pro": "negative", "ph": "6.0",
          "blo": "negative", "sg": "1.015", "ket": "negative", "bil": "negative", "glu": "negative"}
# What differs from normal on each printed strip (from the pad colours in the PDF).
SHEET = {
    "S1": {},
    "S2": {"glu": "++", "ket": "trace", "sg": "1.020"},
    "S3": {"glu": "++++", "ket": "moderate", "sg": "1.025", "ph": "5.0"},
    "S4": {"pro": "+"},
    "S5": {"pro": "+++", "sg": "1.020", "ph": "6.5"},
    "S6": {"uro": "++", "pro": "++", "blo": "moderate", "bil": "small", "sg": "1.020", "ph": "6.5"},
    "S7": {"uro": "+++", "blo": "large", "bil": "large", "pro": "+", "sg": "1.025", "ph": "6.5"},
    "S8": {"leu": "large", "nit": "positive", "blo": "small", "ph": "7.5"},
}


def key_for(strip):
    return {**NORMAL, **SHEET[strip]}

SCENARIOS = {
    "S1": "Normal", "S2": "Sugar (moderate)", "S3": "Sugar and ketones (severe)",
    "S4": "Protein (mild)", "S5": "Protein (severe)", "S6": "Protein, blood, liver pigments",
    "S7": "Blood and liver pigments (severe)", "S8": "Urine infection",
}
