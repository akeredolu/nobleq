from difflib import SequenceMatcher
import re

from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Question, Choice, QuizResult
from .serializers import QuestionSerializer


# =========================
# NORMALIZATION (IMPROVED)
# =========================
def normalize(text):
    if not text:
        return ""

    # remove spaces
    text = text.strip().replace(" ", "")

    # remove Arabic tashkeel (harakat)
    text = re.sub(r'[\u0617-\u061A\u064B-\u0652]', '', text)

    return text


# =========================
# GET QUESTIONS
# =========================
class QuizView(APIView):
    def get(self, request):
        questions = Question.objects.all()
        serializer = QuestionSerializer(questions, many=True)
        return Response(serializer.data)


# =========================
# SUBMIT QUIZ
# =========================
class SubmitQuizView(APIView):
    def post(self, request):
        student_id = request.data.get('student')
        answers = request.data.get('answers', {})

        if not student_id:
            return Response({"error": "Student ID is required"}, status=400)

        score = 0
        total = 0
        details = []  # 🔥 per-question feedback

        for question_id, data in answers.items():
            try:
                question = Question.objects.get(id=question_id)
                is_correct = False

                # =========================
                # MCQ
                # =========================
                if question.question_type == "mcq":
                    total += 1

                    answer_id = data.get("answer") if isinstance(data, dict) else data

                    try:
                        choice = Choice.objects.get(id=answer_id)

                        if choice.question_id == question.id and choice.is_correct:
                            score += 1
                            is_correct = True

                    except Choice.DoesNotExist:
                        pass

                # =========================
                # TEXT / AYAH
                # =========================
                elif question.question_type == "text":
                    total += 1

                    user_text = data.get("answer") if isinstance(data, dict) else str(data)

                    if question.ayah:
                        correct_text = (
                            question.ayah.text_simple
                            or question.ayah.text_arabic
                        )

                        similarity = SequenceMatcher(
                            None,
                            normalize(user_text),
                            normalize(correct_text)
                        ).ratio()

                        if similarity >= 0.85:
                            score += 1
                            is_correct = True

                # =========================
                # STORE FEEDBACK
                # =========================
                details.append({
                    "question_id": question.id,
                    "correct": is_correct
                })

            except Question.DoesNotExist:
                continue

        # =========================
        # SAVE RESULT
        # =========================
        QuizResult.objects.create(
            student_id=student_id,
            score=score,
            total_questions=total
        )

        return Response({
            "score": score,
            "total": total,
            "details": details  # 🔥 important for frontend
        })