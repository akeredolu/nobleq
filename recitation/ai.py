import whisper
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
from quran.models import Ayah

# =========================
# WHISPER MODEL
# =========================
_model = whisper.load_model("base")


# =========================
# AUDIO CONVERSION
# =========================
def convert_to_wav(input_path):
    output_path = input_path.rsplit(".", 1)[0] + ".wav"

    subprocess.run([
        "ffmpeg", "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        output_path
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return output_path


# =========================
# TRANSCRIPTION
# =========================
def transcribe_audio(audio_path):
    if not audio_path:
        return ""

    if audio_path.endswith(".webm"):
        audio_path = convert_to_wav(audio_path)

    result = _model.transcribe(
        audio_path,
        language="ar",
        task="transcribe",
        fp16=False,
        temperature=0,
        beam_size=5,
        best_of=5
    )

    text = (result.get("text") or "").strip()
    print("🧾 TRANSCRIPTION:", text)

    return text


# =========================
# 🔥 STRONG ARABIC NORMALIZATION (FIXED)
# =========================
def normalize(text):
    if not text:
        return ""

    # 1. Unicode normalize
    text = unicodedata.normalize("NFKD", text)

    # 2. Remove ALL tashkeel (full Qur'an range)
    text = re.sub(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]', '', text)

    # 3. Keep Arabic letters only
    text = re.sub(r'[^\u0600-\u06FF\s]', ' ', text)

    # 4. Normalize letters
    replacements = {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",   # 🔥 CRITICAL FIX
        "ى": "ي",
        "ؤ": "و",
        "ئ": "ي",
        "ة": "ه"
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    # 5. Clean spaces
    text = re.sub(r'\s+', ' ', text).strip()

    # 6. Remove repeated words (ASR noise)
    words = text.split()
    cleaned = []

    for w in words:
        if w and (not cleaned or cleaned[-1] != w):
            cleaned.append(w)

    return " ".join(cleaned)


# =========================
# SIMILARITY
# =========================
def similarity(a, b):
    a = normalize(a)
    b = normalize(b)

    if not a or not b:
        return 0

    return SequenceMatcher(None, a, b).ratio()


# =========================
# 🔥 SESSION EVALUATION ENGINE (FIXED)
# =========================
def evaluate_recitation(transcribed_text, expected_ayah):
    spoken = normalize(transcribed_text)
    correct = normalize(expected_ayah.text_simple or "")

    score = similarity(spoken, correct) * 100

    spoken_words = spoken.split()
    correct_words = correct.split()

    # 🔥 BETTER WORD MATCHING (ORDER-AWARE)
    missing_words = []
    extra_words = spoken_words.copy()

    for word in correct_words:
        if word in extra_words:
            extra_words.remove(word)
        else:
            missing_words.append(word)

    total_errors = len(missing_words) + len(extra_words)

    # severity
    if total_errors == 0:
        severity = "perfect"
    elif total_errors <= 2:
        severity = "low"
    elif total_errors <= 5:
        severity = "medium"
    else:
        severity = "high"

    return {
        "score": round(score, 2),
        "missing_words": missing_words,
        "extra_words": extra_words,
        "severity": severity
    }


# =========================
# DECISION ENGINE
# =========================
def tutor_decision(score, mistakes):
    if score >= 90:
        return "excellent_continue"
    elif score >= 75:
        return "good_continue"
    elif mistakes["severity"] == "high":
        return "stop_and_correct"
    elif mistakes["severity"] == "medium":
        return "repeat_ayah"
    return "continue"


# =========================
# HINT ENGINE
# =========================
def correction_hint(mistakes):
    if mistakes["missing_words"]:
        return "Repeat: " + " ".join(mistakes["missing_words"])

    if mistakes["extra_words"]:
        return "Remove extra words"

    return "Excellent recitation"


# =========================
# NAVIGATION
# =========================
def get_next_ayah(ayah):
    return Ayah.objects.filter(
        surah=ayah.surah,
        number__gt=ayah.number
    ).order_by("number").first()


def get_previous_ayah(ayah):
    return Ayah.objects.filter(
        surah=ayah.surah,
        number__lt=ayah.number
    ).order_by("-number").first()