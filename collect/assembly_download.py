"""Download every 16th Kerala Assembly question list (starred + unstarred). Resumable."""
import re, urllib.parse
from common import fetch, save
BASE = "https://niyamasabha.org/codes/16kla/session_{}/qns/html/"
SESSIONS = [1, 2, 3]
out, failed = [], []
for s in SESSIONS:
    for kind in ("u", "s"):
        idx = BASE.format(s) + f"{kind}_qns_html.htm"
        try: page = fetch(idx, refresh=True)[0].decode("utf-8", "replace")
        except Exception as e: failed.append(str(e)); print("FAIL", e, flush=True); continue
        links = [l for l in dict.fromkeys(re.findall(r'href="([^"]+)"', page)) if re.match(kind + r"_\d{6}", l)]
        print(s, kind, len(links), flush=True)
        for l in links:
            url = urllib.parse.urljoin(idx, urllib.parse.quote(urllib.parse.unquote(l), safe="()_-./"))
            try: b, d = fetch(url); out.append({"session": s, "kind": kind, "url": url, "fetched": d})
            except Exception as e: failed.append(str(e)); print("FAIL", e, flush=True)
save("assembly_files.json", {"files": out, "failed": failed})
