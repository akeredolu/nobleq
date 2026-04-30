from rest_framework import serializers
from .models import Recitation


class RecitationCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Recitation
        fields = [
            "id",
            "audio_file",
        ]
        
        
class RecitationSerializer(serializers.ModelSerializer):
    surah_name = serializers.CharField(source="surah.name_english", read_only=True)
    surah_number = serializers.IntegerField(source="surah.number", read_only=True)

    ayah_start_text = serializers.CharField(source="ayah_start.text_arabic", read_only=True)
    ayah_end_text = serializers.CharField(source="ayah_end.text_arabic", read_only=True)

    class Meta:
        model = Recitation
        fields = [
            "id",

            "surah",
            "surah_number",
            "surah_name",

            "ayah_start",
            "ayah_end",
            "ayah_start_text",
            "ayah_end_text",

            "audio_file",
            "transcription",
            "score",

            "matched_surah",
            "matched_ayah",

            "created_at",
        ]