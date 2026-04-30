from django.urls import path
from .views import MemorizationCreateView, StudentProgressView
from .views import StudentAnalyticsView

urlpatterns = [
    path('add/', MemorizationCreateView.as_view()),
    path('student/<int:student_id>/', StudentProgressView.as_view()),
    path('analytics/<int:student_id>/', StudentAnalyticsView.as_view()),

]
