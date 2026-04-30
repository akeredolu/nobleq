import os
import uuid

from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import generics

from quran.models import Surah, Ayah
from .models import Recitation, RecitationSession, AyahProgress
from .serializers import RecitationSerializer

from .ai import (
    transcribe_audio,
    evaluate_recitation,
    tutor_decision,
    correction_hint,
    get_next_ayah,
    get_previous_ayah,
)


# =========================
# SESSION ENGINE v2
# =========================
class RecitationProcessView(APIView):

    @transaction.atomic
    def post(self, request):
        try:
            student = request.data.get("student")
            audio_file = request.FILES.get("audio_file")
            surah_id = request.data.get("surah_id")

            if not student or not audio_file or not surah_id:
                return Response(
                    {"error": "student, surah_id, audio_file required"},
                    status=400
                )

            surah = Surah.objects.get(id=int(surah_id))

            # =========================
            # SESSION
            # =========================
            session, _ = RecitationSession.objects.get_or_create(
                student_id=student,
                surah=surah,
                defaults={
                    "start_ayah": 1,
                    "current_ayah": 1,
                    "status": "active"
                }
            )

            if session.status == "completed":
                return Response({
                    "status": "completed",
                    "message": "Session already completed"
                })

            # =========================
            # EXPECTED AYAH
            # =========================
            expected_ayah = Ayah.objects.filter(
                surah=surah,
                number=session.current_ayah
            ).first()

            if not expected_ayah:
                session.status = "completed"
                session.save()

                return Response({
                    "status": "completed",
                    "message": "Surah completed 🎉"
                })

            # =========================
            # SAVE AUDIO
            # =========================
            recitation = Recitation.objects.create(
                student_id=student,
                surah=surah,
                ayah_start=expected_ayah,
                ayah_end=expected_ayah
            )

            filename = f"{uuid.uuid4()}.webm"
            recitation.audio_file.save(filename, audio_file)

            file_path = os.path.join(settings.MEDIA_ROOT, str(recitation.audio_file))

            # =========================
            # TRANSCRIBE
            # =========================
            text = transcribe_audio(file_path)

            if not text:
                return Response({
                    "status": "error",
                    "message": "No speech detected"
                }, status=400)

            # =========================
            # AI EVALUATION
            # =========================
            result = evaluate_recitation(text, expected_ayah)

            score = result["score"]
            mistakes = result

            decision = tutor_decision(score, mistakes)
            hint = correction_hint(mistakes)

            # =========================
            # MASTERy TRACKING
            # =========================
            progress, _ = AyahProgress.objects.get_or_create(
                student_id=student,
                surah=surah,
                ayah_number=expected_ayah.number
            )

            progress.attempts += 1
            progress.last_score = score
            progress.best_score = max(progress.best_score, score)
            progress.last_mistakes = mistakes

            if score >= 95:
                progress.mastery_level = "mastered"
            elif score >= 85:
                progress.mastery_level = "strong"
            elif score >= 65:
                progress.mastery_level = "learning"
            else:
                progress.mastery_level = "weak"

            progress.save()

            # =========================
            # SESSION PROGRESSION (ADAPTIVE)
            # =========================
            if progress.mastery_level in ["weak", "learning"]:
                action = "repeat"
            else:
                action = "next"
                session.current_ayah += 1

            if session.current_ayah > surah.total_ayahs:
                session.status = "completed"

            session.save()

            # =========================
            # NAVIGATION
            # =========================
            next_ayah = get_next_ayah(expected_ayah)
            prev_ayah = get_previous_ayah(expected_ayah)

            # =========================
            # RESPONSE
            # =========================
            return Response({
                "status": "success",
                "mode": "session_v2",

                "ayah": {
                    "surah": surah.number,
                    "ayah": expected_ayah.number,
                    "text": expected_ayah.text_arabic
                },

                "feedback": {
                    "score": score,
                    "mistakes": mistakes,
                    "decision": decision,
                    "hint": hint,
                    "action": action
                },

                "mastery": {
                    "level": progress.mastery_level,
                    "attempts": progress.attempts,
                    "best_score": progress.best_score
                },

                "session": {
                    "current_ayah": session.current_ayah,
                    "status": session.status
                },

                "navigation": {
                    "next": {
                        "surah": next_ayah.surah.number if next_ayah else None,
                        "ayah": next_ayah.number if next_ayah else None
                    },
                    "previous": {
                        "surah": prev_ayah.surah.number if prev_ayah else None,
                        "ayah": prev_ayah.number if prev_ayah else None
                    }
                }
            })

        except Exception as e:
            import traceback
            traceback.print_exc()

            return Response({
                "status": "error",
                "message": str(e)
            }, status=500)


# =========================
# SIMPLE CRUD VIEW
# =========================
class RecitationCreateView(generics.CreateAPIView):
    queryset = Recitation.objects.all()
    serializer_class = RecitationSerializer