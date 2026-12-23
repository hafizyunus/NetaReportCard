"""Collect PRS activity, affidavit summary, fund works and news for each person. No AI here: numbers only."""
import json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from common import decode, fetch, text, save, html, UA, RAW, datetime
P = json.loads(Path(__file__).with_name("people.json").read_text(encoding="utf-8"))
REFRESH = "--refresh" in sys.argv
num = lambda s: float(re.sub(r"[^\d.]", "", s))

def rows(page, title):
    """Rows of the PRS table that follows a heading, as (cells, link)."""
    i = page.find(title)
    if i < 0: return []
    t = page[i:page.find("</table>", i)]
    out = []
    for r in re.findall(r"<tr.*?</tr>", t, re.S):
        c = [text(x) for x in re.findall(r"<td.*?</td>", r, re.S)]
        l = re.search(r'href="(https?://[^"]+)"', r)
        if c: out.append((c, l.group(1) if l else None))
    return out

def prs(url):
    b, d = fetch(url, REFRESH); p = decode(b); t = text(p)
    o = {"source": url, "fetched": d}
    m = re.search(r"Data corresponds to the period from ([\d-]+) to ([\d-]+)", t)
    if m: o["period"] = m.groups()
    for k, lab in (("attendance", "Attendance"), ("debates", r"No\. of Debates"), ("questions", r"(?:No\. of )?Questions"), ("bills", r"Private Member's Bills")):
        m = re.search(lab + r" Selected (?:MP|MLA) ([\d.]+) ?%?(?: National Average ([\d.]+) ?%?)? State Average ([\d.]+)", t)
        if m: o[k] = {"value": num(m[1]), "national": num(m[2]) if m[2] else None, "state": num(m[3])}
    o["sessions"] = [{"session": c[0], "pct": num(c[1]) if re.search(r"\d", c[1]) else None} for c, _ in rows(p, "Attendance details of")]
    o["debate_list"] = [{"date": c[0], "title": c[1], "type": c[2], "url": l} for c, l in rows(p, "Debates (Participated")]
    o["question_list"] = [{"date": c[0], "title": c[1], "type": c[2], "ministry": c[3], "url": l} for c, l in rows(p, "Questions details of")]
    o["bill_list"] = [{"date": c[0], "title": c[1], "status": c[2]} for c, _ in rows(p, "Private Member Bills (")]
    o["no_data"] = "Data not available" in t
    return o

def affidavit(url):
    b, d = fetch(url, REFRESH); t = text(b.decode("utf-8", "replace"))
    g = lambda r: (re.search(r, t) or [None, None])[1]
    part = lambda a, z: t[t.find(a):t.find(z, t.find(a))]
    pend = part("Cases where Pending", "Cases where Convicted"); conv = part("Cases where Convicted", "Disclaimer:")
    return {"source": url, "fetched": d, "cases": int(g(r"Number of Criminal Cases: (\d+)") or 0),
            "assets": g(r"Assets: Rs ([\d,]+)"), "liabilities": g(r"Liabilities: (?:Rs )?([\d,]+|Nil)"),
            "education": g(r"Educational Details Category: (Graduate Professional|Post Graduate|Doctorate|Graduate|\w+)"),
            "charges_brief": part("Brief Details of IPC", "Cases where Pending"), "pending_text": pend, "convicted_text": conv}

EXCLUDE = json.loads((RAW.parent / "curated/mla.json").read_text(encoding="utf-8"))["exclude_news"]
def news(qs):
    seen, out = set(), []
    for q, hl, ceid in qs:
        u = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, "hl": hl, "gl": "IN", "ceid": ceid})
        for it in re.findall(r"<item>(.*?)</item>", fetch(u, REFRESH)[0].decode("utf-8", "replace"), re.S):
            f = lambda k: html.unescape((re.search(rf"<{k}[^>]*>(.*?)</{k}>", it, re.S) or ["", ""])[1])
            src = f("source"); ti = f("title").removesuffix(" - " + src)
            if ti in seen: continue
            seen.add(ti)
            if any(x in ti for x in EXCLUDE):    # keep only the fact that one was withheld
                out.append({"date": "", "title": "[withheld]", "outlet": "", "url": "", "withheld": True}); continue
            out.append({"date": datetime.strptime(f("pubDate")[5:16], "%d %b %Y").strftime("%Y-%m-%d"), "title": ti, "outlet": src, "url": f("link")})
    return sorted(out, key=lambda x: x["date"], reverse=True)

def mla_fund(api):
    f = RAW / "ads_kerala_280.html"
    if REFRESH or not f.exists():
        r = urllib.request.Request(api, data=b"", headers={"User-Agent": UA, "X-Requested-With": "XMLHttpRequest"})
        f.write_bytes(urllib.request.urlopen(r, timeout=30).read())
    out = []
    for r in re.findall(r"<tr.*?</tr>", f.read_text(encoding="utf-8"), re.S):
        c = [text(x) for x in re.findall(r"<td.*?</td>", r, re.S)]
        y = next((i for i, x in enumerate(c) if re.fullmatch(r"\d{4}-\d{4}", x)), None)
        if y: out.append({"pid": c[1], "name": c[y-1], "year": c[y], "cost_lakh": num(c[y+1]), "dept": c[y+2]})
    return out

def mp_fund(url):
    b, d = fetch(url, REFRESH); t = text(b.decode("utf-8", "replace")); o = {"source": url, "fetched": d}
    o["as_of"] = re.search(r"MPLADS spending by .*? Data as of ([\w ]+?) Allocated", t)[1]
    for k, r in (("allocated", r"Allocated since June 2024: ₹([\d.]+)()"), ("recommended", r"Recommended: ₹([\d.]+) crore for (\d+)"), ("sanctioned", r"Sanctioned: ₹([\d.]+) crore for (\d+)"), ("spent", r"Spent: ₹([\d.]+) crore on (\d+)")):
        m = re.search(r, t); o[k] = {"crore": float(m[1]), "works": int(m[2]) if m[2] else None}
    o["completed"] = int(re.search(r"Completed: (\d+)", t)[1]); return o

def person(k):
    p = P[k]; o = {x: p[x] for x in ("id", "name", "role", "seat", "house", "party")}
    o["now"] = prs(p["prs_now"])
    if "prs_past" in p: o["past"] = prs(p["prs_past"])
    o["affidavit"] = affidavit(p["affidavit"]); o["news"] = news(p["news"])
    if k == "mla": o["fund"] = {"source": p["fund_page"], "works": mla_fund(p["fund_api"])}
    else: o["fund"] = mp_fund(p["fund_page"])
    save(f"{p['id']}.json", o)
    s = o.get("past") or o["now"]
    print(k, {x: s.get(x) for x in ("period", "attendance", "debates", "questions", "bills")}, len(s["sessions"]), len(s["debate_list"]), len(s["question_list"]), len(s["bill_list"]), "news", len(o["news"]))
    print({x: o["affidavit"][x] for x in ("cases", "assets", "liabilities", "education")}, o["fund"] if k == "mp" else (len(o["fund"]["works"]), sum(w["cost_lakh"] for w in o["fund"]["works"])))

with ThreadPoolExecutor(2) as ex: list(ex.map(person, P))
