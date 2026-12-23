"""Combine collected data + curated notes into one offline HTML file."""
import json, re
from collections import Counter
from common import ROOT, save, datetime
J = lambda p: json.loads((ROOT / "data" / p).read_text(encoding="utf-8"))
mla, mp, asm, mapd = J("m-vincent.json"), J("shashi-tharoor.json"), J("assembly_questions.json"), J("map.json")
cmp_, cml = J("curated/mp.json"), J("curated/mla.json")
par = J("curated/parties.json")
for m in asm["mlas"]: m["peer"] = m["name"] in par["INC"]
peers = [m["n"] for m in asm["mlas"] if m["peer"]]; cpm = [m["n"] for m in asm["mlas"] if m["name"] in par["CPI(M)"]]
assert len(peers) == len(par["INC"]) and len(cpm) == len(par["CPI(M)"]), "a name in parties.json no longer matches"
asm["peer_mean"] = sum(peers) / len(peers); asm["cpm_min"] = min(cpm); print("Congress mean", asm["peer_mean"], "CPI(M) mean", sum(cpm)/len(cpm), "min", min(cpm))
iso = lambda d: "-".join(reversed(d.split(".")))
def themes(news, cur):
    n0 = len(news); news = [n for n in news if not n.get("withheld")]
    out, used = [], set()
    for t in cur["news"]:
        items = [n for n in news if any(m in n["title"] for m in t["match"])]
        assert items, "theme without a source: " + t["theme"]
        used |= {n["url"] for n in items}; out.append({"theme": t["theme"], "summary": t["summary"], "items": items})
    return {"themes": out, "total": n0, "withheld": n0 - len(news), "used": len(used), "rest": [n for n in news if n["url"] not in used]}
def scope(t):
    if t in cmp_["local_questions"]: return "local"
    return "state" if "Kerala" in t or t in cmp_["state_questions"] else "national"
for t in cmp_["local_questions"] + cmp_["state_questions"]: assert any(q["title"] == t for q in mp["now"]["question_list"]), t
mq = [{"date": iso(q["date"]), "title": re.sub(r"\s+\d{1,2}$", "", q["title"]), "topic": {"Communication": "Communications"}.get(q["ministry"], q["ministry"]), "scope": scope(q["title"]), "url": q["url"], "kind": q["type"]} for q in mp["now"]["question_list"]]
for t in cmp_["local_debates"]: assert any(t in d["title"] for d in mp["now"]["debate_list"]), t
db = [{"date": iso(d["date"]), "title": d["title"], "topic": d["type"], "scope": "local" if any(t in d["title"] for t in cmp_["local_debates"]) else "state" if "Kerala" in d["title"] else "national", "url": d["url"]} for d in mp["now"]["debate_list"]]
aq = []
for q in asm["mine"]:
    c = cml["questions"].get(f'{q["session"]}-{q["kind"]}-{q["no"]}')
    assert c, f'untranslated question {q["session"]}-{q["kind"]}-{q["no"]}'
    aq.append({"date": q["date"], "title": c[0], "ml": q["title"], "topic": c[2], "scope": c[1], "url": q["answer"] or q["list_url"], "kind": "Starred" if q["kind"] == "s" else "Unstarred", "co": q["cosigners"], "answered": bool(q["answer"])})
def cases(a):
    p, c = a["pending_text"], a["convicted_text"]
    return {k: a[k] for k in ("source", "fetched", "cases", "assets", "liabilities", "education")}
data = {"built": datetime.now().strftime("%d %B %Y"), "map": mapd, "segments": cml["segments"],
  "mla": {"name": mla["name"], "party": mla["party"], "past": {k: mla["past"][k] for k in ("source", "period", "attendance", "questions")}, "asm": {k: asm[k] for k in ("total", "first", "last", "mlas", "mean", "median", "sessions", "peer_mean", "cpm_min")}, "qs": aq, "aff": cases(mla["affidavit"]) | cml["affidavit"], "fund": mla["fund"], "news": themes(mla["news"], cml)},
  "mp": {"name": mp["name"], "party": mp["party"], "now": {k: mp["now"][k] for k in ("source", "period", "attendance", "debates", "questions", "bills", "sessions")}, "qs": mq, "debates": db, "bills": mp["now"]["bill_list"], "aff": cases(mp["affidavit"]) | cml["mp_affidavit"], "fund": mp["fund"], "news": themes(mp["news"], cmp_)}}
html = (ROOT / "collect" / "template.html").read_text(encoding="utf-8").replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(ROOT / "dashboard.html").write_text(html, encoding="utf-8")
print("built", len(html) // 1024, "KB | MP scope", Counter(q["scope"] for q in mq), "| MLA questions", len(aq), Counter(q["scope"] for q in aq))
