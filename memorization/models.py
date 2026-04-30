from django.db import models
from accounts.models import User
from quran.models import Surah, Ayah


class Memorization(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE)
    ayah = models.ForeignKey(Ayah, on_delete=models.CASCADE)

    memorized = models.BooleanField(default=False)
    revised = models.BooleanField(default=False)

    date_memorized = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.surah.number}:{self.ayah.number}"


class DailyProgress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)

    ayahs_memorized = models.IntegerField(default=0)
    ayahs_revised = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.student.username} - {self.date}"
