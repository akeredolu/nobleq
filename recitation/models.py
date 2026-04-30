from django.db import models
from accounts.models import User
from quran.models import Surah, Ayah


class Recitation(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE, null=True, blank=True)

    audio_file = models.FileField(upload_to='recitations/')
    transcription = models.TextField(blank=True, null=True)
    score = models.FloatField(blank=True, null=True)

    matched_surah = models.IntegerField(blank=True, null=True)
    matched_ayah = models.IntegerField(blank=True, null=True)

    ayah_start = models.ForeignKey(
        Ayah,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recitation_start'
    )

    ayah_end = models.ForeignKey(
        Ayah,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='recitation_end'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} - Recitation {self.id}"
    
    
class RecitationSession(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE)

    start_ayah = models.IntegerField(default=1)
    end_ayah = models.IntegerField(null=True, blank=True)

    current_ayah = models.IntegerField(default=1)

    status = models.CharField(
        max_length=20,
        default="active"
    )  # active, paused, completed

    created_at = models.DateTimeField(auto_now_add=True)
    
    last_score = models.FloatField(blank=True, null=True)
    
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student} - Surah {self.surah.number}"
    
    
class AyahProgress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE)
    ayah_number = models.IntegerField()

    attempts = models.IntegerField(default=0)
    best_score = models.FloatField(default=0)
    last_score = models.FloatField(default=0)

    mastery_level = models.CharField(
        max_length=20,
        default="new"
    )
    # new | learning | weak | strong | mastered

    last_mistakes = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student} - {self.surah.number}:{self.ayah_number} ({self.mastery_level})"