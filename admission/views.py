from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from .models import Admission
from .serializers import AdmissionSerializer


class AdmissionCreateView(generics.CreateAPIView):
    queryset = Admission.objects.all()
    serializer_class = AdmissionSerializer


class AdmissionListView(generics.ListAPIView):
    queryset = Admission.objects.all()
    serializer_class = AdmissionSerializer