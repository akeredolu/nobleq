from rest_framework import serializers
from .models import Surah, Ayah


class AyahSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ayah
        fields = ['id', 'number', 'text_arabic', 'audio_url']


class SurahSerializer(serializers.ModelSerializer):
    ayahs = AyahSerializer(many=True, read_only=True)

    class Meta:
        model = Surah
        fields = ['id', 'number', 'name_arabic', 'name_english', 'total_ayahs', 'ayahs']
