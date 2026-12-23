"""Shared fetch helper: caches every page on disk and honours each site's crawl delay."""
import codecs, hashlib, html, json, re, time, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DELAY = {"niyamasabha.org": 10, "prsindia.org": 10}   # from their robots.txt
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"
_last = {}

def fetch(url, refresh=False, timeout=30, tries=2):
    """Return (bytes, 'YYYY-MM-DD' fetched). Cached copies are reused unless refresh=True."""
    host = urllib.parse.urlsplit(url).netloc.replace("www.", "")
    d = RAW / host; d.mkdir(parents=True, exist_ok=True)
    f = d / (hashlib.md5(url.encode()).hexdigest()[:12] + Path(urllib.parse.urlsplit(url).path).suffix[:5])
    if f.exists() and f.stat().st_size and not refresh:
        return f.read_bytes(), datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d")
    err = None
    for _ in range(tries):
        wait = DELAY.get(host, 1) - (time.time() - _last.get(host, 0))
        if wait > 0: time.sleep(wait)
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout)
            b = r.read(); _last[host] = time.time()
            if not b: raise ValueError("empty reply")
            f.write_bytes(b)
            return b, datetime.now().strftime("%Y-%m-%d")
        except Exception as e:
            err = e; _last[host] = time.time()
    raise RuntimeError(f"{url}: {err}")

def decode(b):
    """PRS pages are UTF-8 with stray Windows-1252 bytes (dashes, quotes); keep both readable."""
    codecs.register_error("cp1252", lambda e: (e.object[e.start:e.end].decode("cp1252", "replace"), e.end))
    return b.decode("utf-8", "cp1252")

def text(fragment):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", fragment, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", t))).strip()

def save(name, obj):
    p = ROOT / "data" / name; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8"); print("saved", p)
