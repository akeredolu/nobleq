from rest_framework import serializers
from .models import Memorization


class MemorizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Memorization
        fields = '__all__'
