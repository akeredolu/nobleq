import os
import time  # Added for sleeping between retries
import requests
from quran.models import Ayah

BASE_URL = "https://cdn.islamic.network/quran/audio/128/ar.alafasy"
SAVE_DIR = "media/quran_audio"

os.makedirs(SAVE_DIR, exist_ok=True)

def download_all_audio():
    # Use a session for better performance with multiple requests
    session = requests.Session()
    
    ayahs = Ayah.objects.all().order_by("surah__number", "number")

    # 🔥 Preload surah offsets (FAST)
    surah_offsets = {}
    total = 0
    surahs = Ayah.objects.values_list("surah__number", flat=True).distinct().order_by("surah__number")

    for s in surahs:
        count = Ayah.objects.filter(surah__number=s).count()
        surah_offsets[s] = total
        total += count

    for ayah in ayahs:
        global_ayah_number = surah_offsets[ayah.surah.number] + ayah.number
        filename = f"{global_ayah_number}.mp3"
        filepath = os.path.join(SAVE_DIR, filename)
        url = f"{BASE_URL}/{filename}"

        # ✅ SAFE SKIP: Check if file exists and isn't empty
        if os.path.exists(filepath) and os.path.getsize(filepath) > 5000:
            # We also update the DB in case the last run saved the file but failed the DB save
            if not ayah.audio_url:
                ayah.audio_url = f"/media/quran_audio/{filename}"
                ayah.save()
            continue

        # 🛡️ RETRY LOGIC for network issues
        for attempt in range(3):
            try:
                print(f"⬇ Downloading: {filename} (Attempt {attempt + 1})")
                
                # Increased timeout to 25 seconds for slow connections
                r = session.get(url, timeout=25)

                if r.status_code == 200:
                    with open(filepath, "wb") as f:
                        f.write(r.content)

                    ayah.audio_url = f"/media/quran_audio/{filename}"
                    ayah.save()
                    break  # Success! Exit the retry loop
                
                elif r.status_code == 429:
                    print("🚦 Rate limited by server. Waiting 10s...")
                    time.sleep(10)
                else:
                    print(f"❌ Failed: {filename} (Status: {r.status_code})")
                    break # Stop retrying if it's a 404 or other non-network error

            except (requests.exceptions.RequestException, Exception) as e:
                if attempt < 2:
                    print(f"⚠ Connection issue on {filename}. Retrying in 3s...")
                    time.sleep(3)
                else:
                    print(f"🛑 Permanent Error for {filename}: {e}")

    print("🏁 Download process complete.")