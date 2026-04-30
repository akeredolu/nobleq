from django.urls import path
from .views import RecitationCreateView, RecitationProcessView

urlpatterns = [
    path('upload/', RecitationCreateView.as_view()),
    path("process/", RecitationProcessView.as_view(), name="process"),
]