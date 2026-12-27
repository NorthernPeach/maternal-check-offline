"""Words shown to the user: English, Hindi, Indonesian, Simplified and Traditional Chinese.

The translations were written by Claude (Traditional Chinese converted from the
Simplified with OpenCC), not by a translator. A native speaker must check them,
the medical wording above all, before real people use them. The "Learn the signs"
pages are English only, and so is the card shown to a doctor.
"""
from .text_hant import HANT, HANT_RETAKE

LANGUAGES = {"en": "English", "hi": "हिन्दी", "id": "Bahasa Indonesia",
             "zh": "简体中文", "zh_Hant": "繁體中文"}

# key: (English, Hindi, Indonesian, Simplified Chinese)
WORDS = {
    "notice": (
        "Screening only. Not a medical device and not a diagnosis.",
        "केवल जाँच-पड़ताल के लिए। यह चिकित्सा उपकरण नहीं है और निदान नहीं है।",
        "Hanya untuk skrining. Bukan alat medis dan bukan diagnosis.",
        "仅用于初步筛查。不是医疗器械，也不是诊断。"),
    "tagline": (
        "Urine, eyelid and fingernail in one check",
        "पेशाब, पलक और नाखून: एक ही जाँच में",
        "Urine, kelopak mata, dan kuku dalam satu pemeriksaan",
        "尿液、眼睑、指甲，一次完成检查"),
    "language": ("Language", "भाषा", "Bahasa", "语言"),
    "home": ("‹ Home", "‹ होम", "‹ Beranda", "‹ 首页"),
    "btn_start": ("Start the check", "जाँच शुरू करें", "Mulai pemeriksaan", "开始检查"),
    "btn_learn": ("Learn the signs", "लक्षण जानें", "Kenali tanda-tandanya", "了解症状"),
    "how_title": ("How it works", "यह कैसे काम करता है", "Cara kerjanya", "使用方法"),
    "step1_t": ("Answer a few questions", "कुछ सवालों के जवाब दें", "Jawab beberapa pertanyaan", "回答几个问题"),
    "step1_d": (
        "Warning signs matter even before a photo.",
        "फ़ोटो से पहले भी चेतावनी के लक्षण मायने रखते हैं।",
        "Tanda bahaya penting bahkan sebelum foto.",
        "即使还没拍照，危险信号也很重要。"),
    "step2_t": ("Test the urine", "पेशाब की जाँच करें", "Periksa urine", "检测尿液"),
    "step2_d": (
        "Lay the strip on the card and take a photo.",
        "पट्टी को कार्ड पर रखें और फ़ोटो लें।",
        "Letakkan strip pada kartu lalu ambil foto.",
        "把试纸放在卡片上并拍照。"),
    "step3_t": ("Check the eyelid", "पलक जाँचें", "Periksa kelopak mata", "检查眼睑"),
    "step3_d": (
        "Photograph the lower eyelid with the card, then tap it.",
        "निचली पलक की कार्ड के साथ फ़ोटो लें, फिर उस पर टैप करें।",
        "Foto kelopak mata bawah bersama kartu, lalu ketuk.",
        "把下眼睑和卡片一起拍下来，然后点它。"),
    "step4_t": ("Check a fingernail", "नाखून जाँचें", "Periksa kuku", "检查指甲"),
    "step4_d": (
        "Rest a finger on the card and tap the nail.",
        "एक उँगली कार्ड पर रखें और नाखून पर टैप करें।",
        "Letakkan jari pada kartu lalu ketuk kukunya.",
        "把手指放在卡片上，然后点指甲。"),
    "step5_t": ("Get one result", "एक नतीजा पाएँ", "Dapatkan satu hasil", "得到一个结果"),
    "step5_d": (
        "Normal, a lab test, or see a doctor.",
        "सामान्य, लैब जाँच, या डॉक्टर को दिखाएँ।",
        "Normal, tes laboratorium, atau temui dokter.",
        "正常、做化验，或尽快就医。"),
    "step_of": ("Step {n} of {total}", "चरण {n} / {total}", "Langkah {n} dari {total}", "第 {n} 步，共 {total} 步"),
    "banner_1": ("Notice the signs and get checked.", "लक्षणों पर ध्यान दें और जाँच करवाएँ।",
                 "Kenali tanda-tandanya dan periksakan diri.", "留意身体信号，及时检查。"),
    "banner_2": ("YOUR HEALTH MATTERS!", "आपकी सेहत मायने रखती है!", "KESEHATAN ANDA PENTING!", "您的健康很重要！"),
    "privacy_title": ("Internet and privacy", "इंटरनेट और निजता", "Internet dan privasi", "网络与隐私"),
    "privacy_body": (
        "This page needs internet: your photos are sent to a server to be read. Nothing is saved: "
        "there is no account and no history, and photos are not kept after you press New person "
        "or close the page.",
        "इस पेज के लिए इंटरनेट चाहिए: आपकी फ़ोटो पढ़ने के लिए एक सर्वर पर भेजी जाती हैं। कुछ भी सेव नहीं "
        "होता: कोई खाता या इतिहास नहीं है, और ‘नया व्यक्ति’ दबाने या पेज बंद करने के बाद फ़ोटो नहीं रखी जातीं।",
        "Halaman ini butuh internet: foto Anda dikirim ke server untuk dibaca. Tidak ada yang disimpan: "
        "tidak ada akun dan riwayat, dan foto tidak disimpan setelah Anda menekan Orang baru atau "
        "menutup halaman.",
        "本页面需要联网：您的照片会发送到服务器进行识别。不会保存任何内容：没有账号、没有历史记录，"
        "点击“新的人”或关闭页面后，照片不会被保留。"),
    "privacy_line": (
        "Your photo is sent to the computer running this app to be read. The app does not save it.",
        "आपकी फ़ोटो पढ़ने के लिए इस ऐप को चलाने वाले कंप्यूटर पर भेजी जाती है। ऐप उसे सेव नहीं करता।",
        "Foto Anda dikirim ke komputer yang menjalankan aplikasi ini untuk dibaca. Aplikasi tidak menyimpannya.",
        "您的照片会发送到运行本应用的电脑进行识别。应用不会保存照片。"),
    "test_setup": (
        "Test setup: colours and cut-offs are set for the printed MOCK card, strips and swatches, not real tests.",
        "परीक्षण सेटअप: रंग और सीमाएँ छपे हुए नकली कार्ड, पट्टियों और रंग-नमूनों के लिए तय हैं, असली जाँच के लिए नहीं।",
        "Mode uji coba: warna dan batas diatur untuk kartu, strip, dan contoh warna TIRUAN yang dicetak, bukan tes asli.",
        "测试版本：颜色和界限是按打印的模拟卡片、试纸和色样设定的，不是真实检测。"),

    "q_title": ("A few questions", "कुछ सवाल", "Beberapa pertanyaan", "几个问题"),
    "q_caption": ("Switch on everything that applies.", "जो भी लागू हो उसे चालू करें।",
                  "Aktifkan semua yang sesuai.", "请打开所有符合您情况的选项。"),
    "q_about": ("About", "आपके बारे में", "Tentang Anda", "关于您"),
    "q_warning": ("Warning signs", "चेतावनी के लक्षण", "Tanda bahaya", "危险信号"),
    "q_lately": ("Lately", "हाल में", "Akhir-akhir ini", "最近"),
    "q_pregnant": ("Pregnant", "गर्भवती", "Hamil", "怀孕"),
    "sign_headache": ("Severe headache or blurred vision", "तेज़ सिरदर्द या धुंधला दिखना",
                      "Sakit kepala hebat atau penglihatan kabur", "严重头痛或视物模糊"),
    "sign_rib_pain": ("Pain under the ribs", "पसलियों के नीचे दर्द", "Nyeri di bawah tulang rusuk", "肋骨下方疼痛"),
    "sign_swelling": ("Sudden swelling of the face or hands", "चेहरे या हाथों में अचानक सूजन",
                      "Wajah atau tangan tiba-tiba bengkak", "脸或手突然肿胀"),
    "sign_fainting": ("Fainting, chest pain, or breathless at rest", "बेहोशी, सीने में दर्द, या आराम में भी साँस फूलना",
                      "Pingsan, nyeri dada, atau sesak napas saat istirahat", "晕倒、胸痛，或休息时也气短"),
    "sign_tired": ("Unusually tired or weak", "असामान्य रूप से थकान या कमज़ोरी", "Sangat lelah atau lemas", "异常疲倦或乏力"),
    "sign_dizzy": ("Often dizzy", "अक्सर चक्कर आना", "Sering pusing", "经常头晕"),
    "sign_periods": ("Heavy periods", "माहवारी में ज़्यादा रक्तस्राव", "Haid yang deras", "月经量多"),
    "bp_title": ("Blood pressure (optional)", "रक्तचाप (वैकल्पिक)", "Tekanan darah (opsional)", "血压（可选）"),
    "bp_help": ("From a blood pressure machine, for example 120 and 80.", "रक्तचाप मशीन से, जैसे 120 और 80।",
                "Dari alat tensi, misalnya 120 dan 80.", "用血压计测量，例如 120 和 80。"),
    "bp_top": ("Top number (systolic)", "ऊपर की संख्या (सिस्टोलिक)", "Angka atas (sistolik)", "上面的数字（收缩压）"),
    "bp_bottom": ("Bottom number (diastolic)", "नीचे की संख्या (डायस्टोलिक)", "Angka bawah (diastolik)", "下面的数字（舒张压）"),
    "bp_bad": (
        "Please check the numbers: the top number should be higher than the bottom one.",
        "कृपया संख्याएँ जाँचें: ऊपर की संख्या नीचे की संख्या से बड़ी होनी चाहिए।",
        "Periksa kembali angkanya: angka atas harus lebih besar dari angka bawah.",
        "请检查数字：上面的数字应大于下面的数字。"),

    "next_urine": ("Next: urine test", "आगे: पेशाब की जाँच", "Lanjut: tes urine", "下一步：尿液检测"),
    "next_eyelid": ("Next: eyelid", "आगे: पलक", "Lanjut: kelopak mata", "下一步：眼睑"),
    "next_nail": ("Next: fingernail", "आगे: नाखून", "Lanjut: kuku", "下一步：指甲"),
    "next_result": ("See the result", "नतीजा देखें", "Lihat hasil", "查看结果"),
    "skip_step": ("Skip this step", "यह चरण छोड़ें", "Lewati langkah ini", "跳过此步"),

    "camera_label": ("\U0001F4F7 Take a photo", "\U0001F4F7 फ़ोटो लें", "\U0001F4F7 Ambil foto", "\U0001F4F7 拍照"),
    "camera_sending": ("Sending…", "भेज रहे हैं…", "Mengirim…", "发送中…"),
    "gallery": ("Or choose from your gallery", "या गैलरी से चुनें", "Atau pilih dari galeri", "或从相册选择"),
    "retake": ("Retake: {why}", "दोबारा फ़ोटो लें: {why}", "Ambil foto ulang: {why}", "请重新拍照：{why}"),
    "urgent_banner": (
        "**A warning sign: see a doctor urgently, whatever the photos show.**",
        "**चेतावनी का लक्षण: फ़ोटो कुछ भी दिखाएँ, तुरंत डॉक्टर को दिखाएँ।**",
        "**Ada tanda bahaya: segera temui dokter, apa pun hasil fotonya.**",
        "**有危险信号：无论照片结果如何，请尽快就医。**"),

    "strip_title": ("Urine strip", "मूत्र पट्टी", "Strip urine", "尿试纸"),
    "strip_ribbon": ("All ten pads", "सभी दस पैड", "Sepuluh bantalan", "全部十个色块"),
    "strip_how": (
        "Lay the strip in the slot on the card with its tip at the left end. Turn the flash off, hold "
        "the phone flat above, with the whole card in the picture.",
        "पट्टी को कार्ड के खाँचे में रखें, उसका सिरा बाएँ छोर पर हो। फ़्लैश बंद करें, फ़ोन को ऊपर से सीधा "
        "पकड़ें, और पूरा कार्ड फ़ोटो में आए।",
        "Letakkan strip di tempatnya pada kartu dengan ujungnya di sisi kiri. Matikan lampu kilat, pegang "
        "ponsel mendatar di atas, dan pastikan seluruh kartu masuk dalam foto.",
        "把试纸放在卡片的试纸槽里，尖端对齐左端。关闭闪光灯，手机水平拿在上方，让整张卡片都入镜。"),

    "eye_title": ("Eyelid", "पलक", "Kelopak mata", "眼睑"),
    "experimental": ("Experimental", "प्रायोगिक", "Eksperimen", "实验性"),
    "eye_warning": (
        "Experimental. The cut-offs are set on printed colour samples, not on people. It cannot "
        "diagnose or rule out anaemia or jaundice.",
        "प्रायोगिक। सीमाएँ छपे रंग-नमूनों पर तय की गई हैं, लोगों पर नहीं। यह खून की कमी या पीलिया का निदान "
        "नहीं कर सकता, न उसे नकार सकता है।",
        "Eksperimen. Batasnya diatur dari contoh warna cetak, bukan dari orang. Tidak dapat mendiagnosis "
        "atau menyingkirkan anemia atau penyakit kuning.",
        "实验性功能。界限是按打印色样设定的，不是按真人设定的。它不能诊断或排除贫血或黄疸。"),
    "eye_how": (
        "Pull the lower eyelid down. Photograph it together with the whole card, the card flat and facing the phone.",
        "निचली पलक को नीचे खींचें। उसे पूरे कार्ड के साथ फ़ोटो में लें, कार्ड सीधा और फ़ोन की ओर हो।",
        "Tarik kelopak mata bawah ke bawah. Foto bersama seluruh kartu, kartu rata dan menghadap ponsel.",
        "把下眼睑向下拉开。与整张卡片一起拍照，卡片放平并朝向手机。"),
    "eye_what": ("What are you tapping?", "आप किस पर टैप कर रही हैं?", "Apa yang Anda ketuk?", "您要点哪里？"),
    "eye_inner": ("Inner lower eyelid", "निचली पलक का भीतरी भाग", "Bagian dalam kelopak bawah", "下眼睑内侧"),
    "eye_white": ("White of the eye (optional)", "आँख का सफ़ेद भाग (वैकल्पिक)", "Bagian putih mata (opsional)", "眼白（可选）"),
    "tap_eyelid": (
        "Tap the middle of the inner lower eyelid.",
        "निचली पलक के भीतरी भाग के बीच में टैप करें।",
        "Ketuk bagian tengah dalam kelopak mata bawah.",
        "请点下眼睑内侧的中间。"),
    "tap_white": ("Tap the white of the eye.", "आँख के सफ़ेद भाग पर टैप करें।", "Ketuk bagian putih mata.", "请点眼白。"),
    "eye_normal": ("No strong signs of pallor", "पीलेपन या फीकेपन के साफ़ संकेत नहीं",
                   "Tidak ada tanda pucat yang jelas", "没有明显苍白迹象"),
    "eye_pale": ("The eyelid looks pale", "पलक फीकी दिखती है", "Kelopak mata tampak pucat", "眼睑看起来偏白"),
    "eye_very_pale": ("The eyelid looks very pale", "पलक बहुत फीकी दिखती है",
                      "Kelopak mata tampak sangat pucat", "眼睑看起来非常苍白"),
    "eye_clear": ("No yellow seen in the white of the eye", "आँख के सफ़ेद भाग में पीलापन नहीं दिखा",
                  "Tidak terlihat kuning di bagian putih mata", "眼白未见发黄"),
    "eye_yellow": ("The white of the eye looks yellow", "आँख का सफ़ेद भाग पीला दिखता है",
                   "Bagian putih mata tampak kuning", "眼白看起来发黄"),
    "redness_note": (
        "Colour value {value} (cut-offs {cuts}). Placeholders, not clinically validated.",
        "रंग मान {value} (सीमाएँ {cuts})। ये अस्थायी हैं, चिकित्सकीय रूप से जाँची नहीं गई हैं।",
        "Nilai warna {value} (batas {cuts}). Sementara, belum divalidasi secara klinis.",
        "颜色数值 {value}（界限 {cuts}）。仅为占位设定，未经临床验证。"),

    "nail_title": ("Fingernail", "नाखून", "Kuku", "指甲"),
    "nail_warning": (
        "Experimental. The cut-off is set on printed colour samples, not on people. It cannot diagnose "
        "or rule out anaemia, and it never gives a haemoglobin number.",
        "प्रायोगिक। सीमा छपे रंग-नमूनों पर तय की गई है, लोगों पर नहीं। यह खून की कमी का निदान नहीं कर सकता, "
        "न उसे नकार सकता है, और हीमोग्लोबिन का अंक कभी नहीं बताता।",
        "Eksperimen. Batasnya diatur dari contoh warna cetak, bukan dari orang. Tidak dapat mendiagnosis "
        "atau menyingkirkan anemia, dan tidak pernah memberikan angka hemoglobin.",
        "实验性功能。界限是按打印色样设定的，不是按真人设定的。它不能诊断或排除贫血，也不会给出血红蛋白数值。"),
    "nail_before": ("Before the photo", "फ़ोटो से पहले", "Sebelum foto", "拍照前"),
    "nail_polish": ("Take off nail polish and false nails.", "नेल पॉलिश और नकली नाखून हटा दें।",
                    "Hapus cat kuku dan lepas kuku palsu.", "卸掉指甲油和假指甲。"),
    "nail_warm": ("Warm your hands: cold hands make nails look pale.", "हाथ गर्म करें: ठंडे हाथों से नाखून फीके दिखते हैं।",
                  "Hangatkan tangan: tangan dingin membuat kuku tampak pucat.", "先把手捂暖：手冷时指甲会显得苍白。"),
    "nail_press": ("Flash off. Do not press the finger hard.", "फ़्लैश बंद रखें। उँगली को ज़ोर से न दबाएँ।",
                   "Matikan lampu kilat. Jangan tekan jari terlalu keras.", "关闭闪光灯。手指不要用力按压。"),
    "nail_how": (
        "Rest a finger on the card's finger space, nail up, with the whole card in the picture.",
        "उँगली को कार्ड पर उँगली वाली जगह पर रखें, नाखून ऊपर, और पूरा कार्ड फ़ोटो में आए।",
        "Letakkan jari di tempat jari pada kartu, kuku menghadap atas, dengan seluruh kartu dalam foto.",
        "把手指放在卡片的手指位置，指甲朝上，让整张卡片都入镜。"),
    "nail_cold": ("My hands are cold", "मेरे हाथ ठंडे हैं", "Tangan saya dingin", "我的手很冷"),
    "tap_nail": ("Tap the middle of the nail.", "नाखून के बीच में टैप करें।", "Ketuk bagian tengah kuku.", "请点指甲中间。"),
    "nail_pale": ("Possible anaemia: get a blood test", "खून की कमी हो सकती है: रक्त जाँच करवाएँ",
                  "Mungkin anemia: lakukan tes darah", "可能贫血：请验血"),
    "nail_unsure": ("Not sure: retake the photo", "पक्का नहीं: दोबारा फ़ोटो लें",
                    "Tidak yakin: ambil foto ulang", "不确定：请重新拍照"),
    "nail_pale_d": ("Ask for a haemoglobin test at a clinic.", "क्लिनिक में हीमोग्लोबिन जाँच करवाएँ।",
                    "Minta tes hemoglobin di klinik.", "请到诊所检查血红蛋白。"),
    "nail_unsure_d": (
        "This check cannot say you are fine. If you feel unwell, get a blood test anyway.",
        "यह जाँच यह नहीं बता सकती कि आप ठीक हैं। तबीयत ठीक न लगे तो रक्त जाँच करवाएँ।",
        "Pemeriksaan ini tidak bisa menyatakan Anda sehat. Jika merasa tidak enak badan, tetap lakukan tes darah.",
        "本项检查无法说明您没问题。如果感觉不适，仍请验血。"),
    "nail_cold_d": ("Your hands are cold. Warm them, then retake.", "आपके हाथ ठंडे हैं। गर्म करके दोबारा फ़ोटो लें।",
                    "Tangan Anda dingin. Hangatkan lalu foto ulang.", "您的手很冷。请捂暖后重新拍照。"),

    "result": ("Result", "नतीजा", "Hasil", "结果"),
    "urine_result": ("Urine strip result", "मूत्र पट्टी का नतीजा", "Hasil strip urine", "尿试纸结果"),
    "adv_normal": ("Normal", "सामान्य", "Normal", "正常"),
    "adv_unsure": ("Unsure — get a lab test", "पक्का नहीं — लैब जाँच करवाएँ",
                   "Tidak yakin — lakukan tes laboratorium", "不确定——请做化验"),
    "adv_lab": ("Get a lab test", "लैब जाँच करवाएँ", "Lakukan tes laboratorium", "请做化验"),
    "adv_urgent": ("See a doctor urgently", "तुरंत डॉक्टर को दिखाएँ", "Segera temui dokter", "请尽快就医"),
    "screening_only": ("Screening only, not a diagnosis.", "केवल जाँच-पड़ताल, निदान नहीं।",
                       "Hanya skrining, bukan diagnosis.", "仅为初步筛查，不是诊断。"),
    "name_leu": ("White blood cells (LEU)", "श्वेत रक्त कोशिकाएँ (LEU)", "Sel darah putih (LEU)", "白细胞 (LEU)"),
    "name_nit": ("Nitrite (NIT)", "नाइट्राइट (NIT)", "Nitrit (NIT)", "亚硝酸盐 (NIT)"),
    "name_uro": ("Urobilinogen (URO)", "यूरोबिलिनोजन (URO)", "Urobilinogen (URO)", "尿胆原 (URO)"),
    "name_pro": ("Protein (PRO)", "प्रोटीन (PRO)", "Protein (PRO)", "蛋白质 (PRO)"),
    "name_ph": ("Acidity (pH)", "अम्लता (pH)", "Keasaman (pH)", "酸碱度 (pH)"),
    "name_blo": ("Blood (BLO)", "रक्त (BLO)", "Darah (BLO)", "隐血 (BLO)"),
    "name_sg": ("Concentration (SG)", "सांद्रता (SG)", "Kepekatan (SG)", "比重 (SG)"),
    "name_ket": ("Ketones (KET)", "कीटोन (KET)", "Keton (KET)", "酮体 (KET)"),
    "name_bil": ("Bilirubin (BIL)", "बिलीरुबिन (BIL)", "Bilirubin (BIL)", "胆红素 (BIL)"),
    "name_glu": ("Sugar (GLU)", "शुगर (GLU)", "Gula (GLU)", "葡萄糖 (GLU)"),
    "lvl_negative": ("negative", "कोई नहीं", "negatif", "阴性"),
    "lvl_normal": ("normal", "सामान्य", "normal", "正常"),
    "lvl_positive": ("positive", "मौजूद", "positif", "阳性"),
    "lvl_trace": ("trace", "बहुत कम", "sedikit sekali", "微量"),
    "lvl_small": ("small", "थोड़ा", "sedikit", "少量"),
    "lvl_moderate": ("moderate", "मध्यम", "sedang", "中量"),
    "lvl_large": ("large", "ज़्यादा", "banyak", "大量"),
    "lvl_unsure": ("unsure", "पक्का नहीं", "tidak yakin", "不确定"),
    "other_pads": ("The other pads", "बाकी पैड", "Bantalan lainnya", "其他色块"),
    "scale_less": ("less", "कम", "sedikit", "较少"),
    "scale_more": ("more", "ज़्यादा", "banyak", "较多"),
    "scale_this": ("this strip", "आपकी पट्टी", "strip Anda", "您的试纸"),
    "scale_note": ("Each + means more was found.", "हर + का मतलब है ज़्यादा मात्रा मिली।",
                   "Setiap + berarti lebih banyak ditemukan.", "每多一个 + 表示发现的量更多。"),
    "normal_note": (
        "A normal result does not rule out a problem. Keep antenatal appointments and blood pressure checks.",
        "सामान्य नतीजे का मतलब यह नहीं कि कोई समस्या नहीं है। गर्भावस्था की जाँचें और रक्तचाप की जाँच करवाते रहें।",
        "Hasil normal tidak menyingkirkan kemungkinan masalah. Tetaplah datang ke pemeriksaan kehamilan dan cek tekanan darah.",
        "结果正常并不能排除问题。请继续做产检并检查血压。"),

    "why_heading": ("Why", "क्यों", "Alasan", "原因"),
    "why_clear": ("Nothing unusual was found in these checks.", "इन जाँचों में कुछ असामान्य नहीं मिला।",
                  "Tidak ditemukan hal yang tidak biasa pada pemeriksaan ini.", "这几项检查未发现异常。"),
    "why_protein": ("Protein found in the urine.", "पेशाब में प्रोटीन मिला।", "Protein ditemukan dalam urine.", "尿中发现蛋白质。"),
    "why_glucose": ("Sugar found in the urine.", "पेशाब में शुगर मिली।", "Gula ditemukan dalam urine.", "尿中发现糖。"),
    "why_ketones": ("Ketones found in the urine.", "पेशाब में कीटोन मिले।", "Keton ditemukan dalam urine.", "尿中发现酮体。"),
    "why_infection": ("Signs of a possible urine infection.", "पेशाब के संक्रमण के संभावित संकेत।",
                      "Ada tanda kemungkinan infeksi saluran kemih.", "有尿路感染的可能迹象。"),
    "why_pigments": (
        "Blood or liver pigments found in the urine.",
        "पेशाब में खून या लिवर के रंजक मिले।",
        "Darah atau pigmen hati ditemukan dalam urine.",
        "尿中发现血液或肝脏色素。"),
    "why_unsure": ("Some strip colours could not be matched clearly.", "पट्टी के कुछ रंग साफ़ तौर पर मिलान नहीं हो सके।",
                   "Beberapa warna strip tidak dapat dicocokkan dengan jelas.", "试纸上的部分颜色无法清楚匹配。"),
    "why_nail": ("The nail bed looks pale.", "नाखून का तल फीका दिखता है।", "Dasar kuku tampak pucat.", "甲床看起来苍白。"),
    "why_warning": ("Warning sign reported: {signs}.", "आपने चेतावनी का लक्षण बताया: {signs}।",
                    "Tanda bahaya yang dilaporkan: {signs}.", "您报告了危险信号：{signs}。"),
    "why_pregnant": ("Pregnancy: haemoglobin should be checked by a blood test.",
                     "गर्भावस्था में हीमोग्लोबिन की जाँच रक्त परीक्षण से करवानी चाहिए।",
                     "Kehamilan: hemoglobin perlu diperiksa dengan tes darah.", "怀孕期间：血红蛋白应通过验血检查。"),
    "why_symptoms": ("Reported: {signs}.", "बताया गया: {signs}।", "Dilaporkan: {signs}.", "已报告：{signs}。"),
    "why_bp_severe": ("Blood pressure {sys}/{dia} is very high.", "रक्तचाप {sys}/{dia} बहुत ज़्यादा है।",
                      "Tekanan darah {sys}/{dia} sangat tinggi.", "血压 {sys}/{dia} 非常高。"),
    "why_bp_high": ("Blood pressure {sys}/{dia} is high.", "रक्तचाप {sys}/{dia} ज़्यादा है।",
                    "Tekanan darah {sys}/{dia} tinggi.", "血压 {sys}/{dia} 偏高。"),
    "why_bp_protein": (
        "High blood pressure with protein in the urine can be a sign of pre-eclampsia.",
        "ज़्यादा रक्तचाप के साथ पेशाब में प्रोटीन प्री-एक्लेम्पसिया का संकेत हो सकता है।",
        "Tekanan darah tinggi disertai protein dalam urine dapat menjadi tanda preeklamsia.",
        "高血压同时尿中有蛋白质，可能是子痫前期的信号。"),
    "why_incomplete": ("Not all checks were done.", "सभी जाँचें पूरी नहीं हुईं।",
                       "Tidak semua pemeriksaan dilakukan.", "并非所有检查都已完成。"),

    "final_title": ("Your result", "आपका नतीजा", "Hasil Anda", "您的结果"),
    "final_ribbon": ("From all your checks", "आपकी सभी जाँचों से", "Dari semua pemeriksaan", "综合各项检查"),
    "todo": ("What to do", "क्या करें", "Yang perlu dilakukan", "下一步怎么做"),
    "do_normal": ("Keep your antenatal visits. If you feel unwell, see a clinic anyway.",
                  "गर्भावस्था की जाँचें जारी रखें। तबीयत ठीक न लगे तो क्लिनिक जाएँ।",
                  "Tetap ikuti pemeriksaan kehamilan. Jika merasa tidak enak badan, tetap ke klinik.",
                  "继续按时产检。如感觉不适，仍请到诊所就诊。"),
    "do_unsure": ("Ask a clinic for a urine and blood test, or repeat the check.",
                  "क्लिनिक में पेशाब और खून की जाँच करवाएँ, या यह जाँच दोबारा करें।",
                  "Minta tes urine dan darah di klinik, atau ulangi pemeriksaan.",
                  "请到诊所做尿液和血液化验，或重新检查。"),
    "do_lab": ("Ask a clinic for a urine and blood test.", "क्लिनिक में पेशाब और खून की जाँच करवाएँ।",
               "Minta tes urine dan darah di klinik.", "请到诊所做尿液和血液化验。"),
    "do_urgent": ("Go to a doctor or clinic now. Do not wait.", "अभी डॉक्टर या क्लिनिक जाएँ। इंतज़ार न करें।",
                  "Pergi ke dokter atau klinik sekarang. Jangan menunggu.", "请立即去看医生或到诊所。不要等待。"),
    "sec_urine": ("Urine", "पेशाब", "Urine", "尿液"),
    "sec_eye": ("Eyelid", "पलक", "Kelopak mata", "眼睑"),
    "sec_nail": ("Fingernail", "नाखून", "Kuku", "指甲"),
    "not_done": ("Not done", "नहीं की गई", "Tidak dilakukan", "未检查"),
    "found_nothing": ("Nothing unusual", "कुछ असामान्य नहीं", "Tidak ada yang tidak biasa", "未见异常"),
    "btn_new": ("New person", "नया व्यक्ति", "Orang baru", "新的人"),
    "btn_doctor": ("Show to a doctor or nurse", "डॉक्टर या नर्स को दिखाएँ", "Tunjukkan ke dokter atau perawat", "给医生或护士看"),
    "ref_intro": ("Show this screen to a doctor or nurse.", "यह स्क्रीन डॉक्टर या नर्स को दिखाएँ।",
                  "Tunjukkan layar ini kepada dokter atau perawat.", "请把此屏幕给医生或护士看。"),
    "ref_save": ("Take a screenshot or print this page.", "इस पेज का स्क्रीनशॉट लें या प्रिंट करें।",
                 "Ambil tangkapan layar atau cetak halaman ini.", "请截屏或打印此页面。"),
    "ref_back": ("‹ Back to the result", "‹ नतीजे पर वापस", "‹ Kembali ke hasil", "‹ 返回结果"),

    "sim_title": ("No card yet? Try a simulated photo", "कार्ड नहीं है? नकली फ़ोटो आज़माएँ",
                  "Belum punya kartu? Coba foto simulasi", "还没有卡片？试试模拟照片"),
    "sim_note": ("These are computer drawings, not real tests.", "ये कंप्यूटर के बनाए चित्र हैं, असली जाँच नहीं।",
                 "Ini gambar komputer, bukan tes asli.", "这些是电脑绘图，不是真实检测。"),
    "sim_info": ("Simulated photo (a drawing).", "नकली फ़ोटो (एक चित्र)।", "Foto simulasi (gambar).", "模拟照片（绘图）。"),
    "sim_read": ("Read this simulated photo", "यह नकली फ़ोटो पढ़ें", "Baca foto simulasi ini", "读取这张模拟照片"),
    "sim_strip": ("Printed strip", "छपी पट्टी", "Strip cetak", "打印试纸"),
    "sim_light": ("Light", "रोशनी", "Cahaya", "光线"),
    "light_daylight": ("daylight", "दिन की रोशनी", "siang hari", "日光"),
    "light_lamp": ("lamp", "बल्ब", "lampu", "灯光"),
    "light_shade": ("shade", "छाया", "teduh", "阴影"),
    "tissue_normal": ("pink", "गुलाबी", "merah muda", "红润"),
    "tissue_mild": ("a little pale", "थोड़ा फीका", "agak pucat", "稍白"),
    "tissue_moderate": ("pale", "फीका", "pucat", "苍白"),
    "tissue_severe": ("very pale", "बहुत फीका", "sangat pucat", "非常苍白"),
    "tissue_pale": ("pale", "फीका", "pucat", "苍白"),
    "sclera_white": ("white", "सफ़ेद", "putih", "白色"),
    "sclera_yellow": ("yellow", "पीला", "kuning", "发黄"),
    "scenario_S1": ("S1 · normal", "S1 · सामान्य", "S1 · normal", "S1 · 正常"),
    "scenario_S2": ("S2 · sugar", "S2 · शुगर", "S2 · gula", "S2 · 糖"),
    "scenario_S3": ("S3 · much sugar, ketones", "S3 · बहुत शुगर, कीटोन", "S3 · gula tinggi, keton", "S3 · 大量糖、酮体"),
    "scenario_S4": ("S4 · a little protein", "S4 · थोड़ा प्रोटीन", "S4 · sedikit protein", "S4 · 少量蛋白质"),
    "scenario_S5": ("S5 · much protein", "S5 · बहुत प्रोटीन", "S5 · protein tinggi", "S5 · 大量蛋白质"),
    "scenario_S6": ("S6 · protein, blood, liver pigments", "S6 · प्रोटीन, खून, लिवर रंजक",
                    "S6 · protein, darah, pigmen hati", "S6 · 蛋白质、血、肝色素"),
    "scenario_S7": ("S7 · much blood and liver pigments", "S7 · बहुत खून और लिवर रंजक",
                    "S7 · darah dan pigmen hati tinggi", "S7 · 大量血和肝色素"),
    "scenario_S8": ("S8 · urine infection", "S8 · पेशाब का संक्रमण", "S8 · infeksi saluran kemih", "S8 · 尿路感染"),

    "card_did": ("What the card did", "कार्ड ने क्या किया", "Fungsi kartu", "卡片的作用"),
    "card_photo": ("The photo", "फ़ोटो", "Fotonya", "照片"),
    "card_flat": ("Card flattened; boxes show where colour is read", "सीधा किया गया कार्ड; खाने दिखाते हैं कि रंग कहाँ पढ़ा गया",
                  "Kartu diratakan; kotak menunjukkan tempat warna dibaca", "摆正后的卡片；方框为读取颜色的位置"),
    "card_after": ("After colour correction", "रंग सुधार के बाद", "Setelah koreksi warna", "颜色校正后"),
    "card_error": ("Colour error left on the gray squares: {error} (limit {limit}). Read in {seconds} s.",
                   "स्लेटी खानों पर बची रंग त्रुटि: {error} (सीमा {limit})। {seconds} सेकंड में पढ़ा।",
                   "Sisa galat warna pada kotak abu-abu: {error} (batas {limit}). Dibaca dalam {seconds} dtk.",
                   "灰色方块上的剩余色差：{error}（上限 {limit}）。读取用时 {seconds} 秒。"),
}

# The reasons a photo or a tapped spot can be refused: (Hindi, Indonesian, Simplified Chinese).
RETAKE = {
    "more than one card in the picture": (
        "फ़ोटो में एक से ज़्यादा कार्ड हैं", "ada lebih dari satu kartu dalam foto", "照片中有多张卡片"),
    "card not fully visible": (
        "पूरा कार्ड दिखाई नहीं दे रहा", "kartu tidak terlihat seluruhnya", "卡片没有完整入镜"),
    "move closer, the card is too small in the photo": (
        "पास आएँ, फ़ोटो में कार्ड बहुत छोटा है", "dekatkan, kartu terlalu kecil dalam foto",
        "请靠近一些，照片中的卡片太小"),
    "hold the phone flat above the card": (
        "फ़ोन को कार्ड के ऊपर सीधा पकड़ें", "pegang ponsel mendatar di atas kartu", "请把手机水平拿在卡片上方"),
    "too dark, use more light (not the flash)": (
        "बहुत अँधेरा है, ज़्यादा रोशनी करें (फ़्लैश नहीं)", "terlalu gelap, tambah cahaya (jangan pakai lampu kilat)",
        "太暗，请增加光线（不要用闪光灯）"),
    "glare on the card, change the angle": (
        "कार्ड पर चमक है, कोण बदलें", "ada silau pada kartu, ubah sudut", "卡片上有反光，请换个角度"),
    "too bright, turn the flash off": (
        "बहुत तेज़ रोशनी है, फ़्लैश बंद करें", "terlalu terang, matikan lampu kilat", "太亮，请关闭闪光灯"),
    "blurry photo, hold the phone still": (
        "फ़ोटो धुंधली है, फ़ोन को स्थिर रखें", "foto buram, pegang ponsel dengan stabil", "照片模糊，请拿稳手机"),
    "card colours cannot be corrected, avoid shadows and coloured light": (
        "कार्ड के रंग ठीक नहीं किए जा सके, छाया और रंगीन रोशनी से बचें",
        "warna kartu tidak dapat dikoreksi, hindari bayangan dan cahaya berwarna",
        "卡片颜色无法校正，请避开阴影和彩色光线"),
    "glare on the strip, blot it and change the angle": (
        "पट्टी पर चमक है, उसे पोंछें और कोण बदलें", "ada silau pada strip, lap dan ubah sudut",
        "试纸上有反光，请擦干并换个角度"),
    "no strip found, lay the strip on the marked spot": (
        "पट्टी नहीं मिली, उसे निशान वाली जगह पर रखें", "strip tidak ditemukan, letakkan pada tempat yang ditandai",
        "未找到试纸，请把试纸放在标记位置"),
    "the strip is not lined up with the marks": (
        "पट्टी निशानों के साथ सीध में नहीं है", "strip tidak sejajar dengan tanda", "试纸没有对准标记"),
    "this file is not a JPEG or PNG photo": (
        "यह फ़ाइल JPEG या PNG फ़ोटो नहीं है", "berkas ini bukan foto JPEG atau PNG", "此文件不是 JPEG 或 PNG 照片"),
    "that spot has glare or shadow, tap another one": (
        "उस जगह पर चमक या छाया है, दूसरी जगह टैप करें", "titik itu kena silau atau bayangan, ketuk titik lain",
        "该位置有反光或阴影，请点另一处"),
    "that does not look like inner eyelid, tap another spot": (
        "यह पलक का भीतरी भाग नहीं लगता, दूसरी जगह टैप करें", "itu tidak tampak seperti kelopak bagian dalam, ketuk titik lain",
        "这里不像眼睑内侧，请点另一处"),
    "that does not look like the white of the eye, tap another spot": (
        "यह आँख का सफ़ेद भाग नहीं लगता, दूसरी जगह टैप करें", "itu tidak tampak seperti bagian putih mata, ketuk titik lain",
        "这里不像眼白，请点另一处"),
    "that does not look like a nail bed, tap the middle of the nail": (
        "यह नाखून नहीं लगता, नाखून के बीच में टैप करें", "itu tidak tampak seperti kuku, ketuk bagian tengah kuku",
        "这里不像甲床，请点指甲中间"),
}

S = {key: dict(zip(("en", "hi", "id", "zh"), words), zh_Hant=HANT.get(key, words[3]))
     for key, words in WORDS.items()}


def tr(lang, key, **fields):
    entry = S[key]
    text = entry.get(lang) or entry["en"]
    return text.format(**fields) if fields else text


def retake(lang, message):
    """A refusal reason in the chosen language (English if unknown)."""
    if message not in RETAKE:
        return message
    if lang == "zh_Hant":
        return HANT_RETAKE.get(message, RETAKE[message][2])
    column = {"hi": 0, "id": 1, "zh": 2}.get(lang)
    return message if column is None else RETAKE[message][column]


# ---- Offline version: the photo never leaves the phone ----
S["privacy_line"] = {
    "en": "Your photo is read on this phone. It is not sent anywhere and the app does not save it.",
    "hi": "आपकी फ़ोटो इसी फ़ोन पर पढ़ी जाती है। इसे कहीं नहीं भेजा जाता और ऐप इसे सेव नहीं करता।",
    "id": "Foto Anda dibaca di ponsel ini. Foto tidak dikirim ke mana pun dan aplikasi tidak menyimpannya.",
    "zh": "您的照片在本手机上识别，不会发送到任何地方，应用也不会保存。",
    "zh_Hant": "您的照片在本手機上識別，不會傳送到任何地方，應用程式也不會儲存。"}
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
          "不会保存任何内容：没有账号、没有历史记录，点击“新的人”或关闭页面后照片即被清除。",
    "zh_Hant": "連網開啟一次後，本頁面不需網路即可使用。您的照片在本手機上識別，不會傳送到任何地方。"
               "不會儲存任何內容：沒有帳號、沒有歷史記錄，點選「新的人」或關閉頁面後照片即被清除。"}
