from django.contrib import admin
from .models import Question, Choice, QuizResult


# =========================
# INLINE CHOICES (KEY FIX)
# =========================
class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4  # shows 4 empty options (A–D)


# =========================
# QUESTION ADMIN
# =========================
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'question_type', 'ayah')
    list_filter = ('question_type',)
    search_fields = ('question_text',)

    inlines = [ChoiceInline]  # 🔥 THIS IS THE MAGIC


# =========================
# QUIZ RESULT ADMIN
# =========================
@admin.register(QuizResult)
class QuizResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'score', 'total_questions', 'date_taken')