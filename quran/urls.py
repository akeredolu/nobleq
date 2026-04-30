from django.urls import path
from .views import SurahListView, SurahDetailView, AyahListView
from .views import SmartPlaybackView
from .views import QuranAudioListView

urlpatterns = [
    path('surahs/', SurahListView.as_view()),
    path('surahs/<int:id>/', SurahDetailView.as_view()),
    path('surahs/<int:surah_id>/ayahs/', AyahListView.as_view()),
    path('play/', SmartPlaybackView.as_view()),
    path("audio/", QuranAudioListView.as_view()),
]
