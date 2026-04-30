from django.db import models
from accounts.models import User


class Admission(models.Model):
    LEVEL_CHOICES = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    )

    student = models.ForeignKey(User, on_delete=models.CASCADE)
    previous_experience = models.TextField(blank=True)

    entry_score = models.FloatField(null=True, blank=True)
    assigned_level = models.CharField(max_length=20, choices=LEVEL_CHOICES, blank=True)

    is_approved = models.BooleanField(default=False)

    date_applied = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Automatically assign level based on entry_score
        if self.entry_score is not None:
            if self.entry_score < 40:
                self.assigned_level = 'beginner'
            elif self.entry_score < 70:
                self.assigned_level = 'intermediate'
            else:
                self.assigned_level = 'advanced'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.username} - {self.assigned_level}"