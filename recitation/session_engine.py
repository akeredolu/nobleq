from quran.models import Ayah, Surah
from recitation.models import RecitationSession, Recitation
from recitation.ai import evaluate_recitation


# =========================
# START SESSION
# =========================
def start_session(student, surah_id, start_ayah=1):
    """
    Creates or resets a learning session
    """

    surah = Surah.objects.get(id=surah_id)

    session, created = RecitationSession.objects.get_or_create(
        student=student,
        surah=surah,
        status="active",
        defaults={
            "start_ayah": start_ayah,
            "current_ayah": start_ayah
        }
    )

    # reset if existing
    if not created:
        session.start_ayah = start_ayah
        session.current_ayah = start_ayah
        session.status = "active"
        session.save()

    return session
