from quran.models import Ayah

def run():
    # Ensure Ayahs are ordered by Surah and Ayah number
    ayahs = Ayah.objects.all().order_by('surah__number', 'number')

    for ayah in ayahs:
        # Format numbers to 3 digits (001, 002, ...)
        surah_num = str(ayah.surah.number).zfill(3)
        ayah_num = str(ayah.number).zfill(3)

        # Construct audio URL
        ayah.audio_url = f"https://cdn.islamic.network/quran/audio/128/ar.alafasy/{surah_num}{ayah_num}.mp3"
        
        # Save only the audio_url field
        ayah.save(update_fields=["audio_url"])

    print(f"{ayahs.count()} audio URLs generated successfully!")
