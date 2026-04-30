from django.urls import path
from .views import ClassListView, EnrollmentCreateView, FeedbackCreateView, StudentFeedbackView

urlpatterns = [
    path('', ClassListView.as_view()),
    path('enroll/', EnrollmentCreateView.as_view()),
    path('feedback/send/', FeedbackCreateView.as_view()),
    path('feedback/<int:student_id>/', StudentFeedbackView.as_view()),
]
