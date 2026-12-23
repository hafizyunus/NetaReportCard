"""Turn the downloaded question lists into per-MLA counts, plus full detail for one MLA."""
import difflib, json, re, statistics, sys, urllib.parse
from collections import Counter, defaultdict
from pathlib import Path
from common import ROOT, fetch, text, save, html
CH = {"ന്": "ൻ", "ര്": "ർ", "ല്": "ൽ", "ള്": "ൾ", "ണ്": "ൺ", "റ്": "ർ"}
def ml(s):
    """Old- and new-style Malayalam chillu letters look the same but are coded differently: unify them."""
    s = html.unescape(s)
    for a, b in CH.items(): s = s.replace(a + "\u200d", b)
    return s.replace("\u200d", "").replace("\u200c", "")
HON = r"^(?:ശ്രീമതി|ശ്രീ|ഡോക്ടർ|ഡോ|പ്രൊഫ|അഡ്വ|മിസ്)\s*\.?\s*"
def key(n):
    n = re.sub(r"^\*?\d*\s*", "", n)
    for _ in range(3): n = re.sub(HON, "", n.strip())
    return re.sub(r"[\s.,:()\-*]", "", n)

def split_names(s):
    parts = re.split(r"(?=(?:ശ്രീമതി|ശ്രീ\s*\.|ശ്രീ\s|ഡോ\s*\.|പ്രൊഫ\s*\.|അഡ്വ\s*\.))", s)
    out = []
    for x in parts:                          # "Shri. Dr. X" splits in two: a bare title is not a person
        if len(key(x)) > 2: out.append(x.strip(" ,"))
    return out

def parse(url, session, kind):
    p = ml(fetch(url)[0].decode("utf-8", "replace")); name = urllib.parse.unquote(url.rsplit("/", 1)[1])
    d = re.search(r"_(\d\d)(\d\d)(\d\d)", name); dept = (re.search(r"_\d{6}_\s*([a-z]+)", name) or [0, "starred"])[1]
    rng = re.search(r"\((\d+)\s*-\s*(\d+)", name)
    # answer links carry the question number (u00030-220626-...) and the title as link text
    links = {}
    for href, t in re.findall(r'<a[^>]*href="([^"]*/ans/[^"]+\.pdf)"[^>]*>(.*?)</a>', p, re.S | re.I):
        n = re.match(r"[us]\D*0*(\d+)", href.rsplit("/", 1)[1], re.I)
        if n:
            o = links.setdefault(int(n[1]), [urllib.parse.urljoin(url, href), ""]); o[1] = (o[1] + " " + text(t)).strip()
    t = text(p); lo, hi = (int(rng[1]), int(rng[2])) if rng else (1, 10**6)
    heads = [m for m in re.finditer(r"(?<![\d./])\*?\s?(\d{1,4})[\s.)*]*(?=" + r"(?:ശ്രീമതി|ശ്രീ|ഡോ|പ്രൊഫ|അഡ്വ|മിസ്)" + r")", t) if lo <= int(m[1]) <= hi]
    out, seen = [], set()
    for m in heads:
        no = int(m[1]); end = t.find(":", m.end())
        if no in seen or end < 0 or end - m.end() > 700: continue
        seen.add(no); names = split_names(t[m.end():end])
        nxt = re.search(r"\(എ\)", t[end:end + 400]); body = t[end + 1:end + 1500]
        body = re.sub(r"^.*?(?:നൽകുമോ|നല്കുമോ|നൽകാമോ)\s*:?", "", body, count=1) if "താഴെ" in body[:15] else body
        q = body.find("?"); l = links.get(no, [None, ""])
        out.append({"no": no, "session": session, "kind": kind, "date": f"20{d[3]}-{d[2]}-{d[1]}", "dept": dept, "title": l[1],
                    "names": names, "list_url": url, "answer": l[0], "text": body[:q + 1 if q > 0 else 900].strip()})
    return out, (hi - lo + 1 if rng else None)

files = json.loads((ROOT / "data/assembly_files.json").read_text(encoding="utf-8"))["files"] if len(sys.argv) < 2 else json.loads(Path(sys.argv[1]).read_text())
qs, gaps = [], []
for f in files:
    q, want = parse(f["url"], f["session"], f["kind"]); qs += q
    if want != len(q): gaps.append((f["url"].rsplit("/", 1)[1], want, len(q)))
cnt, disp = Counter(), {}
for q in qs:
    for k in {key(n) for n in q["names"]}: cnt[k] += 1
    for n in q["names"]: disp.setdefault(key(n), re.sub(r"^\*?\d+\s*", "", n))
canon = {}                                   # merge spelling variants into the commonest form
for k, _ in cnt.most_common():
    m = difflib.get_close_matches(k, set(canon.values()), 1, 0.88)
    canon[k] = m[0] if m else k
tot, by = Counter(), defaultdict(Counter)
for q in qs:
    q["who"] = sorted({canon[key(n)] for n in q["names"]})
    for w in q["who"]: tot[w] += 1; by[w][q["kind"]] += 1
me = canon.get(key(ml("എം. വിൻസെന്റ്"))); mine = [q for q in qs if me in q["who"]]
vals = sorted(tot.values(), reverse=True)
print("questions", len(qs), "MLAs", len(tot), "mean", round(statistics.mean(vals), 1), "median", statistics.median(vals), "| me", me, tot[me], dict(by[me]), "rank", 1 + sum(v > tot[me] for v in vals))
print("count gaps", len(gaps), gaps[:12]); print("merged", [(disp[a], disp[b]) for a, b in canon.items() if a != b][:60]); print("low", [(disp[k], v) for k, v in tot.most_common()[-12:]])
if len(sys.argv) < 2:
    save("assembly_questions.json", {"total": len(qs), "sessions": sorted({q["session"] for q in qs}), "first": min(q["date"] for q in qs), "last": max(q["date"] for q in qs),
        "mlas": [{"name": disp[k], "n": v, "me": k == me} for k, v in tot.most_common()], "mean": statistics.mean(vals), "median": statistics.median(vals), "gaps": gaps,
        "mine": [{k: v for k, v in q.items() if k not in ("names", "who")} | {"cosigners": len(q["who"]) - 1} for q in sorted(mine, key=lambda x: x["date"])]})
