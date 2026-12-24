"""Vector long-term memory. ChromaDB if installed, else cosine-similarity fallback on SQLite."""
import os, json, sqlite3, hashlib
def _embed(text):  # deterministic local fallback embedding (hash n-grams)
    import math
    v = [0.0]*256
    t = text.lower().encode()
    for i in range(len(t)-2):
        v[hash(t[i:i+3]) % 256] += 1.0
    n = math.sqrt(sum(x*x for x in v)) or 1
    return [x/n for x in v]
class LongTermMemory:
    def __init__(self, path):
        os.makedirs(path, exist_ok=True)
        try:
            import chromadb
            self.chroma = chromadb.PersistentClient(path=path)
            self.col = self.chroma.get_or_create_collection("jarvis")
            self._add = self._add_chroma; self._search = self._search_chroma
        except ImportError:
            self.chroma = None
            self.db = sqlite3.connect(os.path.join(path, "mem.db"))
            self.db.execute("CREATE TABLE IF NOT EXISTS mem (id TEXT PRIMARY KEY, text TEXT, vec TEXT)")
            self._add = self._add_sqlite; self._search = self._search_sqlite
    def _add_chroma(self, text, mid=None):
        self.col.upsert(documents=[text], ids=[mid or hashlib.sha1(text.encode()).hexdigest()],
                        embeddings=[_embed(text)])
    def _search_chroma(self, text, k=5):
        r = self.col.query(query_embeddings=[_embed(text)], n_results=k)
        return list(zip(r["documents"][0], r["distances"][0]))
    def _add_sqlite(self, text, mid=None):
        self.db.execute("INSERT OR REPLACE INTO mem VALUES (?,?,?)",
            (mid or hashlib.sha1(text.encode()).hexdigest(), text, json.dumps(_embed(text))))
        self.db.commit()
    def _search_sqlite(self, text, k=5):
        q = _embed(text); out = []
        for mid, t, v in self.db.execute("SELECT * FROM mem"):
            v = json.loads(v); d = 1 - sum(a*b for a, b in zip(q, v))
            out.append((t, d))
        return sorted(out, key=lambda x: x[1])[:k]
    def remember(self, text): self._add(text)
    def recall(self, text, k=5): return self._search(text, k)
