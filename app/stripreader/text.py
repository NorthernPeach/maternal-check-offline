"""Words shown to the user, in English, Hindi and Indonesian.

The Hindi, Indonesian and Chinese (Simplified) were written by Claude, not by a translator. A native
speaker must check them, the medical wording above all, before real people use them.
Only the urine strip flow, the questions, the home page and the doctor card are
translated; the experimental eyelid and nail checks and the learning pages are English.
"""
import re

LANGUAGES = {"en": "English", "hi": "हिन्दी", "id": "Bahasa Indonesia", "zh": "中文"}

S = {
    "notice": {
        "en": "Screening only. Not a medical device and not a diagnosis.",
        "hi": "केवल जाँच-पड़ताल के लिए। यह चिकित्सा उपकरण नहीं है और निदान नहीं है।",
        "id": "Hanya untuk skrining. Bukan alat medis dan bukan diagnosis."},
    "tagline": {
        "en": "A quick colour check for women",
        "hi": "महिलाओं के लिए एक त्वरित रंग जाँच",
        "id": "Pemeriksaan warna cepat untuk perempuan"},
    "language": {"en": "Language", "hi": "भाषा", "id": "Bahasa"},
    "btn_strip": {"en": "Urine strip check", "hi": "मूत्र पट्टी जाँच",
                  "id": "Pemeriksaan strip urine"},
    "btn_eyelid": {"en": "Eyelid check (experimental)", "hi": "पलक की जाँच (प्रायोगिक)",
                   "id": "Pemeriksaan kelopak mata (eksperimen)"},
    "btn_nail": {"en": "Fingernail check (experimental)", "hi": "नाखून की जाँच (प्रायोगिक)",
                 "id": "Pemeriksaan kuku (eksperimen)"},
    "btn_learn": {"en": "Learn the signs", "hi": "लक्षण जानें", "id": "Kenali tanda-tandanya"},
    "home": {"en": "‹ Home", "hi": "‹ होम", "id": "‹ Beranda"},
    "how_title": {"en": "How it works", "hi": "यह कैसे काम करता है", "id": "Cara kerjanya"},
    "step1_t": {"en": "Answer a few questions", "hi": "कुछ सवालों के जवाब दें",
                "id": "Jawab beberapa pertanyaan"},
    "step1_d": {"en": "Warning signs matter even before a photo.",
                "hi": "फ़ोटो से पहले भी चेतावनी के लक्षण मायने रखते हैं।",
                "id": "Tanda bahaya penting bahkan sebelum foto."},
    "step2_t": {"en": "Place the colour card", "hi": "रंग कार्ड रखें",
                "id": "Letakkan kartu warna"},
    "step2_d": {"en": "One card works for all the checks.",
                "hi": "एक ही कार्ड सभी जाँचों के लिए काम करता है।",
                "id": "Satu kartu dipakai untuk semua pemeriksaan."},
    "step3_t": {"en": "Take the photo", "hi": "फ़ोटो लें", "id": "Ambil foto"},
    "step3_d": {"en": "The card shows how the light changed the colours.",
                "hi": "कार्ड दिखाता है कि रोशनी ने रंग कैसे बदले।",
                "id": "Kartu menunjukkan bagaimana cahaya mengubah warna."},
    "step4_t": {"en": "Get next steps", "hi": "अगला कदम जानें", "id": "Dapatkan langkah berikutnya"},
    "step4_d": {"en": "Normal, a lab test, or see a doctor.",
                "hi": "सामान्य, लैब जाँच, या डॉक्टर को दिखाएँ।",
                "id": "Normal, tes laboratorium, atau temui dokter."},
    "banner_1": {"en": "Notice the signs and get checked.",
                 "hi": "लक्षणों पर ध्यान दें और जाँच करवाएँ।",
                 "id": "Kenali tanda-tandanya dan periksakan diri."},
    "banner_2": {"en": "YOUR HEALTH MATTERS!", "hi": "आपकी सेहत मायने रखती है!",
                 "id": "KESEHATAN ANDA PENTING!"},
    "privacy_title": {"en": "Internet and privacy", "hi": "इंटरनेट और निजता",
                      "id": "Internet dan privasi"},
    "privacy_body": {
        "en": "This page needs internet: your photo is sent to a server to be read. Nothing is "
              "saved: there is no account and no history, and the photo is not kept after you "
              "press New person or close the page.",
        "hi": "इस पेज के लिए इंटरनेट चाहिए: आपकी फ़ोटो पढ़ने के लिए एक सर्वर पर भेजी जाती है। कुछ भी सेव "
              "नहीं होता: कोई खाता या इतिहास नहीं है, और ‘नया व्यक्ति’ दबाने या पेज बंद करने के बाद फ़ोटो "
              "नहीं रखी जाती।",
        "id": "Halaman ini butuh internet: foto Anda dikirim ke server untuk dibaca. Tidak ada yang "
              "disimpan: tidak ada akun dan riwayat, dan foto tidak disimpan setelah Anda menekan "
              "Orang baru atau menutup halaman."},

    "q_title": {"en": "A few questions", "hi": "कुछ सवाल", "id": "Beberapa pertanyaan"},
    "q_caption": {"en": "Switch on everything that applies.", "hi": "जो भी लागू हो उसे चालू करें।",
                  "id": "Aktifkan semua yang sesuai."},
    "q_about": {"en": "About", "hi": "आपके बारे में", "id": "Tentang Anda"},
    "q_warning": {"en": "Warning signs", "hi": "चेतावनी के लक्षण", "id": "Tanda bahaya"},
    "q_lately": {"en": "Lately", "hi": "हाल में", "id": "Akhir-akhir ini"},
    "q_pregnant": {"en": "Pregnant", "hi": "गर्भवती", "id": "Hamil"},
    "sign_headache": {"en": "Severe headache or blurred vision",
                      "hi": "तेज़ सिरदर्द या धुंधला दिखना",
                      "id": "Sakit kepala hebat atau penglihatan kabur"},
    "sign_rib_pain": {"en": "Pain under the ribs", "hi": "पसलियों के नीचे दर्द",
                      "id": "Nyeri di bawah tulang rusuk"},
    "sign_swelling": {"en": "Sudden swelling of the face or hands",
                      "hi": "चेहरे या हाथों में अचानक सूजन",
                      "id": "Wajah atau tangan tiba-tiba bengkak"},
    "sign_fainting": {"en": "Fainting, chest pain, or breathless at rest",
                      "hi": "बेहोशी, सीने में दर्द, या आराम में भी साँस फूलना",
                      "id": "Pingsan, nyeri dada, atau sesak napas saat istirahat"},
    "sign_tired": {"en": "Unusually tired or weak", "hi": "असामान्य रूप से थकान या कमज़ोरी",
                   "id": "Sangat lelah atau lemas"},
    "sign_dizzy": {"en": "Often dizzy", "hi": "अक्सर चक्कर आना", "id": "Sering pusing"},
    "sign_periods": {"en": "Heavy periods", "hi": "माहवारी में ज़्यादा रक्तस्राव",
                     "id": "Haid yang deras"},
    "next_photo": {"en": "Next: photo", "hi": "आगे: फ़ोटो", "id": "Lanjut: foto"},
    "bp_title": {"en": "Blood pressure (optional)", "hi": "रक्तचाप (वैकल्पिक)",
                 "id": "Tekanan darah (opsional)"},
    "bp_help": {"en": "From a blood pressure machine, for example 120 and 80.",
                "hi": "रक्तचाप मशीन से, जैसे 120 और 80।",
                "id": "Dari alat tensi, misalnya 120 dan 80."},
    "bp_top": {"en": "Top number (systolic)", "hi": "ऊपर की संख्या (सिस्टोलिक)",
               "id": "Angka atas (sistolik)"},
    "bp_bottom": {"en": "Bottom number (diastolic)", "hi": "नीचे की संख्या (डायस्टोलिक)",
                  "id": "Angka bawah (diastolik)"},
    "bp_bad": {"en": "Please check the numbers: the top number should be higher than the bottom one.",
               "hi": "कृपया संख्याएँ जाँचें: ऊपर की संख्या नीचे की संख्या से बड़ी होनी चाहिए।",
               "id": "Periksa kembali angkanya: angka atas harus lebih besar dari angka bawah."},

    "strip_title": {"en": "Urine strip", "hi": "मूत्र पट्टी", "id": "Strip urine"},
    "strip_ribbon": {"en": "Protein and glucose", "hi": "प्रोटीन और ग्लूकोज़",
                     "id": "Protein dan glukosa"},
    "strip_how": {
        "en": "Lay the strip in the STRIP box with its top edge on the dark line. Turn the flash "
              "off, hold the phone flat above, with the whole card in the picture.",
        "hi": "पट्टी को STRIP वाले खाने में रखें, उसका ऊपरी किनारा काली रेखा पर हो। फ़्लैश बंद करें, फ़ोन को "
              "ऊपर से सीधा पकड़ें, और पूरा कार्ड फ़ोटो में आए।",
        "id": "Letakkan strip di kotak STRIP dengan tepi atasnya pada garis gelap. Matikan lampu "
              "kilat, pegang ponsel mendatar di atas kartu, dan pastikan seluruh kartu masuk dalam foto."},
    "camera_label": {"en": "\U0001F4F7 Take a photo", "hi": "\U0001F4F7 फ़ोटो लें",
                     "id": "\U0001F4F7 Ambil foto"},
    "camera_sending": {"en": "Sending…", "hi": "भेज रहे हैं…", "id": "Mengirim…"},
    "gallery": {"en": "Or choose from your gallery", "hi": "या गैलरी से चुनें",
                "id": "Atau pilih dari galeri"},
    "privacy_line": {
        "en": "Your photo is sent to the computer running this app to be read. The app does not save it.",
        "hi": "आपकी फ़ोटो पढ़ने के लिए इस ऐप को चलाने वाले कंप्यूटर पर भेजी जाती है। ऐप उसे सेव नहीं करता।",
        "id": "Foto Anda dikirim ke komputer yang menjalankan aplikasi ini untuk dibaca. "
              "Aplikasi tidak menyimpannya."},
    "retake": {"en": "Retake: {why}", "hi": "दोबारा फ़ोटो लें: {why}", "id": "Ambil foto ulang: {why}"},
    "urgent_banner": {
        "en": "**A warning sign is switched on: see a doctor urgently, whatever the photo shows.**",
        "hi": "**चेतावनी का लक्षण चालू है: फ़ोटो कुछ भी दिखाए, तुरंत डॉक्टर को दिखाएँ।**",
        "id": "**Tanda bahaya diaktifkan: segera temui dokter, apa pun hasil fotonya.**"},

    "result": {"en": "Result", "hi": "नतीजा", "id": "Hasil"},
    "adv_normal": {"en": "Normal", "hi": "सामान्य", "id": "Normal"},
    "adv_unsure": {"en": "Unsure — get a lab test", "hi": "पक्का नहीं — लैब जाँच करवाएँ",
                   "id": "Tidak yakin — lakukan tes laboratorium"},
    "adv_lab": {"en": "Get a lab test", "hi": "लैब जाँच करवाएँ", "id": "Lakukan tes laboratorium"},
    "adv_urgent": {"en": "See a doctor urgently", "hi": "तुरंत डॉक्टर को दिखाएँ",
                   "id": "Segera temui dokter"},
    "screening_only": {"en": "Screening only, not a diagnosis.", "hi": "केवल जाँच-पड़ताल, निदान नहीं।",
                       "id": "Hanya skrining, bukan diagnosis."},
    "name_protein": {"en": "Protein", "hi": "प्रोटीन", "id": "Protein"},
    "name_glucose": {"en": "Glucose", "hi": "ग्लूकोज़ (शुगर)", "id": "Glukosa (gula)"},
    "why_normal": {"en": "No protein or sugar found on this strip.",
                   "hi": "इस पट्टी पर प्रोटीन या शुगर नहीं मिली।",
                   "id": "Tidak ditemukan protein atau gula pada strip ini."},
    "why_protein": {"en": "Protein found in the urine.", "hi": "पेशाब में प्रोटीन मिला।",
                    "id": "Protein ditemukan dalam urine."},
    "why_glucose": {"en": "Sugar found in the urine.", "hi": "पेशाब में शुगर मिली।",
                    "id": "Gula ditemukan dalam urine."},
    "why_both": {"en": "Protein and sugar found in the urine.", "hi": "पेशाब में प्रोटीन और शुगर मिली।",
                 "id": "Protein dan gula ditemukan dalam urine."},
    "why_unsure": {"en": "The colours could not be matched clearly.",
                   "hi": "रंग साफ़ तौर पर मिलान नहीं हो सके।",
                   "id": "Warna tidak dapat dicocokkan dengan jelas."},
    "why_warning": {"en": "Warning sign reported: {signs}.",
                    "hi": "आपने चेतावनी का लक्षण बताया: {signs}।",
                    "id": "Tanda bahaya yang dilaporkan: {signs}."},
    "why_pregnant": {"en": "Pregnancy: haemoglobin should be checked by a blood test.",
                     "hi": "गर्भावस्था में हीमोग्लोबिन की जाँच रक्त परीक्षण से करवानी चाहिए।",
                     "id": "Kehamilan: hemoglobin perlu diperiksa dengan tes darah."},
    "why_symptoms": {"en": "Reported: {signs}.", "hi": "बताया गया: {signs}।",
                     "id": "Dilaporkan: {signs}."},
    "why_bp_severe": {"en": "Blood pressure {sys}/{dia} is very high.",
                      "hi": "रक्तचाप {sys}/{dia} बहुत ज़्यादा है।",
                      "id": "Tekanan darah {sys}/{dia} sangat tinggi."},
    "why_bp_high": {"en": "Blood pressure {sys}/{dia} is high.",
                    "hi": "रक्तचाप {sys}/{dia} ज़्यादा है।",
                    "id": "Tekanan darah {sys}/{dia} tinggi."},
    "why_bp_protein": {
        "en": "High blood pressure with protein in the urine can be a sign of pre-eclampsia.",
        "hi": "ज़्यादा रक्तचाप के साथ पेशाब में प्रोटीन प्री-एक्लेम्पसिया का संकेत हो सकता है।",
        "id": "Tekanan darah tinggi disertai protein dalam urine dapat menjadi tanda preeklamsia."},
    "lvl_negative": {"en": "negative", "hi": "कोई नहीं", "id": "tidak ada"},
    "lvl_unsure": {"en": "unsure", "hi": "पक्का नहीं", "id": "tidak yakin"},
    "lvl_trace": {"en": "trace", "hi": "बहुत कम", "id": "sedikit sekali"},
    "scale_less": {"en": "less", "hi": "कम", "id": "sedikit"},
    "scale_more": {"en": "more", "hi": "ज़्यादा", "id": "banyak"},
    "scale_this": {"en": "this strip", "hi": "आपकी पट्टी", "id": "strip Anda"},
    "scale_note": {"en": "Each + means more was found.", "hi": "हर + का मतलब है ज़्यादा मात्रा मिली।",
                   "id": "Setiap + berarti lebih banyak ditemukan."},
    "normal_note": {
        "en": "A normal strip does not rule out a problem. Keep antenatal appointments and blood "
              "pressure checks.",
        "hi": "सामान्य पट्टी का मतलब यह नहीं कि कोई समस्या नहीं है। गर्भावस्था की जाँचें और रक्तचाप की जाँच "
              "करवाते रहें।",
        "id": "Strip yang normal tidak menyingkirkan kemungkinan masalah. Tetaplah datang ke "
              "pemeriksaan kehamilan dan cek tekanan darah."},
    "btn_new": {"en": "New person", "hi": "नया व्यक्ति", "id": "Orang baru"},
    "btn_eyelid_also": {"en": "Also check the eyelid", "hi": "पलक की जाँच भी करें",
                        "id": "Periksa kelopak mata juga"},
    "btn_doctor": {"en": "Show to a doctor or nurse", "hi": "डॉक्टर या नर्स को दिखाएँ",
                   "id": "Tunjukkan ke dokter atau perawat"},
    "ref_intro": {"en": "Show this screen to a doctor or nurse.",
                  "hi": "यह स्क्रीन डॉक्टर या नर्स को दिखाएँ।",
                  "id": "Tunjukkan layar ini kepada dokter atau perawat."},
    "ref_save": {"en": "Take a screenshot or print this page.",
                 "hi": "इस पेज का स्क्रीनशॉट लें या प्रिंट करें।",
                 "id": "Ambil tangkapan layar atau cetak halaman ini."},
    "ref_back": {"en": "‹ Back to the result", "hi": "‹ नतीजे पर वापस", "id": "‹ Kembali ke hasil"},
}

# The reasons a photo can be refused (pipeline.Retake messages) in each language.
RETAKE = {
    "more than one card in the picture": (
        "फ़ोटो में एक से ज़्यादा कार्ड हैं", "ada lebih dari satu kartu dalam foto"),
    "card not fully visible": (
        "पूरा कार्ड दिखाई नहीं दे रहा", "kartu tidak terlihat seluruhnya"),
    "move closer, the card is too small in the photo": (
        "पास आएँ, फ़ोटो में कार्ड बहुत छोटा है", "dekatkan, kartu terlalu kecil dalam foto"),
    "hold the phone flat above the card": (
        "फ़ोन को कार्ड के ऊपर सीधा पकड़ें", "pegang ponsel mendatar di atas kartu"),
    "too dark, use more light (not the flash)": (
        "बहुत अँधेरा है, ज़्यादा रोशनी करें (फ़्लैश नहीं)",
        "terlalu gelap, tambah cahaya (jangan pakai lampu kilat)"),
    "glare on the card, change the angle": (
        "कार्ड पर चमक है, कोण बदलें", "ada silau pada kartu, ubah sudut"),
    "too bright, turn the flash off": (
        "बहुत तेज़ रोशनी है, फ़्लैश बंद करें", "terlalu terang, matikan lampu kilat"),
    "blurry photo, hold the phone still": (
        "फ़ोटो धुंधली है, फ़ोन को स्थिर रखें", "foto buram, pegang ponsel dengan stabil"),
    "card colours cannot be corrected, avoid shadows and coloured light": (
        "कार्ड के रंग ठीक नहीं किए जा सके, छाया और रंगीन रोशनी से बचें",
        "warna kartu tidak dapat dikoreksi, hindari bayangan dan cahaya berwarna"),
    "glare on the strip, blot it and change the angle": (
        "पट्टी पर चमक है, उसे पोंछें और कोण बदलें", "ada silau pada strip, lap dan ubah sudut"),
    "the strip is not lined up with the marks": (
        "पट्टी निशानों के साथ सीध में नहीं है", "strip tidak sejajar dengan tanda"),
    "this file is not a JPEG or PNG photo": (
        "यह फ़ाइल JPEG या PNG फ़ोटो नहीं है", "berkas ini bukan foto JPEG atau PNG"),
}
NO_PAD = re.compile(r"no (\w+) pad found, lay the strip on the marked spot")
NO_PAD_TEXT = {"zh": "未找到{analyte}色块，请把试纸放在标记位置",
               "hi": "{analyte} का पैड नहीं मिला, पट्टी को निशान वाली जगह पर रखें",
               "id": "pad {analyte} tidak ditemukan, letakkan strip pada tempat yang ditandai"}


def tr(lang, key, **fields):
    entry = S[key]
    text = entry.get(lang) or entry["en"]
    return text.format(**fields) if fields else text


def retake(lang, message):
    """A pipeline refusal reason in the chosen language (English if unknown)."""
    if lang == "en":
        return message
    column = {"hi": 0, "id": 1, "zh": 2}.get(lang)
    if column is None:
        return message
    if message in RETAKE:
        return RETAKE[message][column]
    found = NO_PAD.fullmatch(message)
    if found and lang in NO_PAD_TEXT:
        return NO_PAD_TEXT[lang].format(analyte=tr(lang, "name_" + found[1]))
    return message


# ---- Chinese (Simplified) ----
ZH = {
    "notice": "仅用于初步筛查。不是医疗器械，也不是诊断。",
    "tagline": "为女性准备的快速颜色检查",
    "language": "语言",
    "btn_strip": "尿试纸检查", "btn_eyelid": "眼睑检查（实验性）", "btn_nail": "指甲检查（实验性）",
    "btn_learn": "了解症状", "home": "‹ 首页",
    "how_title": "使用方法",
    "step1_t": "回答几个问题", "step1_d": "即使还没拍照，危险信号也很重要。",
    "step2_t": "放好颜色卡", "step2_d": "同一张卡可用于所有检查。",
    "step3_t": "拍照", "step3_d": "颜色卡能显示光线如何改变了颜色。",
    "step4_t": "获得下一步建议", "step4_d": "正常、做化验，或尽快就医。",
    "banner_1": "留意身体信号，及时检查。", "banner_2": "您的健康很重要！",
    "privacy_title": "网络与隐私",
    "privacy_body": "本页面需要联网：您的照片会发送到服务器进行识别。不会保存任何内容：没有账号、没有历史记录，"
                    "点击“新的人”或关闭页面后，照片不会被保留。",
    "q_title": "几个问题", "q_caption": "请打开所有符合您情况的选项。",
    "q_about": "关于您", "q_warning": "危险信号", "q_lately": "最近", "q_pregnant": "怀孕",
    "sign_headache": "严重头痛或视物模糊", "sign_rib_pain": "肋骨下方疼痛",
    "sign_swelling": "脸或手突然肿胀", "sign_fainting": "晕倒、胸痛，或休息时也气短",
    "sign_tired": "异常疲倦或乏力", "sign_dizzy": "经常头晕", "sign_periods": "月经量多",
    "next_photo": "下一步：拍照",
    "bp_title": "血压（可选）", "bp_help": "用血压计测量，例如 120 和 80。",
    "bp_top": "上面的数字（收缩压）", "bp_bottom": "下面的数字（舒张压）",
    "bp_bad": "请检查数字：上面的数字应大于下面的数字。",
    "strip_title": "尿试纸", "strip_ribbon": "蛋白质和葡萄糖",
    "strip_how": "把试纸放在标有 STRIP 的方框内，上端对齐深色线。关闭闪光灯，手机水平拿在上方，"
                 "让整张卡片都入镜。",
    "camera_label": "\U0001F4F7 拍照", "camera_sending": "发送中…",
    "gallery": "或从相册选择",
    "privacy_line": "您的照片会发送到运行本应用的电脑进行识别。应用不会保存照片。",
    "retake": "请重新拍照：{why}",
    "urgent_banner": "**已打开危险信号：无论照片结果如何，请尽快就医。**",
    "result": "结果",
    "adv_normal": "正常", "adv_unsure": "不确定——请做化验", "adv_lab": "请做化验",
    "adv_urgent": "请尽快就医",
    "screening_only": "仅为初步筛查，不是诊断。",
    "name_protein": "蛋白质", "name_glucose": "葡萄糖（糖）",
    "why_normal": "这条试纸上没有发现蛋白质或糖。",
    "why_protein": "尿中发现蛋白质。", "why_glucose": "尿中发现糖。",
    "why_both": "尿中发现蛋白质和糖。",
    "why_unsure": "颜色无法清楚匹配。",
    "why_warning": "您报告了危险信号：{signs}。",
    "why_pregnant": "怀孕期间：血红蛋白应通过验血检查。",
    "why_symptoms": "已报告：{signs}。",
    "why_bp_severe": "血压 {sys}/{dia} 非常高。", "why_bp_high": "血压 {sys}/{dia} 偏高。",
    "why_bp_protein": "高血压同时尿中有蛋白质，可能是子痫前期的信号。",
    "lvl_negative": "阴性", "lvl_unsure": "不确定", "lvl_trace": "微量",
    "scale_less": "较少", "scale_more": "较多", "scale_this": "您的试纸",
    "scale_note": "每多一个 + 表示发现的量更多。",
    "normal_note": "试纸正常并不能排除问题。请继续做产检并检查血压。",
    "btn_new": "新的人", "btn_eyelid_also": "也检查眼睑", "btn_doctor": "给医生或护士看",
    "ref_intro": "请把此屏幕给医生或护士看。", "ref_save": "请截屏或打印此页面。",
    "ref_back": "‹ 返回结果",
}
for _key, _zh in ZH.items():
    S[_key]["zh"] = _zh

ZH_RETAKE = {
    "more than one card in the picture": "照片中有多张卡片",
    "card not fully visible": "卡片没有完整入镜",
    "move closer, the card is too small in the photo": "请靠近一些，照片中的卡片太小",
    "hold the phone flat above the card": "请把手机水平拿在卡片上方",
    "too dark, use more light (not the flash)": "太暗，请增加光线（不要用闪光灯）",
    "glare on the card, change the angle": "卡片上有反光，请换个角度",
    "too bright, turn the flash off": "太亮，请关闭闪光灯",
    "blurry photo, hold the phone still": "照片模糊，请拿稳手机",
    "card colours cannot be corrected, avoid shadows and coloured light": "卡片颜色无法校正，请避开阴影和彩色光线",
    "glare on the strip, blot it and change the angle": "试纸上有反光，请擦干并换个角度",
    "the strip is not lined up with the marks": "试纸没有对准标记",
    "this file is not a JPEG or PNG photo": "此文件不是 JPEG 或 PNG 照片",
}
for _message, _zh in ZH_RETAKE.items():
    RETAKE[_message] = RETAKE[_message] + (_zh,)


# ---- Offline version: the photo never leaves the phone ----
S["privacy_line"] = {
    "en": "Your photo is read on this phone. It is not sent anywhere and the app does not save it.",
    "hi": "आपकी फ़ोटो इसी फ़ोन पर पढ़ी जाती है। इसे कहीं नहीं भेजा जाता और ऐप इसे सेव नहीं करता।",
    "id": "Foto Anda dibaca di ponsel ini. Foto tidak dikirim ke mana pun dan aplikasi tidak menyimpannya.",
    "zh": "您的照片在本手机上识别，不会发送到任何地方，应用也不会保存。"}
S["privacy_body"] = {
    "en": "After one visit with internet, this page works offline. Your photo is read on this phone "
          "and is not sent anywhere. Nothing is saved: there is no account and no history, and the "
          "photo is gone after you press New person or close the page.",
    "hi": "इंटरनेट के साथ एक बार खोलने के बाद यह पेज बिना इंटरनेट के काम करता है। आपकी फ़ोटो इसी फ़ोन पर पढ़ी "
          "जाती है और कहीं नहीं भेजी जाती। कुछ भी सेव नहीं होता: कोई खाता या इतिहास नहीं है, और ‘नया व्यक्ति’ "
          "दबाने या पेज बंद करने के बाद फ़ोटो नहीं रहती।",
    "id": "Setelah dibuka sekali dengan internet, halaman ini bekerja tanpa internet. Foto Anda dibaca "
          "di ponsel ini dan tidak dikirim ke mana pun. Tidak ada yang disimpan: tidak ada akun dan "
          "riwayat, dan foto hilang setelah Anda menekan Orang baru atau menutup halaman.",
    "zh": "联网打开一次后，本页面无需网络即可使用。您的照片在本手机上识别，不会发送到任何地方。"
          "不会保存任何内容：没有账号、没有历史记录，点击“新的人”或关闭页面后照片即被清除。"}
