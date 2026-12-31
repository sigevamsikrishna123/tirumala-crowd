"""Collects TTD's daily pilgrim count and the weather, and saves them in data.json.
Runs once or more a day on GitHub. Uses only Python's standard library."""
import csv, datetime as dt, html, json, re, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
SITE = "https://news.tirumala.org"
UA = "Mozilla/5.0 (compatible; tirumala-crowd-forecast/1.0)"
LOW, HIGH = 20000, 130000      # counts outside this range are not saved
MAX_WAIT = 72                  # waits above this are not saved
LOOK_BACK = 45                 # days
STALE_DAYS = 4                 # the run is marked failed if no count is newer than this

COUNT = re.compile(r"darshan\s+on\s+(\d{1,2})\s*[.\-/]\s*(\d{1,2})\s*[.\-/]\s*(\d{4})\W{0,8}(\d{1,3}(?:,\d{2,3})+|\d{5,6})(?!\d)", re.I)
SITUATION = re.compile(r"situation\s+on\s+(\d{1,2})\s*[.\-/]\s*(\d{1,2})\s*[.\-/]\s*(\d{4})", re.I)
WAIT = re.compile(r"sarva\s*darshan\w*\s*(?:\([^)]*\))?[^\w]{0,12}(\d{1,2})(?:\s*(?:-|–|—|to)\s*(\d{1,2}))?\s*(?:h\b|hrs?\b|hours?\b)", re.I)
DIRECT = re.compile(r"direct\s+line", re.I)


def date(d, m, y):
    try:
        return dt.date(int(y), int(m), int(d))
    except ValueError:
        return None


def text_of(page):
    page = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", page)
    page = re.sub(r"<!\[CDATA\[|\]\]>", " ", page)
    page = html.unescape(html.unescape(re.sub(r"<[^>]+>", " ", page)))
    page = re.sub(r"<[^>]+>", " ", page)
    return re.sub(r"\s+", " ", page)


def bulletins(text):
    """Yields (count date, count, wait date, wait hours) for each full bulletin."""
    hits = list(COUNT.finditer(text))
    i = 0
    while i < len(hits):
        j = i
        # title and body repeat the same number, sometimes with different dates
        while (j + 1 < len(hits) and hits[j + 1][4] == hits[i][4]
               and hits[j + 1].start() - hits[j].end() < 400
               and "onsure" not in text[hits[j].end():hits[j + 1].start()]):
            j += 1
        end = hits[j + 1].start() if j + 1 < len(hits) else len(text)
        block = text[hits[j].end():min(end, hits[j].end() + 900)]
        if re.search(r"tonsure|hundi", block, re.I):      # skips sidebars, which hold titles only
            days = [date(*h.group(1, 2, 3)) for h in hits[i:j + 1]]
            days = [d for d in days if d]
            s = SITUATION.search(block)
            now = date(*s.groups()) if s else None
            if days:
                day = days[-1]
                if now and now - dt.timedelta(1) in days:
                    day = now - dt.timedelta(1)
                w = WAIT.search(block)
                wait = None
                if w:
                    a = int(w[1]); b = int(w[2] or a)
                    wait = (a + b) / 2
                elif DIRECT.search(block):
                    wait = 0
                yield day, int(hits[i][4].replace(",", "")), now or day + dt.timedelta(1), wait
        i = j + 1


def get(url, tries=3):
    for n in range(tries):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
            with urllib.request.urlopen(r, timeout=40) as f:
                return f.read().decode("utf-8", "replace")
        except Exception as e:
            err = e
            if n + 1 < tries:
                time.sleep(4 * (n + 1))
    raise err


def collect_counts(foot, today, log):
    first = today - dt.timedelta(LOOK_BACK)
    links, reached = [], 0

    def take(text):
        for day, n, wday, wait in bulletins(text):
            if not first <= day < today:
                continue
            k = day.isoformat()
            if not LOW <= n <= HIGH:
                log.append(f"{k}: count {n} looks wrong, not saved")
            else:
                old = foot.setdefault(k, {}).get("t")
                if old is None:
                    foot[k]["t"] = n
                    log.append(f"{k}: added {n}")
                elif old != n:
                    log.append(f"{k}: TTD shows {n}, kept saved {old}")
            if wait is not None and first <= wday <= today and wait <= MAX_WAIT:
                w = foot.setdefault(wday.isoformat(), {})
                if "w" not in w:
                    w["w"] = wait

    stamp = int(time.time())
    for url in [f"{SITE}/category/darshan/?v={stamp}", f"{SITE}/category/darshan/page/2/?v={stamp}",
                f"{SITE}/category/darshan/feed/?v={stamp}"]:
        try:
            page = get(url)
            reached += 1
            links += re.findall(r'https://news\.tirumala\.org/total-pilgrims-who-had-darshan-on-[\w-]+/?', page)
            take(text_of(page))
        except Exception as e:
            log.append(f"{url.split('?')[0]}: {e}")
    # open single bulletins only while a recent day is still missing its count or wait
    def missing():
        days = [today - dt.timedelta(i) for i in range(1, 8)]
        return any("t" not in foot.get(d.isoformat(), {}) or
                   "w" not in foot.get((d + dt.timedelta(1)).isoformat(), {}) for d in days)
    for url in list(dict.fromkeys(links))[:10]:
        if not missing():
            break
        try:
            take(text_of(get(url, 2)))
            time.sleep(1)
        except Exception as e:
            log.append(f"{url}: {e}")
    return reached


def collect_weather(old, today, log):
    url = ("https://api.open-meteo.com/v1/forecast?latitude=13.683&longitude=79.347&elevation=853"
           "&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max"
           "&timezone=Asia%2FKolkata&past_days=31&forecast_days=10")
    try:
        d = json.loads(get(url))["daily"]
    except Exception as e:
        log.append(f"weather: {e}")
        return old
    actual, ahead = dict(old.get("actual", {})), {}
    for k, hi, lo, mm, p in zip(d["time"], d["temperature_2m_max"], d["temperature_2m_min"],
                                d["precipitation_sum"], d["precipitation_probability_max"]):
        if hi is None or lo is None:
            continue
        if k < today.isoformat():
            actual[k] = [hi, lo, mm or 0]
        else:
            ahead[k] = [hi, lo, p or 0, mm or 0]
    return {"checked": today.isoformat(), "actual": actual, "forecast": ahead}


def read_manual(foot, events, log):
    f = HERE / "manual.csv"
    if not f.exists():
        return
    for row in csv.DictReader(f.read_text(encoding="utf-8-sig").splitlines()):
        row = {(a or "").strip().lower(): (b or "").strip() for a, b in row.items() if isinstance(b, (str, type(None)))}
        k = row.get("date", "")
        if not k or k.startswith("#"):
            continue
        try:
            dt.date.fromisoformat(k)
            if row.get("count"):
                foot.setdefault(k, {})["t"] = int(row["count"].replace(",", ""))
            if row.get("wait"):
                foot.setdefault(k, {})["w"] = float(row["wait"])
            if row.get("note"):
                events[k] = {"note": row["note"][:200], "exclude": row.get("exclude", "").lower() in ("yes", "true", "1")}
        except ValueError:
            log.append(f"manual.csv: could not read the row for {k}")


def main():
    path = HERE / "data.json"
    data = json.loads(path.read_text())
    now = dt.datetime.now(IST)
    today, log = now.date(), []
    foot = data["footfall"]
    ok = collect_counts(foot, today, log)
    data["weather"] = collect_weather(data.get("weather", {}), today, log)
    data["events"] = {}
    read_manual(foot, data["events"], log)
    data["footfall"] = {k: foot[k] for k in sorted(foot) if foot[k]}
    data["updated"] = now.strftime("%Y-%m-%dT%H:%M+05:30")
    data["log"] = log[-30:]
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("\n".join(log) or "Nothing new.")
    print("TTD pages opened:", ok)


def health():
    foot = json.loads((HERE / "data.json").read_text())["footfall"]
    last = max(k for k in foot if "t" in foot[k])
    age = (dt.datetime.now(IST).date() - dt.date.fromisoformat(last)).days
    print("Newest count:", last)
    if age > STALE_DAYS:
        sys.exit(f"No new TTD count for {age} days. Add the missing days to manual.csv, or check update.py.")


if __name__ == "__main__":
    health() if "--health" in sys.argv else main()
