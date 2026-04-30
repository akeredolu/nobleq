from rest_framework import generics
from .models import Class, Enrollment, Feedback
from .serializers import ClassSerializer, EnrollmentSerializer, FeedbackSerializer


class ClassListView(generics.ListAPIView):
    queryset = Class.objects.all()
    serializer_class = ClassSerializer


class EnrollmentCreateView(generics.CreateAPIView):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer


class FeedbackCreateView(generics.CreateAPIView):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer


class StudentFeedbackView(generics.ListAPIView):
    serializer_class = FeedbackSerializer

    def get_queryset(self):
        student_id = self.kwargs['student_id']
        return Feedback.objects.filter(student_id=student_id)