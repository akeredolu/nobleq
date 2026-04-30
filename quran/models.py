from django.db import models

class Surah(models.Model):
    number = models.IntegerField(unique=True)
    name_arabic = models.CharField(max_length=255)
    name_english = models.CharField(max_length=255)
    total_ayahs = models.IntegerField()

    def __str__(self):
        return f"{self.number} - {self.name_english}"


class Ayah(models.Model):
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE, related_name='ayahs')
    number = models.IntegerField()  # ayah number within the surah
    text_arabic = models.TextField()
    text_simple = models.TextField(blank=True)  # for AI matching (normalized)

    audio_url = models.URLField(blank=True, null=True)  # 🔥 ADD THIS
    
    def __str__(self):
        return f"Surah {self.surah.number}, Ayah {self.number}"
