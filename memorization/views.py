from rest_framework import generics
from .models import Memorization
from .serializers import MemorizationSerializer

from rest_framework.views import APIView
from rest_framework.response import Response
from quran.models import Ayah

from recitation.models import AyahProgress

from django.db.models import Avg

from .models import Memorization


class MemorizationCreateView(generics.CreateAPIView):
    queryset = Memorization.objects.all()
    serializer_class = MemorizationSerializer


class StudentProgressView(generics.ListAPIView):
    serializer_class = MemorizationSerializer

    def get_queryset(self):
        student_id = self.kwargs['student_id']
        return Memorization.objects.filter(student_id=student_id)
    

class StudentAnalyticsView(APIView):

    def get(self, request, student_id):
        total_ayahs = Ayah.objects.count()

        # =========================
        # BASIC MEMORIZATION STATS
        # =========================
        memorized_qs = Memorization.objects.filter(
            student_id=student_id,
            memorized=True
        )

        revised_qs = Memorization.objects.filter(
            student_id=student_id,
            revised=True
        )

        memorized_count = memorized_qs.count()
        revised_count = revised_qs.count()

        remaining = max(total_ayahs - memorized_count, 0)

        completion_percentage = (
            (memorized_count / total_ayahs) * 100
            if total_ayahs > 0 else 0
        )

        # =========================
        # AI LEARNING ANALYTICS (SESSION v2)
        # =========================
        progress_qs = AyahProgress.objects.filter(student_id=student_id)

        # mastery breakdown (MATCH YOUR MODEL EXACTLY)
        mastered = progress_qs.filter(mastery_level="mastered").count()
        strong = progress_qs.filter(mastery_level="strong").count()
        learning = progress_qs.filter(mastery_level="learning").count()
        weak = progress_qs.filter(mastery_level="weak").count()
        new = progress_qs.filter(mastery_level="new").count()

        # =========================
        # AVERAGE SCORE (SAFE + CLEAN)
        # =========================
        average_score = progress_qs.aggregate(
            avg=Avg("last_score")
        )["avg"] or 0

        # =========================
        # WEAK AYAH LIST (AI PRIORITY)
        # =========================
        weak_ayahs_qs = progress_qs.filter(
            mastery_level__in=["weak", "learning", "new"]
        ).order_by("best_score")[:10]

        weak_ayahs = [
            {
                "surah": w.surah.number,
                "ayah": w.ayah_number,
                "score": w.last_score
            }
            for w in weak_ayahs_qs
        ]

        # =========================
        # PROGRESS HISTORY (FOR CHARTS)
        # =========================
        progress_history = [
            {
                "score": p.last_score or 0,
                "ayah": p.ayah_number,
                "surah": p.surah.number
            }
            for p in progress_qs.order_by("-updated_at")[:10]
        ]

        # =========================
        # RESPONSE
        # =========================
        return Response({
            # BASIC STATS
            "total_ayahs": total_ayahs,
            "memorized": memorized_count,
            "revised": revised_count,
            "remaining": remaining,
            "completion_percentage": round(completion_percentage, 2),

            # AI PERFORMANCE
            "average_score": round(average_score, 2),

            # MASTERY BREAKDOWN
            "mastered": mastered,
            "strong": strong,
            "learning": learning,
            "weak": weak,
            "new": new,

            # AI INSIGHTS
            "weak_ayahs": weak_ayahs,
            "progress_history": progress_history
        })