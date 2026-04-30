import requests
import json
import time

def download_full_quran():
    print("Downloading full Qur'an data...")

    all_surahs = {}
    START_PAGE = 1
    END_PAGE = 604

    for page in range(START_PAGE, END_PAGE + 1):
        url = f"https://api.quran.com/api/v4/verses/by_page/{page}?fields=text_uthmani&words=false"
        retries = 0
        success = False

        while not success and retries < 5:
            try:
                response = requests.get(url, timeout=15)
                response.raise_for_status()
                data = response.json()
                success = True
            except requests.RequestException as e:
                retries += 1
                print(f"⚠️ Error on page {page}: {e}. Retry {retries}/5 in 5s...")
                time.sleep(5)

        if not success:
            print(f"❌ Failed to download page {page}. Skipping...")
            continue

        for verse in data.get('verses', []):
            verse_key = verse['verse_key']
            surah_num, ayah_num = map(int, verse_key.split(":"))

            text_arabic = verse.get('text_uthmani') or ""

            if surah_num not in all_surahs:
                all_surahs[surah_num] = {
                    "number": surah_num,
                    "name": f"Surah {surah_num}",
                    "name_arabic": f"سورة {surah_num}",
                    "ayahs": []
                }

            all_surahs[surah_num]["ayahs"].append({
                "number": ayah_num,
                "text": text_arabic
            })

        print(f"✅ Page {page} loaded. Surahs so far: {len(all_surahs)}")

        time.sleep(0.1)

    # 🔥 VERY IMPORTANT FIX: SORT EVERYTHING

    sorted_surahs = sorted(all_surahs.values(), key=lambda x: x['number'])

    for surah in sorted_surahs:
        surah['ayahs'] = sorted(surah['ayahs'], key=lambda x: x['number'])

    # Save properly sorted data
    with open(r"C:\Users\MR WAHEED\Documents\nobleq\quran.json", "w", encoding="utf-8") as f:
        json.dump({"surahs": sorted_surahs}, f, ensure_ascii=False, indent=2)

    print("✅ Qur'an JSON fixed, sorted, and saved correctly!")

# Run directly
if __name__ == "__main__":
    download_full_quran()
