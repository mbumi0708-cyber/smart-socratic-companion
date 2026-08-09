import streamlit as st
from google import genai
import re

# ============================================================
# 1. KONFIGURASI HALAMAN
# ============================================================

st.set_page_config(
    page_title="Smart Socratic Companion",
    page_icon="🤖",
    layout="wide"
)

# ============================================================
# 2. HEADER
# ============================================================

st.title("🤖 Smart Socratic Companion")

st.caption(
    "Multi-Agent AI for Mujahadah-Based Learning | "
    "Prototype R&D ICIED 2026"
)

st.divider()

# ============================================================
# 3. API KEY
# ============================================================

try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

except Exception:
    st.error(
        "API Key tidak terbaca. "
        "Pastikan GEMINI_API_KEY sudah ada "
        "di file .streamlit/secrets.toml."
    )
    st.stop()

# ============================================================
# 4. MODEL
# ============================================================

MODEL_NAME = "gemini-3.5-flash-lite"

# ============================================================
# 5. SESSION STATE
# ============================================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "learning_goal" not in st.session_state:
    st.session_state.learning_goal = ""

if "scores" not in st.session_state:
    st.session_state.scores = {
        "mujahadah": 50,
        "epistemic": 50,
        "engagement": 50,
        "progress": 50
    }

if "task_completion" not in st.session_state:
    st.session_state.task_completion = 0

if "learning_journey" not in st.session_state:
    st.session_state.learning_journey = []

# ============================================================
# 6. FUNGSI AI
# ============================================================

def ask_ai(prompt):

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text


# ============================================================
# 7. AGEN MUJAHADAH
# ============================================================

def agent_mujahadah(student_message):

    prompt = f"""
Anda adalah Agen Mujahadah dalam sistem
Smart Socratic Companion.

Tugas Anda adalah menilai MUJAHADAH SISWA
berdasarkan bukti yang benar-benar terdapat
dalam pesan siswa.

Mujahadah dalam konteks pembelajaran berarti:

- kesungguhan dalam belajar
- ketekunan menghadapi kesulitan
- kemauan untuk mencoba
- keterbukaan terhadap proses belajar
- usaha memahami materi
- kesiapan memperbaiki kesalahan

ATURAN PENTING:

1. Jangan memberikan pujian generik.
2. Jangan menganggap siswa semangat tinggi
   tanpa bukti.
3. Jangan menilai hanya berdasarkan panjang pesan.
4. Gunakan bukti konkret dari pesan siswa.
5. Jika bukti belum cukup, katakan evidence masih terbatas.
6. Jangan memberikan jawaban akademik.
7. Skor harus berdasarkan evidence yang tersedia.

PEDOMAN SKOR:

0-20   = sangat rendah
21-40  = rendah
41-60  = sedang
61-80  = tinggi
81-100 = sangat tinggi

FORMAT:

MUJAHADAH_SCORE: angka 0-100
KONDISI: sangat rendah/rendah/sedang/tinggi/sangat tinggi
EVIDENCE: bukti konkret dari pesan siswa
ANALISIS: analisis singkat berdasarkan evidence
SARAN: satu saran untuk meningkatkan ketekunan belajar

PESAN SISWA:

{student_message}
"""

    return ask_ai(prompt)


# ============================================================
# 8. AGEN SOKRATIK
# ============================================================

def agent_sokratik(
    student_message,
    mujahadah_analysis,
    learning_goal
):

    prompt = f"""
Anda adalah Agen Sokratik dalam sistem
Smart Socratic Companion.

Tujuan Anda adalah membantu siswa menemukan
pemahaman melalui proses berpikirnya sendiri.

ATURAN:

- Jangan langsung memberikan jawaban akhir.
- Jangan menyelesaikan soal untuk siswa.
- Gunakan pertanyaan penuntun.
- Gunakan scaffolding bertahap.
- Pecah persoalan menjadi bagian kecil.
- Dorong siswa menjelaskan alasan.
- Dorong refleksi.
- Gunakan bahasa Indonesia yang ramah dan jelas.

TUJUAN PEMBELAJARAN:

{learning_goal}

ANALISIS AGEN MUJAHADAH:

{mujahadah_analysis}

PESAN SISWA:

{student_message}

Buat respons dengan struktur:

1. Validasi singkat.
2. Dorongan belajar.
3. Pertanyaan Sokratik utama.
4. Pertanyaan penuntun tambahan jika diperlukan.
5. Arahkan siswa menjelaskan proses berpikirnya.

Jangan memberikan jawaban akhir secara langsung.
"""

    return ask_ai(prompt)


# ============================================================
# 9. AGEN EVALUATOR
# ============================================================

def agent_evaluator(
    student_message,
    mujahadah_analysis,
    socratic_response,
    learning_goal
):

    prompt = f"""
Anda adalah Agen Evaluator dalam sistem
Smart Socratic Companion.

Evaluasi interaksi pembelajaran siswa.

TUJUAN PEMBELAJARAN:

{learning_goal}

Nilai lima indikator berikut dengan skala 0-100:

MUJAHADAH:
Kesungguhan dan ketekunan siswa.

EPISTEMIC_AGENCY:
Kemampuan siswa bertanya, menjelaskan,
bernalar, merefleksi, dan bertanggung jawab
terhadap proses berpikir.

ENGAGEMENT:
Keterlibatan siswa dalam dialog pembelajaran.

PROGRESS:
Perkembangan pemahaman siswa berdasarkan
interaksi saat ini.

TASK_COMPLETION:
Seberapa jauh siswa mencapai tujuan pembelajaran.

FORMAT WAJIB:

MUJAHADAH: angka
EPISTEMIC_AGENCY: angka
ENGAGEMENT: angka
PROGRESS: angka
TASK_COMPLETION: angka

CATATAN: satu kalimat.

PESAN SISWA:

{student_message}

ANALISIS MUJAHADAH:

{mujahadah_analysis}

RESPONS SOKRATIK:

{socratic_response}
"""

    return ask_ai(prompt)


# ============================================================
# 10. EKSTRAK SCORE
# ============================================================

def extract_score(text, indicator):

    pattern = rf"{indicator}\s*:\s*(\d+)"

    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )

    if match:

        value = int(match.group(1))

        return max(
            0,
            min(100, value)
        )

    return 50


# ============================================================
# 11. TUJUAN PEMBELAJARAN
# ============================================================

st.subheader("🎯 Tujuan Pembelajaran")

learning_goal = st.text_input(
    "Apa yang ingin kamu kuasai dalam sesi belajar ini?",
    value=st.session_state.learning_goal,
    placeholder=(
        "Contoh: Saya ingin memahami konsep fotosintesis "
        "dan dapat menjelaskan perbedaan reaksi terang "
        "dan siklus Calvin."
    )
)

if learning_goal:

    st.session_state.learning_goal = learning_goal

else:

    st.info(
        "💡 Isi tujuan pembelajaran terlebih dahulu "
        "agar sistem dapat memantau pencapaian tujuan."
    )

st.divider()

# ============================================================
# 12. LAYOUT
# ============================================================

col_chat, col_monitor = st.columns(
    [1.4, 1]
)

# ============================================================
# 13. KOLOM CHAT
# ============================================================

with col_chat:

    st.subheader(
        "💬 Antarmuka Belajar Sokratik"
    )

    if not st.session_state.chat_history:

        st.info(
            "Mulai sesi belajar dengan menuliskan "
            "pertanyaan atau kendala belajarmu."
        )

    # --------------------------------------------------------
    # RIWAYAT CHAT
    # --------------------------------------------------------

    for role, message in st.session_state.chat_history:

        with st.chat_message(role):

            st.write(message)

    # --------------------------------------------------------
    # INPUT SISWA
    # --------------------------------------------------------

    student_message = st.chat_input(
        "Tuliskan pertanyaan atau kendala belajarmu..."
    )

    if student_message:

        with st.chat_message("user"):

            st.write(student_message)

        st.session_state.chat_history.append(
            (
                "user",
                student_message
            )
        )

        # ----------------------------------------------------
        # PROSES MULTI-AGENT
        # ----------------------------------------------------

        try:

            # =================================================
            # AGENT 1 — MUJAHADAH
            # =================================================

            with st.spinner(
                "🔥 Agen Mujahadah sedang menganalisis..."
            ):

                mujahadah_analysis = agent_mujahadah(
                    student_message
                )

            # =================================================
            # AGENT 2 — SOKRATIK
            # =================================================

            with st.spinner(
                "🧠 Agen Sokratik sedang menyusun "
                "pertanyaan penuntun..."
            ):

                socratic_response = agent_sokratik(
                    student_message,
                    mujahadah_analysis,
                    st.session_state.learning_goal
                )

            # =================================================
            # AGENT 3 — EVALUATOR
            # =================================================

            with st.spinner(
                "📊 Agen Evaluator sedang mengevaluasi..."
            ):

                evaluation = agent_evaluator(
                    student_message,
                    mujahadah_analysis,
                    socratic_response,
                    st.session_state.learning_goal
                )

            # =================================================
            # UPDATE SCORE
            # =================================================

            st.session_state.scores = {

                "mujahadah":
                    extract_score(
                        evaluation,
                        "MUJAHADAH"
                    ),

                "epistemic":
                    extract_score(
                        evaluation,
                        "EPISTEMIC_AGENCY"
                    ),

                "engagement":
                    extract_score(
                        evaluation,
                        "ENGAGEMENT"
                    ),

                "progress":
                    extract_score(
                        evaluation,
                        "PROGRESS"
                    )
            }

            st.session_state.task_completion = (
                extract_score(
                    evaluation,
                    "TASK_COMPLETION"
                )
            )

            # =================================================
            # HITUNG RATA-RATA
            # =================================================

            average_score = round(
                (
                    st.session_state.scores["mujahadah"]
                    + st.session_state.scores["epistemic"]
                    + st.session_state.scores["engagement"]
                    + st.session_state.scores["progress"]
                ) / 4,
                1
            )

            # =================================================
            # SIMPAN LEARNING JOURNEY
            # =================================================

            st.session_state.learning_journey.append({

                "interaction":
                    len(
                        st.session_state.learning_journey
                    ) + 1,

                "mujahadah":
                    st.session_state.scores["mujahadah"],

                "epistemic":
                    st.session_state.scores["epistemic"],

                "engagement":
                    st.session_state.scores["engagement"],

                "progress":
                    st.session_state.scores["progress"],

                "task_completion":
                    st.session_state.task_completion,

                "average":
                    average_score
            })

            # =================================================
            # TAMPILKAN RESPONS
            # =================================================

            with st.chat_message("assistant"):

                st.write(
                    socratic_response
                )

            st.session_state.chat_history.append(
                (
                    "assistant",
                    socratic_response
                )
            )

        except Exception as e:

            st.error(
                f"Terjadi kesalahan koneksi AI: {e}"
            )


# ============================================================
# 14. LEARNING ANALYTICS
# ============================================================

with col_monitor:

    st.subheader(
        "📊 Learning Analytics"
    )

    st.caption(
        "Indikator formatif berdasarkan interaksi siswa"
    )

    scores = st.session_state.scores

    # ========================================================
    # TASK COMPLETION
    # ========================================================

    st.markdown(
        "### 🎯 Task Completion"
    )

    task_score = (
        st.session_state.task_completion
    )

    st.metric(
        "Pencapaian Tujuan",
        f"{task_score}%"
    )

    st.progress(
        task_score / 100
    )

    if task_score >= 80:

        st.success(
            "🟢 Tujuan pembelajaran tercapai."
        )

    elif task_score >= 50:

        st.warning(
            "🟠 Tujuan pembelajaran sedang dikuasai."
        )

    else:

        st.info(
            "🔵 Siswa masih membutuhkan scaffolding."
        )

    st.divider()

    # ========================================================
    # MUJAHADAH
    # ========================================================

    st.markdown(
        "### 🔥 Mujahadah"
    )

    st.metric(
        "Kesungguhan Belajar",
        f"{scores['mujahadah']}%"
    )

    st.progress(
        scores["mujahadah"] / 100
    )

    # ========================================================
    # EPISTEMIC AGENCY
    # ========================================================

    st.markdown(
        "### 🧠 Epistemic Agency"
    )

    st.metric(
        "Kemandirian Berpikir",
        f"{scores['epistemic']}%"
    )

    st.progress(
        scores["epistemic"] / 100
    )

    # ========================================================
    # ENGAGEMENT
    # ========================================================

    st.markdown(
        "### 💬 Socratic Engagement"
    )

    st.metric(
        "Keterlibatan Dialog",
        f"{scores['engagement']}%"
    )

    st.progress(
        scores["engagement"] / 100
    )

    # ========================================================
    # PROGRESS
    # ========================================================

    st.markdown(
        "### 📈 Learning Progress"
    )

    st.metric(
        "Perkembangan Belajar",
        f"{scores['progress']}%"
    )

    st.progress(
        scores["progress"] / 100
    )

    # ========================================================
    # LEARNING JOURNEY
    # ========================================================

    st.divider()

    st.markdown(
        "## 📈 Learning Journey"
    )

    journey = (
        st.session_state.learning_journey
    )

    if journey:

        for item in journey:

            st.write(
                f"**Interaksi {item['interaction']}**"
            )

            st.progress(
                item["average"] / 100
            )

            st.caption(
                f"Rata-rata: {item['average']}% | "
                f"Task Completion: "
                f"{item['task_completion']}%"
            )

        # ----------------------------------------------------
        # RINGKASAN
        # ----------------------------------------------------

        st.divider()

        st.markdown(
            "### 📌 Ringkasan Perkembangan"
        )

        current_average = (
            journey[-1]["average"]
        )

        first_average = (
            journey[0]["average"]
        )

        total_change = round(
            current_average - first_average,
            1
        )

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Total Interaksi",
                len(journey)
            )

        with col2:

            st.metric(
                "Rata-rata Saat Ini",
                f"{current_average}%"
            )

        if total_change > 0:

            st.success(
                f"Perkembangan sejak interaksi pertama: "
                f"+{total_change}% 📈"
            )

        elif total_change < 0:

            st.warning(
                f"Perubahan sejak interaksi pertama: "
                f"{total_change}%"
            )

        else:

            st.info(
                "Belum terdapat perubahan skor."
            )

    else:

        st.info(
            "Learning Journey akan muncul "
            "setelah siswa melakukan interaksi."
        )


# ============================================================
# 15. RESET
# ============================================================

st.divider()

if st.button(
    "🗑️ Reset Sesi Belajar"
):

    st.session_state.chat_history = []

    st.session_state.learning_goal = ""

    st.session_state.task_completion = 0

    st.session_state.learning_journey = []

    st.session_state.scores = {

        "mujahadah": 50,

        "epistemic": 50,

        "engagement": 50,

        "progress": 50
    }

    st.rerun()