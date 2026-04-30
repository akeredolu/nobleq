from django.contrib import admin
from .models import Recitation


@admin.register(Recitation)
class RecitationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "surah",
        "matched_surah",
        "matched_ayah",
        "score",
        "created_at",
    )

    list_filter = (
        "surah",
        "matched_surah",
        "score",
        "created_at",
    )

    search_fields = (
        "student__username",
        "transcription",
    )

    readonly_fields = (
        "transcription",
        "score",
        "matched_surah",
        "matched_ayah",
        "audio_file",
        "created_at",
    )

    ordering = ("-created_at",)