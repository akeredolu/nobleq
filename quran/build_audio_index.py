import numpy as np
import faiss
import requests
import os

from quran.models import Ayah
from quran.audio_embeddings import get_embedding


index = None
ayah_map = []


def download_temp(url, path):
    r = requests.get(url)
    with open(path, "wb") as f:
        f.write(r.content)


def build_index():
    global index, ayah_map

    embeddings = []

    ayahs = Ayah.objects.exclude(audio_url=None)

    for ayah in ayahs:
        try:
            temp_file = f"temp_{ayah.id}.mp3"

            download_temp(ayah.audio_url, temp_file)

            emb = get_embedding(temp_file)

            embeddings.append(emb)
            ayah_map.append(ayah.id)

            os.remove(temp_file)

        except Exception as e:
            print("Skip ayah:", ayah.id, e)

    embeddings = np.array(embeddings).astype("float32")

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    faiss.write_index(index, "quran.index")

    print("✅ FAISS index built")
