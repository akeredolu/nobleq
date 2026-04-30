import faiss

# load ONCE when server starts
index = faiss.read_index("quran.index")
