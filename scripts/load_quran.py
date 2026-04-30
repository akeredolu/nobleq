import json
from quran.models import Surah, Ayah

def load_quran_into_db():
    file_path = r"C:\Users\MR WAHEED\Documents\nobleq\quran.json"

    with open(file_path, encoding="utf-8") as f:
        data = json.load(f)

    print("✅ Loading Qur'an into database...")

    for surah_data in data['surahs']:
        print(f"📖 Creating Surah {surah_data['number']}")

        surah = Surah.objects.create(
            number=surah_data['number'],
            name_arabic=surah_data.get('name_arabic', ''),
            name_english=surah_data.get('name', ''),
            total_ayahs=len(surah_data['ayahs'])
        )

        for ayah_data in surah_data['ayahs']:
            Ayah.objects.create(
                surah=surah,
                number=ayah_data['number'],
                text_arabic=ayah_data['text'],
                text_simple=ayah_data['text'],
                audio_url=f"https://cdn.islamic.network/quran/audio/128/ar.alafasy/{str(surah.number).zfill(3)}{str(ayah_data['number']).zfill(3)}.mp3"
            )

    print("✅ FULL Qur'an loaded successfully!")
