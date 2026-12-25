"""Phone web page:  streamlit run app.py"""
import base64
import datetime
import hashlib
import time

import cv2
import streamlit as st

import poster
from stripreader import anaemia, config, pipeline, questions, text
from stripreader.render import (EYE_POINT, LIGHTS, NAIL_POINT, NAIL_TISSUES, TISSUES, simulate_eye,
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


def T(key, **fields):
    return text.tr(state.lang, key, **fields)


def go(page):
    state.page = page


def start(check):
    state.check = check
    state.page = "questions"


def new_person():
    for key in ("strip_photo", "eyelid_photo", "nail_photo", "check", "summary"):
        state.pop(key, None)
    state.answers = {}
    state.page = "home"


def set_language():
    state.lang = state.lang_choice


def save_answer(key):
    state.answers[key] = state[f"q_{key}"]


def save_bp(key):
    state.answers[key] = state[f"input_{key}"]


def question(key, label):
    # Seed the switch through its state, never through value=: in the browser a
    # changing value= makes Streamlit reset the switch to off.
    st.toggle(label, value=state.answers.get(key, False), key=f"q_{key}",
              on_change=save_answer, args=(key,))


def use_upload(check, key):
    upload = state.get(key)
    if upload is not None:
        state[f"{check}_photo"] = upload.getvalue()
        state[f"{check}_simulated"] = False


def use_camera(check, key):
    sent = state[key].photo
    if sent:
        # 'unreadable' has no comma: it becomes empty bytes and is refused below.
        state[f"{check}_photo"] = base64.b64decode(sent.partition(",")[2]) or b"unreadable"
        state[f"{check}_simulated"] = False


def use_simulation(check, draw):
    state[f"{check}_photo"] = to_jpeg(draw())
    state[f"{check}_simulated"] = True


def uploaders(check):
    camera = f"{check}_camera"
    CAMERA_BUTTONS[state.lang](key=camera, on_photo_change=lambda: use_camera(check, camera))
    gallery = f"{check}_gallery"
    st.file_uploader(T("gallery"), type=["jpg", "jpeg", "png"], key=gallery,
                     on_change=use_upload, args=(check, gallery))
    st.caption(T("privacy_line"))


def urgent_from_answers():
    if questions.urgent_from_answers(state.answers):
        st.error(T("urgent_banner"))


def explain(reason, lang=None):
    """A reason from questions.combine (or a plain sentence) in words."""
    if isinstance(reason, str):
        return reason
    key, fields = reason
    lang = lang or state.lang
    fields = dict(fields)
    if "signs" in fields:
        fields["signs"] = "; ".join(text.tr(lang, "sign_" + sign).lower() for sign in fields["signs"])
    return text.tr(lang, key, **fields)


def reasons_list(reasons):
    if reasons:
        st.markdown("**Why**\n" + "".join(f"\n- {explain(reason)}" for reason in reasons))


def remember(check, title, advice, lines, reasons):
    """What the doctor card shows, in English because the doctor may not read the app's language."""
    state.summary = {"check": check, "title": title, "advice": advice, "lines": lines,
                     "reasons": [explain(reason, "en") for reason in reasons]}


def result_buttons(other, other_label):
    summary = state.get("summary")
    if summary and summary["advice"] != "normal":
        st.button(T("btn_doctor"), on_click=go, args=("referral",), width="stretch",
                  key="to_referral")
    st.button(T("btn_new"), on_click=new_person, type="primary", width="stretch", key="new_person")
    st.button(other_label, on_click=go, args=(other,), width="stretch", key="other_check")


def top_bar():
    st.button(T("home"), on_click=go, args=("home",), type="tertiary", key="home")


def home_page():
    choices = list(text.LANGUAGES)
    st.radio(T("language"), choices, index=choices.index(state.lang), format_func=text.LANGUAGES.get,
             horizontal=True, key="lang_choice", on_change=set_language)
    poster.heading(APP_NAME, T("tagline"), mascot=96)
    st.button(T("btn_strip"), on_click=start, args=("strip",), type="primary",
              width="stretch", key="start_strip")
    st.button(T("btn_eyelid"), on_click=start, args=("eyelid",),
              width="stretch", key="start_eyelid")
    st.button(T("btn_nail"), on_click=start, args=("nail",), width="stretch", key="start_nail")
    st.button(T("btn_learn"), on_click=go, args=("learn",), width="stretch", key="start_learn")
    steps = [(T(f"step{i}_t"), T(f"step{i}_d")) for i in range(1, 5)]
    poster.panel(T("how_title"), '<div class="steps">' + "".join(
        f'<b class="n">{i}</b><div><b>{title}</b><br>{body}</div>'
        for i, (title, body) in enumerate(steps, 1)) + "</div>")
    with st.expander(T("privacy_title")):
        st.markdown(T("privacy_body"))
    poster.banner(T("banner_1"), T("banner_2"))


def questions_page():
    top_bar()
    poster.heading(T("q_title"), mascot=64)
    st.caption(T("q_caption"))
    with st.container(key="panel_about"):
        poster.panel_label(T("q_about"))
        question("pregnant", T("q_pregnant"))
    with st.container(key="panel_warning"):
        poster.panel_label(T("q_warning"))
        for key, _ in questions.WARNING_SIGNS:
            question(key, T("sign_" + key))
    if state.check == "eyelid":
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
                                on_change=save_bp, args=(key,))
        reading = questions.blood_pressure(state.answers)
        if reading and reading[2] == "invalid":
            st.warning(T("bp_bad"))
    st.button(T("next_photo"), on_click=go, args=(state.check,), type="primary",
              width="stretch", key="to_photo")


def strip_page(layout, chart):
    top_bar()
    poster.heading(T("strip_title"), T("strip_ribbon"))
    urgent_from_answers()
    notes = config.warnings(layout, chart)
    if notes:
        st.warning("Test setup. " + " ".join(notes))
    st.markdown(T("strip_how"))
    uploaders("strip")

    photo = state.get("strip_photo")
    if photo:
        strip_result(photo, layout, chart)

    with st.expander("No card yet? Try a simulated photo"):
        st.caption("These are computer drawings, not real tests.")
        st.select_slider("Protein", [lv["label"] for lv in chart["analytes"]["protein"]],
                         key="sim_protein")
        st.select_slider("Glucose", [lv["label"] for lv in chart["analytes"]["glucose"]],
                         key="sim_glucose")
        st.radio("Light", list(LIGHTS), horizontal=True, index=1, key="sim_light")
        st.button("Read this simulated photo", key="sim_strip", on_click=use_simulation,
                  args=("strip", lambda: simulate_photo(
                      layout, chart, state.sim_protein, state.sim_glucose, state.sim_light)))


def level_word(level):
    return {"negative": T("lvl_negative"), "trace": T("lvl_trace"),
            "unsure": T("lvl_unsure")}.get(level, level)


def short_reason(result, advice, reasons):
    """One plain sentence for why the advice is what it is."""
    if reasons and pipeline.SEVERITY.index(advice) > pipeline.SEVERITY.index(result.advice):
        return explain(reasons[0])  # the answers raised it
    if result.advice == "unsure":
        return T("why_unsure")
    found = [name for name, reading in result.readings.items() if reading.level != "negative"]
    if not found:
        return T("why_normal")
    return T("why_both" if len(found) == 2 else f"why_{found[0]}")


def show_scale(analyte, reading, chart):
    levels = chart["analytes"][analyte]
    labels = [lv["label"] for lv in levels]
    current = labels.index(reading.level) if reading.level in labels else None
    poster.scale([(level_word(lv["label"]), lv["rgb"]) for lv in levels], current,
                 T("scale_this"), T("scale_less"), T("scale_more"))


def strip_result(photo, layout, chart):
    if state.get("strip_simulated"):
        st.info("Simulated photo (a drawing).")
    began = time.perf_counter()
    with st.spinner("Reading…"):
        result = pipeline.analyze_bytes(photo, layout, chart)
    seconds = time.perf_counter() - began

    if not result.ok:
        state.pop("summary", None)
        st.error("### " + T("retake", why=text.retake(state.lang, result.problem)))
        if pipeline.decode(photo) is not None:
            st.image(photo, width="stretch")
    else:
        protein_found = result.readings["protein"].level != "negative"
        advice, reasons = questions.combine("strip", result.advice, state.answers, protein_found)
        remember("strip", "Urine strip (protein and glucose)", advice,
                 [f"{name.capitalize()}: {reading.level}" for name, reading in result.readings.items()],
                 reasons)
        poster.verdict(advice, T("adv_" + advice), short_reason(result, advice, reasons),
                       label=T("result"))
        st.markdown(f"**{T('screening_only')}**")
        for analyte, reading in result.readings.items():
            st.markdown(f"**{T('name_' + analyte)}**: {level_word(reading.level)}")
            show_scale(analyte, reading, chart)
        st.caption(T("scale_note"))
        st.caption(T("normal_note"))

    if result.card is not None:
        with st.expander("What the card did"):
            st.image(photo, width="stretch", caption="The photo")
            st.image(pipeline.outline(result.card, layout), width="stretch",
                     caption="Card flattened; pink boxes show where colour is read")
            if result.corrected is not None:
                st.image(result.corrected, width="stretch", caption="After colour correction")
                for analyte, reading in result.readings.items():
                    st.markdown(f"{analyte.capitalize()}: "
                                + poster.swatch(reading.seen, "camera")
                                + poster.swatch(reading.corrected, "corrected"),
                                unsafe_allow_html=True)
                st.caption(f"Colour error left on the gray squares: {result.gray_error:.1f} "
                           f"(limit {pipeline.MAX_GRAY_ERROR:.0f}). Read in {seconds:.1f} s.")
    if result.ok:
        result_buttons("eyelid", T("btn_eyelid_also"))


def tap_spot(photo, image, start_point, prompt):
    """Show the photo and return the spot the person tapped (shares of width and height)."""
    st.markdown(f"**{prompt}**")
    scale = min(1.0, 1100 / image.shape[1])
    small = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    source = "data:image/jpeg;base64," + base64.b64encode(to_jpeg(small, 85)).decode()
    tapped = TAP_PHOTO(key="tap_" + hashlib.sha1(photo).hexdigest()[:12],
                       data={"src": source, "point": start_point},
                       on_point_change=lambda: None)
    return getattr(tapped, "point", None) or start_point


def card_correction_for(photo, layout):
    """(image, correction), or None after showing why the photo cannot be used."""
    image = pipeline.decode(photo)
    if image is None:
        st.error("### Retake: this file is not a JPEG or PNG photo")
        return None
    try:
        return image, anaemia.card_correction(image, layout)
    except pipeline.Retake as problem:
        st.error(f"### Retake: {problem}")
        st.image(photo, width="stretch")
        return None


def eyelid_page(layout):
    top_bar()
    poster.heading("Eyelid check", "Anaemia, experimental")
    urgent_from_answers()
    st.warning("Experimental demo. The colour cut-offs are made up for illustration and have "
               "not been tested on patients. It cannot diagnose or rule out anaemia.")
    st.markdown("Pull the lower eyelid down. Frame it together with the whole card, "
                "the card flat and facing the phone.")
    uploaders("eyelid")

    photo = state.get("eyelid_photo")
    if photo:
        eyelid_result(photo, layout)

    with st.expander("No card yet? Try a simulated eye"):
        st.caption("These are drawings, not photos of real people.")
        st.radio("Eyelid", list(TISSUES), horizontal=True, key="sim_tissue")
        st.radio("Light", list(LIGHTS), horizontal=True, index=1, key="sim_eye_light")
        st.button("Read this simulated eye", key="sim_eye", on_click=use_simulation,
                  args=("eyelid", lambda: simulate_eye(layout, state.sim_tissue,
                                                       state.sim_eye_light)))


def eyelid_result(photo, layout):
    simulated = state.get("eyelid_simulated")
    found = card_correction_for(photo, layout)
    if found is None:
        return
    image, correction = found
    if simulated:
        st.info("Simulated eye (a drawing).")
    point = tap_spot(photo, image, list(EYE_POINT) if simulated else None,
                     "Tap the middle of the pink inner lower eyelid.")
    if not point:
        return

    try:
        eyelid = anaemia.read_spot(image, correction, point)
    except pipeline.Retake as problem:
        st.warning(str(problem).capitalize() + ".")
        return
    advice, reasons = questions.combine("eyelid", eyelid.advice, state.answers)
    poster.verdict(advice, *anaemia.ADVICE[advice])
    st.markdown("**Experimental. Screening only, not a diagnosis.**")
    if eyelid.advice != "normal":
        reasons.insert(0, "The inner eyelid looks paler than the demo cut-off.")
    reasons_list(reasons)
    remember("eyelid", "Eyelid colour check (experimental)", advice,
             [anaemia.ADVICE[advice][0]], reasons)
    st.markdown(poster.swatch(eyelid.seen, "camera") + poster.swatch(eyelid.corrected, "corrected"),
                unsafe_allow_html=True)
    st.caption(f"Redness (a*): {eyelid.redness:.1f}. The cut-offs ({anaemia.PALE_BELOW:.0f} and "
               f"{anaemia.VERY_PALE_BELOW:.0f}) are placeholders, not clinically validated.")
    result_buttons("strip", "Also check a urine strip")


def nail_page(layout):
    top_bar()
    poster.heading("Nail check", "Anaemia, experimental")
    urgent_from_answers()
    st.warning("Experimental demo. The colour cut-off is made up for illustration and has not "
               "been tested on patients. It cannot diagnose or rule out anaemia, and it never "
               "gives a haemoglobin number.")
    st.markdown("**Before the photo**\n"
                "- Take off nail polish and false nails.\n"
                "- Warm your hands: cold hands make nails look pale.\n"
                "- Flash off.\n\n"
                "Rest one finger next to the card, nail facing the phone, with the whole card in "
                "the picture.")
    st.toggle("My hands are cold", key="nail_cold")
    uploaders("nail")

    photo = state.get("nail_photo")
    if photo:
        nail_result(photo, layout)

    with st.expander("No card yet? Try a simulated fingernail"):
        st.caption("These are drawings, not photos of real people.")
        st.radio("Nail bed", list(NAIL_TISSUES), horizontal=True, key="sim_nail_tissue")
        st.radio("Light", list(LIGHTS), horizontal=True, index=1, key="sim_nail_light")
        st.button("Read this simulated nail", key="sim_nail", on_click=use_simulation,
                  args=("nail", lambda: simulate_nail(layout, state.sim_nail_tissue,
                                                      state.sim_nail_light)))


def nail_result(photo, layout):
    simulated = state.get("nail_simulated")
    found = card_correction_for(photo, layout)
    if found is None:
        return
    image, correction = found
    if simulated:
        st.info("Simulated fingernail (a drawing).")
    point = tap_spot(photo, image, list(NAIL_POINT) if simulated else None,
                     "Tap the middle of the nail.")
    if not point:
        return

    cold = bool(state.get("nail_cold"))
    try:
        nail = anaemia.read_nail(image, correction, point, cold_hands=cold)
    except pipeline.Retake as problem:
        st.warning(str(problem).capitalize() + ".")
        return
    advice, reasons = questions.combine("nail", nail.advice, state.answers)
    title, detail = anaemia.NAIL_ADVICE[advice]
    if cold and advice == "unsure":
        detail = "Your hands are cold. Warm them, then retake."
    poster.verdict(advice, title, detail)
    st.markdown("**Experimental. Screening only, not a diagnosis.**")
    reasons_list(reasons)
    remember("nail", "Fingernail colour check (experimental)", advice, [title], reasons)
    with st.expander("How this was read"):
        st.markdown(poster.swatch(nail.seen, "camera") + poster.swatch(nail.corrected, "corrected"),
                    unsafe_allow_html=True)
        st.caption(f"Redness (a*): {nail.redness:.1f}. The cut-off ({anaemia.NAIL_PALE_BELOW:.0f}) "
                   "is a placeholder, not clinically validated.")
    result_buttons("strip", "Also check a urine strip")


def referral_page(layout, chart):
    summary = state.get("summary")
    if not summary:
        go("home")
        st.rerun()
    st.button(T("ref_back"), on_click=go, args=(summary["check"],), type="tertiary", key="ref_back")
    st.markdown(f"**{T('ref_intro')}**")
    answers = state.answers
    with st.container(border=True):
        st.markdown("### Phone screening result: not a diagnosis")
        st.markdown(f"**Date:** {datetime.date.today():%d %B %Y}  \n**Check:** {summary['title']}")
        st.markdown("\n".join(f"- {line}" for line in summary["lines"]))
        st.markdown(f"## Advice: {summary_title(summary)}")
        if summary["reasons"]:
            st.markdown("**Why**\n" + "".join(f"\n- {reason}" for reason in summary["reasons"]))
        signs = [text.tr("en", "sign_" + key) for key in questions.warning_keys(answers)]
        if signs:
            st.markdown("**Warning signs reported:** " + "; ".join(signs))
        if answers.get("pregnant"):
            st.markdown("**Pregnant:** yes")
        reading = questions.blood_pressure(answers)
        if reading and reading[2] != "invalid":
            st.markdown(f"**Blood pressure entered by the user:** {reading[0]}/{reading[1]} mmHg")
        confirm = ("a laboratory urine test, a blood pressure check and a clinical examination"
                   if summary["check"] == "strip" else
                   "a haemoglobin blood test and a clinical examination")
        st.markdown(f"Please confirm with {confirm}.")
        notes = config.warnings(layout, chart)
        if notes:
            st.caption("Demo build: " + " ".join(notes))
    st.caption(T("ref_save"))


def summary_title(summary):
    """The advice in words, as the result screen showed it, in English."""
    if summary["check"] == "strip":
        return text.tr("en", "adv_" + summary["advice"])
    table = anaemia.NAIL_ADVICE if summary["check"] == "nail" else anaemia.ADVICE
    return table[summary["advice"]][0]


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
layout, chart = config.load_layout(), config.load_chart()
{
    "home": home_page,
    "questions": questions_page,
    "strip": lambda: strip_page(layout, chart),
    "eyelid": lambda: eyelid_page(layout),
    "nail": lambda: nail_page(layout),
    "referral": lambda: referral_page(layout, chart),
    "learn": learn_page,
}[state.page]()
