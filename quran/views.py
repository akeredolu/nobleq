from django.shortcuts import render

from rest_framework import generics
from .models import Surah, Ayah
from .serializers import SurahSerializer, AyahSerializer
from rest_framework.views import APIView
from rest_framework.response import Response


# List all Surahs
class SurahListView(generics.ListAPIView):
    queryset = Surah.objects.all().order_by('number')
    serializer_class = SurahSerializer


# Get single Surah with all Ayahs
class SurahDetailView(generics.RetrieveAPIView):
    queryset = Surah.objects.all()
    serializer_class = SurahSerializer
    lookup_field = 'id'


# Get Ayahs of a specific Surah
class AyahListView(generics.ListAPIView):
    serializer_class = AyahSerializer

    def get_queryset(self):
        surah_id = self.kwargs['surah_id']
        return Ayah.objects.filter(surah_id=surah_id).order_by('number')
    

class SmartPlaybackView(APIView):
    def get(self, request):
        surah_id = int(request.GET.get('surah'))
        ayah_number = int(request.GET.get('ayah'))
        mode = request.GET.get('mode', 'continue')  # continue | next | previous

        try:
            current_ayah = Ayah.objects.get(
                surah_id=surah_id,
                number=ayah_number
            )
        except Ayah.DoesNotExist:
            return Response({"error": "Ayah not found"}, status=404)

        if mode == 'previous':
            target_ayah = Ayah.objects.filter(
                surah_id=surah_id,
                number__lt=ayah_number
            ).order_by('-number').first()

        else:  # continue or next
            target_ayah = Ayah.objects.filter(
                surah_id=surah_id,
                number__gt=ayah_number
            ).order_by('number').first()

        if not target_ayah:
            return Response({"message": "No more ayahs in this direction"})

        return Response({
            "surah": target_ayah.surah.number,
            "ayah": target_ayah.number,
            "text": target_ayah.text_arabic,
            "audio_url": target_ayah.audio_url
        })
        
    
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Ayah


class QuranAudioListView(APIView):

    def get(self, request):

        ayahs = Ayah.objects.select_related("surah").only(
            "id",
            "number",
            "text_arabic",
            "audio_url",
            "surah__number",
            "surah__name_english"
        )

        results = []

        for ayah in ayahs:
            results.append({
                "id": ayah.id,
                "surah": ayah.surah.number,
                "surah_name": ayah.surah.name_english,
                "ayah": ayah.number,
                "text": ayah.text_arabic,
                "audio_url": ayah.audio_url
            })

        return Response({
            "count": len(results),
            "results": results
        })