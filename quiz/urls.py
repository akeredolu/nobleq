from django.urls import path
from .views import QuizView, SubmitQuizView

urlpatterns = [
    path('', QuizView.as_view()),
    path('submit/', SubmitQuizView.as_view()),
]
