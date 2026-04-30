from django.db import models
from quran.models import Ayah
from accounts.models import User


class Question(models.Model):
    QUESTION_TYPES = (
        ('mcq', 'Multiple Choice'),
        ('text', 'Text Answer'),
    )

    question_text = models.TextField()
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES)

    ayah = models.ForeignKey(Ayah, on_delete=models.CASCADE, null=True, blank=True)

    points = models.IntegerField(default=1)  # 🔥 NEW (optional but powerful)

    def __str__(self):
        return self.question_text


class Choice(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name='choices'
    )
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class QuizResult(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.FloatField()
    total_questions = models.IntegerField()
    date_taken = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.score}"