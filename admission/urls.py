from django.urls import path
from .views import AdmissionCreateView, AdmissionListView

urlpatterns = [
    path('apply/', AdmissionCreateView.as_view()),
    path('all/', AdmissionListView.as_view()),
]
