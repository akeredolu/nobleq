from rest_framework import serializers
from .models import Question, Choice, QuizResult
from quran.models import Ayah


# =========================
# AYAH SERIALIZER
# =========================
class AyahSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ayah
        fields = ['id', 'text_arabic']


# =========================
# CHOICE SERIALIZER
# =========================
class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'text']  # DO NOT expose is_correct


# =========================
# QUESTION SERIALIZER
# =========================
class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)
    ayah = AyahSerializer(read_only=True)  # 🔥 ADD THIS

    class Meta:
        model = Question
        fields = [
            'id',
            'question_text',
            'question_type',
            'choices',
            'ayah',  # 🔥 ADD THIS
        ]


# =========================
# RESULT SERIALIZER
# =========================
class QuizResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizResult
        fields = '__all__'