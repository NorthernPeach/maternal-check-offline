"""Phone web page:  streamlit run app.py"""
import base64
import datetime
import hashlib
import time

import cv2
import streamlit as st

import poster
from stripreader import anaemia, config, pipeline, questions, sheet, text
from stripreader.render import (EYE_POINT, LIGHTS, SCLERA_POINT, nail_point, simulate_eye,
                                simulate_nail, simulate_photo, to_jpeg)

APP_NAME = "Maternal Check"  # change when the team picks a name

# Our own camera button. Streamlit's upload button can open a file picker that
# ignores the "use the camera" setting, so phones showed the gallery instead.
# The photo is shrunk to 2000 px on the phone before it is sent. One button per
# language, because its words live inside the component.
CAMERA_CSS = """label { display:flex; align-items:center; justify-content:center; min-height:48px;
  border-radius:999px; background:#B8324C; color:#fff; font:700 1rem sans-serif; cursor:pointer; }
input { position:absolute; width:1px; height:1px; opacity:0; }
label:focus-within { outline:3px solid #EFB0BB; }"""
CAMERA_JS = """export default function({parentElement, setTriggerValue}) {
  const input = parentElement.querySelector('input');
  const text = parentElement.querySelector('span');
  const sending = parentElement.querySelector('label').dataset.sending;
  const idle = text.textContent;
  input.onchange = async () => {
    const file = input.files[0];
    if (!file) return;
    text.textContent = sending;
    const url = URL.createObjectURL(file);
    try {
      const photo = new Image();
      photo.src = url;
      await photo.decode();
      const scale = Math.min(1, 2000 / Math.max(photo.naturalWidth, photo.naturalHeight));
      const canvas = document.createElement('canvas');
      canvas.width = Math.round(photo.naturalWidth * scale);
      canvas.height = Math.round(photo.naturalHeight * scale);
      const context = canvas.getContext('2d');
      context.imageSmoothingQuality = 'high';
      context.drawImage(photo, 0, 0, canvas.width, canvas.height);
      setTriggerValue('photo', canvas.toDataURL('image/jpeg', 0.92));
    } catch (error) {
      setTriggerValue('photo', 'unreadable');
    }
    URL.revokeObjectURL(url);
    input.value = '';
    text.textContent = idle;
  };
}"""
CAMERA_BUTTONS = {
    lang: st.components.v2.component(
        f"camera_button_{lang}",
        html=f'<label data-sending="{text.tr(lang, "camera_sending")}">'
             f'<input type="file" accept="image/*" capture="environment">'
             f'<span>{text.tr(lang, "camera_label")}</span></label>',
        css=CAMERA_CSS, js=CAMERA_JS)
    for lang in text.LANGUAGES}

# A photo you can tap; reports the spot as shares of width and height.
TAP_PHOTO = st.components.v2.component(
    "tap_photo",
    html='<div class="tap"><img alt="Your photo"><span></span></div>',
    css=""".tap { position:relative; line-height:0; }
.tap img { width:100%; border-radius:14px; cursor:crosshair; touch-action:manipulation; }
.tap span { position:absolute; width:3%; aspect-ratio:1; border:2px solid #fff; border-radius:50%;
  box-shadow:0 0 4px #000; transform:translate(-50%,-50%); pointer-events:none; display:none; }""",
    js="""export default function({data, parentElement, setStateValue}) {
  const img = parentElement.querySelector('img');
  const ring = parentElement.querySelector('span');
  const place = (p) => {
    ring.style.display = p ? 'block' : 'none';
    if (p) { ring.style.left = p[0] * 100 + '%'; ring.style.top = p[1] * 100 + '%'; }
  };
  img.src = data.src;
  place(data.point);
  img.onclick = (event) => {
    const box = img.getBoundingClientRect();
    const point = [(event.clientX - box.left) / box.width, (event.clientY - box.top) / box.height];
    place(point);
    setStateValue('point', point);
  };
}""",
)

st.set_page_config(page_title=APP_NAME, page_icon="\U0001FA78", layout="centered")
state = st.session_state
state.setdefault("page", "home")
state.setdefault("answers", {})
state.setdefault("lang", "en")
state.setdefault("found", {})   # what each check found, by step
state.setdefault("taps", {})    # tapped spots, by photo

STEPS = ["questions", "urine", "eyelid", "nail", "result"]
NEXT_LABEL = {"questions": "next_urine", "urine": "next_eyelid", "eyelid": "next_nail",
              "nail": "next_result"}
KEY_PADS = ["uro", "pro", "blo", "glu"]           # shown first, as the card prints them
EYELID_TONE = {"normal": "normal", "pale": "lab", "very_pale": "urgent"}


def T(key, **fields):
    return text.tr(state.lang, key, **fields)


def labels(pattern):
    """A format_func in the current language that also works outside a page run (tests)."""
    lang = state.lang
    return lambda name: text.tr(lang, pattern.format(name))


def go(page):
    state.page = page


def clear_check():
    for key in ("urine_photo", "eyelid_photo", "nail_photo", "summary"):
        state.pop(key, None)
    state.answers = {}
    state.found = {}
    state.taps = {}


def start():
    clear_check()
    state.page = "questions"


def new_person():
    clear_check()
    state.page = "home"


def skip(step):
    state.found.pop(step, None)
    if step == "eyelid":
        state.found.pop("sclera", None)
    state.pop(f"{step}_photo", None)
    state.page = STEPS[STEPS.index(step) + 1]


def set_language():
    state.lang = state.lang_choice


def save(key, widget):
    state.answers[key] = state[widget]


def question(key, label):
    # value= is seeded from the saved answer and never changes while shown:
    # in the browser a changing value= makes Streamlit reset the switch to off.
    st.toggle(label, value=state.answers.get(key, False), key=f"q_{key}",
              on_change=save, args=(key, f"q_{key}"))


def use_upload(step, key):
    upload = state.get(key)
    if upload is not None:
        state[f"{step}_photo"] = upload.getvalue()
        state[f"{step}_simulated"] = False


def use_camera(step, key):
    sent = state[key].photo
    if sent:
        # 'unreadable' has no comma: it becomes empty bytes and is refused below.
        state[f"{step}_photo"] = base64.b64decode(sent.partition(",")[2]) or b"unreadable"
        state[f"{step}_simulated"] = False


def use_simulation(step, draw):
    state[f"{step}_photo"] = to_jpeg(draw())
    state[f"{step}_simulated"] = True


def uploaders(step):
    camera = f"{step}_camera"
    CAMERA_BUTTONS[state.lang](key=camera, on_photo_change=lambda: use_camera(step, camera))
    gallery = f"{step}_gallery"
    st.file_uploader(T("gallery"), type=["jpg", "jpeg", "png"], key=gallery,
                     on_change=use_upload, args=(step, gallery))
    st.caption(T("privacy_line"))


def light_choice(key):
    st.radio(T("sim_light"), list(LIGHTS), horizontal=True, key=key,
             format_func=labels("light_{}"))


def top_bar(home=True):
    left, right = st.columns([3, 2])
    if home:
        left.button(T("home"), on_click=go, args=("home",), type="tertiary", key="home")
    with right.popover(f"\U0001F310 {text.LANGUAGES[state.lang]}", width="stretch"):
        choices = list(text.LANGUAGES)
        st.radio(T("language"), choices, index=choices.index(state.lang),
                 format_func=text.LANGUAGES.get, key="lang_choice", on_change=set_language)


def step_header(step, title, ribbon):
    top_bar()
    number = STEPS.index(step) + 1
    st.progress(number / len(STEPS), text=T("step_of", n=number, total=len(STEPS)))
    poster.heading(title, ribbon, mascot=None)
    if questions.urgent_from_answers(state.answers):
        st.error(T("urgent_banner"))


def step_buttons(step, done):
    """Next (once this check has a finding) or skip."""
    following = STEPS[STEPS.index(step) + 1]
    st.button(T(NEXT_LABEL[step]), on_click=go, args=(following,), type="primary",
              width="stretch", key="next", disabled=not done)
    st.button(T("skip_step"), on_click=skip, args=(step,), width="stretch", key="skip")


def explain(reason, lang=None):
    """A reason from questions.conclude in words."""
    key, fields = reason
    lang = lang or state.lang
    fields = dict(fields)
    if "signs" in fields:
        fields["signs"] = "; ".join(text.tr(lang, "sign_" + sign).lower() for sign in fields["signs"])
    words = text.tr(lang, key, **fields)
    return words if words.endswith((".", "\u3002", "\u0964")) else words + ("\u3002" if lang.startswith("zh") else ".")


def level_word(level, lang=None):
    key = "lvl_" + level
    return text.tr(lang or state.lang, key) if key in text.S else level


def bad_photo(message, photo=None):
    st.error("### " + T("retake", why=text.retake(state.lang, message)))
    if photo is not None and pipeline.decode(photo) is not None:
        st.image(photo, width="stretch")


def home_page():
    top_bar(home=False)
    poster.heading(APP_NAME, T("tagline"), mascot=96)
    st.button(T("btn_start"), on_click=start, type="primary", width="stretch", key="start")
    st.button(T("btn_learn"), on_click=go, args=("learn",), width="stretch", key="start_learn")
    steps = [(T(f"step{i}_t"), T(f"step{i}_d")) for i in range(1, 6)]
    poster.panel(T("how_title"), '<div class="steps">' + "".join(
        f'<b class="n">{i}</b><div><b>{title}</b><br>{body}</div>'
        for i, (title, body) in enumerate(steps, 1)) + "</div>")
    with st.expander(T("privacy_title")):
        st.markdown(T("privacy_body"))
    poster.banner(T("banner_1"), T("banner_2"))


def questions_page():
    step_header("questions", T("q_title"), None)
    st.caption(T("q_caption"))
    with st.container(key="panel_about"):
        poster.panel_label(T("q_about"))
        question("pregnant", T("q_pregnant"))
    with st.container(key="panel_warning"):
        poster.panel_label(T("q_warning"))
        for key, _ in questions.WARNING_SIGNS:
            question(key, T("sign_" + key))
    with st.container(key="panel_feeling"):
        poster.panel_label(T("q_lately"))
        for key, _ in questions.ANAEMIA_SIGNS:
            question(key, T("sign_" + key))
    with st.container(key="panel_bp"):
        poster.panel_label(T("bp_title"))
        st.caption(T("bp_help"))
        left, right = st.columns(2)
        for column, key, label in ((left, "bp_sys", T("bp_top")), (right, "bp_dia", T("bp_bottom"))):
            column.number_input(label, min_value=0, max_value=300, step=1, format="%d",
                                value=state.answers.get(key), key=f"input_{key}",
                                on_change=save, args=(key, f"input_{key}"))
        reading = questions.blood_pressure(state.answers)
        if reading and reading[2] == "invalid":
            st.warning(T("bp_bad"))
    st.button(T("next_urine"), on_click=go, args=("urine",), type="primary",
              width="stretch", key="next")


def show_scale(pad, reading, chart):
    levels = chart["analytes"][pad]
    labels = [lv["label"] for lv in levels]
    current = labels.index(reading.level) if reading.level in labels else None
    st.markdown(f"**{T('name_' + pad)}**: {level_word(reading.level)}")
    poster.scale([(level_word(lv["label"]), lv["rgb"]) for lv in levels], current,
                 T("scale_this"), T("scale_less"), T("scale_more"))


def urine_page(layout, chart):
    step_header("urine", T("strip_title"), T("strip_ribbon"))
    if config.warnings(layout, chart):
        st.warning(T("test_setup"))
    st.markdown(T("strip_how"))
    uploaders("urine")

    photo = state.get("urine_photo")
    if photo:
        urine_result(photo, layout, chart)
    step_buttons("urine", "urine" in state.found)

    with st.expander(T("sim_title")):
        st.caption(T("sim_note"))
        st.selectbox(T("sim_strip"), list(sheet.SHEET), key="sim_scenario",
                     format_func=labels("scenario_{}"))
        light_choice("sim_light")
        st.button(T("sim_read"), key="sim_urine", on_click=use_simulation,
                  args=("urine", lambda: simulate_photo(layout, chart, state.sim_scenario,
                                                        state.sim_light)))


def urine_result(photo, layout, chart):
    if state.get("urine_simulated"):
        st.info(T("sim_info"))
    began = time.perf_counter()
    with st.spinner("\u2026"):
        result = pipeline.analyze_bytes(photo, layout, chart)
    seconds = time.perf_counter() - began

    if not result.ok:
        state.found.pop("urine", None)
        bad_photo(result.problem, photo)
    else:
        levels = {pad: reading.level for pad, reading in result.readings.items()}
        state.found["urine"] = (result.advice, levels)
        kinds = questions.found_in_urine(levels)
        detail = " ".join(explain(("why_" + kind, {})) for kind in kinds)
        if not detail:
            detail = explain(("why_clear" if result.advice == "normal" else "why_unsure", {}))
        poster.verdict(result.advice, T("adv_" + result.advice), detail, label=T("urine_result"))
        for pad in KEY_PADS:
            show_scale(pad, result.readings[pad], chart)
        with st.expander(T("other_pads")):
            for pad in result.readings:
                if pad not in KEY_PADS:
                    show_scale(pad, result.readings[pad], chart)
        st.caption(T("scale_note"))

    if result.card is not None:
        with st.expander(T("card_did")):
            st.image(photo, width="stretch", caption=T("card_photo"))
            st.image(pipeline.outline(result.card, layout, result.squares or None),
                     width="stretch", caption=T("card_flat"))
            if result.corrected is not None:
                st.image(result.corrected, width="stretch", caption=T("card_after"))
                st.caption(T("card_error", error=f"{result.gray_error:.1f}",
                             limit=f"{pipeline.MAX_GRAY_ERROR:.0f}", seconds=f"{seconds:.1f}"))


def card_correction_for(photo, layout):
    """(image, correction), or None after showing why the photo cannot be used."""
    image = pipeline.decode(photo)
    if image is None:
        bad_photo("this file is not a JPEG or PNG photo")
        return None
    try:
        return image, anaemia.card_correction(image, layout)
    except pipeline.Retake as problem:
        bad_photo(str(problem), photo)
        return None


def spot_key(name, photo):
    return f"tap_{name}_{hashlib.sha1(photo).hexdigest()[:12]}"


def tap_photo(name, photo, image, start, prompt):
    """Show the photo; remember the spot tapped on it (shares of width and height)."""
    st.markdown(f"**{prompt}**")
    scale = min(1.0, 1100 / image.shape[1])
    small = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    source = "data:image/jpeg;base64," + base64.b64encode(to_jpeg(small, 85)).decode()
    key = spot_key(name, photo)

    def keep():
        state.taps[key] = state[key].point

    TAP_PHOTO(key=key, data={"src": source, "point": state.taps.get(key, start)},
              on_point_change=keep)


def read_at(step, read, image, correction, point, **extra):
    """One tapped spot: the finding, or None after saying why the spot will not do."""
    if not point:
        state.found.pop(step, None)
        return None
    try:
        spot = read(image, correction, point, **extra)
    except pipeline.Retake as problem:
        state.found.pop(step, None)
        why = text.retake(state.lang, str(problem))
        st.warning(why[:1].upper() + why[1:])
        return None
    state.found[step] = spot.finding
    return spot


def spot_details(spot, cuts):
    st.markdown(poster.swatch(spot.seen, "camera") + poster.swatch(spot.corrected, "corrected"),
                unsafe_allow_html=True)
    st.caption(T("redness_note", value=f"{spot.value:.1f}", cuts=cuts))


def eyelid_page(layout, chart, tissue):
    step_header("eyelid", T("eye_title"), T("experimental"))
    st.warning(T("eye_warning"))
    st.markdown(T("eye_how"))
    uploaders("eyelid")

    photo = state.get("eyelid_photo")
    if photo:
        eyelid_result(photo, layout)
    else:
        state.found.pop("eyelid", None)
        state.found.pop("sclera", None)
    step_buttons("eyelid", "eyelid" in state.found)

    with st.expander(T("sim_title")):
        st.caption(T("sim_note"))
        st.radio(T("eye_inner"), ["normal", "mild", "moderate", "severe"], horizontal=True,
                 key="sim_tissue", format_func=labels("tissue_{}"))
        st.radio(T("eye_white"), ["white", "yellow"], horizontal=True, key="sim_sclera",
                 format_func=labels("sclera_{}"))
        light_choice("sim_eye_light")
        st.button(T("sim_read"), key="sim_eyelid", on_click=use_simulation,
                  args=("eyelid", lambda: simulate_eye(layout, state.sim_tissue, tissue["swatches"],
                                                       state.sim_eye_light,
                                                       sclera=state.sim_sclera)))


def eyelid_result(photo, layout):
    simulated = state.get("eyelid_simulated")
    found = card_correction_for(photo, layout)
    if found is None:
        state.found.pop("eyelid", None)
        state.found.pop("sclera", None)
        return
    image, correction = found
    if simulated:
        st.info(T("sim_info"))
    target = st.radio(T("eye_what"), ["eyelid", "sclera"], horizontal=True, key="eye_target",
                      format_func={"eyelid": T("eye_inner"), "sclera": T("eye_white")}.get)
    starts = {"eyelid": list(EYE_POINT), "sclera": list(SCLERA_POINT)} if simulated else {}
    tap_photo(target, photo, image, starts.get(target),
              T("tap_eyelid" if target == "eyelid" else "tap_white"))
    points = {name: state.taps.get(spot_key(name, photo), starts.get(name))
              for name in ("eyelid", "sclera")}

    eyelid = read_at("eyelid", anaemia.read_eyelid, image, correction, points["eyelid"])
    sclera = read_at("sclera", anaemia.read_sclera, image, correction, points["sclera"])
    if eyelid:
        poster.verdict(EYELID_TONE[eyelid.finding], T("eye_" + eyelid.finding), label=T("result"))
        spot_details(eyelid, f"{anaemia.PALE_BELOW:.0f} / {anaemia.VERY_PALE_BELOW:.0f}")
    if sclera:
        yellow = sclera.finding == "yellow"
        poster.verdict("urgent" if yellow else "normal",
                       T("eye_yellow" if yellow else "eye_clear"), label=T("result"))
        spot_details(sclera, f"{anaemia.YELLOW_ABOVE:.0f}")


def nail_page(layout, chart, tissue):
    step_header("nail", T("nail_title"), T("experimental"))
    st.warning(T("nail_warning"))
    st.markdown(f"**{T('nail_before')}**\n- {T('nail_polish')}\n- {T('nail_warm')}\n- {T('nail_press')}")
    st.markdown(T("nail_how"))
    question("cold", T("nail_cold"))
    uploaders("nail")

    photo = state.get("nail_photo")
    if photo:
        nail_result(photo, layout)
    else:
        state.found.pop("nail", None)
    step_buttons("nail", "nail" in state.found)

    with st.expander(T("sim_title")):
        st.caption(T("sim_note"))
        st.radio(T("nail_title"), ["normal", "pale"], horizontal=True, key="sim_nail_tissue",
                 format_func=labels("tissue_{}"))
        light_choice("sim_nail_light")
        st.button(T("sim_read"), key="sim_nail", on_click=use_simulation,
                  args=("nail", lambda: simulate_nail(layout, state.sim_nail_tissue,
                                                      tissue["swatches"], state.sim_nail_light)))


def nail_result(photo, layout):
    simulated = state.get("nail_simulated")
    found = card_correction_for(photo, layout)
    if found is None:
        state.found.pop("nail", None)
        return
    image, correction = found
    if simulated:
        st.info(T("sim_info"))
    start = list(nail_point(layout)) if simulated else None
    tap_photo("nail", photo, image, start, T("tap_nail"))
    cold = bool(state.answers.get("cold"))
    nail = read_at("nail", anaemia.read_nail, image, correction,
                   state.taps.get(spot_key("nail", photo), start), cold_hands=cold)
    if nail:
        pale = nail.finding == "pale"
        detail = "nail_pale_d" if pale else "nail_cold_d" if cold else "nail_unsure_d"
        poster.verdict("lab" if pale else "unsure", T("nail_pale" if pale else "nail_unsure"),
                       T(detail), label=T("result"))
        with st.expander(T("card_did")):
            spot_details(nail, f"{anaemia.NAIL_PALE_BELOW:.0f}")


def check_lines(found, lang):
    """(check, one line saying what it found) for urine, eyelid and nail."""
    say = lambda key: text.tr(lang, key)
    urine = found.get("urine")
    if urine:
        advice, levels = urine
        unusual = [f"{say('name_' + pad)}: {level_word(level, lang)}" for pad, level in levels.items()
                   if level not in (sheet.NORMAL[pad],) and pad not in ("ph", "sg")]
        urine_line = say("adv_" + advice) + " \u00b7 " + (", ".join(unusual) or say("found_nothing"))
    else:
        urine_line = say("not_done")
    eye = [say("eye_" + found["eyelid"])] if "eyelid" in found else [say("not_done")]
    if "sclera" in found:
        eye.append(say("eye_yellow" if found["sclera"] == "yellow" else "eye_clear"))
    nail = found.get("nail")
    nail_line = say("nail_pale" if nail == "pale" else "nail_unsure") if nail else say("not_done")
    return [("sec_urine", urine_line), ("sec_eye", " \u00b7 ".join(eye)), ("sec_nail", nail_line)]


def conclusion():
    found = state.found
    return questions.conclude(state.answers, found.get("urine"), found.get("eyelid"),
                              found.get("sclera"), found.get("nail"))


def result_page(layout, chart):
    step_header("result", T("final_title"), T("final_ribbon"))
    advice, reasons = conclusion()
    poster.verdict(advice, T("adv_" + advice), T("do_" + advice), label=T("todo"))
    st.markdown(f"**{T('screening_only')}**")
    st.markdown(f"**{T('why_heading')}**\n" + "".join(f"\n- {explain(reason)}" for reason in reasons))
    for name, line in check_lines(state.found, state.lang):
        with st.container(border=True):
            st.markdown(f"**{T(name)}**  \n{line}")
    st.caption(T("normal_note"))
    if config.warnings(layout, chart):
        st.caption(T("test_setup"))
    if advice != "normal":
        st.button(T("btn_doctor"), on_click=go, args=("referral",), width="stretch",
                  key="to_referral")
    st.button(T("btn_new"), on_click=new_person, type="primary", width="stretch", key="new_person")


def referral_page(layout, chart):
    st.button(T("ref_back"), on_click=go, args=("result",), type="tertiary", key="ref_back")
    st.markdown(f"**{T('ref_intro')}**")
    answers = state.answers
    advice, reasons = conclusion()
    with st.container(border=True):   # in English, so any clinician can read it
        st.markdown("### Phone screening result: not a diagnosis")
        st.markdown(f"**Date:** {datetime.date.today():%d %B %Y}")
        st.markdown(f"## Advice: {text.tr('en', 'adv_' + advice)}")
        st.markdown("**Why**\n" + "".join(f"\n- {explain(reason, 'en')}" for reason in reasons))
        urine = state.found.get("urine")
        if urine:
            st.markdown("**Urine strip:** " + ", ".join(
                f"{pad.upper()} {level}" for pad, level in urine[1].items()))
        for name, line in check_lines(state.found, "en")[1:]:
            st.markdown(f"**{text.tr('en', name)}:** {line}")
        signs = [text.tr("en", "sign_" + key) for key in questions.warning_keys(answers)]
        if signs:
            st.markdown("**Warning signs reported:** " + "; ".join(signs))
        if answers.get("pregnant"):
            st.markdown("**Pregnant:** yes")
        reading = questions.blood_pressure(answers)
        if reading and reading[2] != "invalid":
            st.markdown(f"**Blood pressure entered by the user:** {reading[0]}/{reading[1]} mmHg")
        st.markdown("Please confirm with a laboratory urine test, a haemoglobin blood test, a blood "
                    "pressure check and a clinical examination.")
        if config.warnings(layout, chart):
            st.caption("Demo build: " + text.tr("en", "test_setup"))
    st.caption(T("ref_save"))


def learn_page():
    top_bar()
    strip_tab, anaemia_tab = st.tabs(["In pregnancy", "Anaemia"])
    with strip_tab:
        poster.heading("Know the signs", "Urine test in pregnancy", mascot=72)
        poster.panel("What the strip looks for", poster.bullets([
            "<b>Protein</b> in urine can be a sign of pre-eclampsia, a blood pressure "
            "problem of pregnancy",
            "<b>Glucose</b> in urine can be a sign of diabetes in pregnancy",
            "A strip cannot tell on its own: a clinician confirms",
        ]))
        poster.panel("Get help now",
                     "In pregnancy, see a doctor at once for severe headache, blurred vision, "
                     "pain under the ribs, or sudden swelling of the face or hands.", "help")
    with anaemia_tab:
        learn_anaemia()


def learn_anaemia():
    poster.heading("Anaemia", "What to know and what to watch for")
    poster.panel("What is anaemia?",
                 "Your blood has too few healthy red cells, or too little haemoglobin, "
                 "to carry enough oxygen around your body.")
    poster.panel("The difference", '<div class="cells">'
                 f'<div><span style="background:#D5E0A6">Healthy blood</span>{poster.blood_cells(False)}'
                 'Plenty of red cells carry oxygen well.</div>'
                 f'<div><span style="background:#EFB0BB">Anaemic blood</span>{poster.blood_cells(True)}'
                 'Fewer or paler cells carry less oxygen.</div></div>')
    poster.panel("Causes", poster.bullets([
        "Not enough iron in food, or the body not absorbing it",
        "Blood loss, including heavy periods",
        "Pregnancy",
        "Too little folate or vitamin B12",
        "Long-term illness, and infections such as malaria or hookworm",
        "Inherited conditions such as thalassaemia or sickle cell disease",
    ]), "pink")
    poster.panel("Symptoms", poster.bullets([
        "Tiredness and weakness", "Pale skin or pale inner eyelids", "Shortness of breath",
        "Dizziness or headache", "Cold hands and feet", "Fast heartbeat",
    ]) + "<p><i>Mild anaemia may cause no symptoms at all.</i></p>")
    poster.panel("Iron-rich foods", '<div class="chips">' + "".join(
        f"<div>{food}</div>" for food in (
            "🍲 Lentils and beans", "🥩 Red meat", "🐟 Fish and poultry",
            "🥬 Dark leafy greens", "🥜 Tofu, nuts and seeds", "🥣 Iron-fortified cereal",
        )) + "</div>", "sage")
    poster.panel("Prevention and tips", poster.bullets([
        "Eat iron-rich foods regularly",
        "Add vitamin C (citrus, tomato, peppers) to help absorb iron",
        "Drink tea and coffee between meals, not with them",
        "Take iron tablets only if a doctor or nurse advises it",
        "Get checked, especially in pregnancy or with heavy periods",
    ]), "lilac")
    poster.panel("Get help now",
                 "See a doctor urgently if you faint, have chest pain, "
                 "or are breathless while resting.", "help")
    poster.banner()
    st.caption("General information, not medical advice. Only a blood test can confirm "
               "anaemia and a clinician can find its cause.")


poster.style()
poster.notice(T("notice"))
layout, chart, tissue = config.load_layout(), config.load_chart(), config.load_tissue()
{
    "home": home_page,
    "questions": questions_page,
    "urine": lambda: urine_page(layout, chart),
    "eyelid": lambda: eyelid_page(layout, chart, tissue),
    "nail": lambda: nail_page(layout, chart, tissue),
    "result": lambda: result_page(layout, chart),
    "referral": lambda: referral_page(layout, chart),
    "learn": learn_page,
}[state.page]()
