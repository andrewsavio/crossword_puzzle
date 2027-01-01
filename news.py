"""Get one day's news: All India Radio for sports and current affairs, Scroll.in for entertainment.

    python news.py 2026-12-23 2026-12-27    # does each day have enough news?

news_for(day) returns a list of {title, url, published_date, topic, text}.
Article text stays in .cache/, which Git ignores.
"""
import html, json, re, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

IST = timezone(timedelta(hours=5, minutes=30))
CACHE = Path(__file__).with_name(".cache") / "news"
PER_TOPIC = 12
AIR = "https://newsonair.gov.in/wp-json/wp/v2/posts"
# All India Radio's English category numbers -> our topics. Anything else is "other".
AIR_TOPICS = {11: "sports", 39: "current_affairs", 41706: "current_affairs", 33: "current_affairs"}
AIR_OTHER = (37, 382, 384, 388, 12, 43)
# The radio site files some sports and film stories under "national" or "international".
SPORTS = re.compile(r"\b(cricket|t20i?|odi|hockey|chess|grandmaster|football|badminton|tennis|kabaddi|world cup|olympics?|khelo)\b", re.I)
FILMS = re.compile(r"\b(films?|filmmaker|actor|actress|cinema|movies?|singer|bollywood|hollywood|oscars?)\b", re.I)
_scroll_lock = threading.Lock()


def get(url, tries=3):
    """Download a page, returning (text, headers)."""
    for attempt in range(tries):
        try:
            time.sleep(0.3 + 3 * attempt)  # be gentle with the sites
            req = urllib.request.Request(url, headers={"User-Agent": "crossword-assignment/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace"), r.headers
        except OSError as e:
            error = e
    raise RuntimeError(f"could not download {url}: {error}")


def plain(markup):
    markup = re.sub(r"(?s)<(script|style|figure).*?</\1>", " ", markup)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup)).replace("<>", "")).strip()


def topic_of(title, categories):
    if 11 in categories or SPORTS.search(title):
        return "sports"
    if FILMS.search(title):
        return "entertainment"
    return next((AIR_TOPICS[c] for c in categories if c in AIR_TOPICS), "other")


def air(day):
    """All India Radio's English stories for one day (its dates are already IST)."""
    found, page, pages = [], 1, 1
    wanted = ",".join(map(str, (*AIR_TOPICS, *AIR_OTHER)))
    while page <= pages:
        body, headers = get(f"{AIR}?after={day}T00:00:00&before={day}T23:59:59&per_page=100&page={page}"
                            f"&categories={wanted}&_fields=date,link,title,categories,content")
        pages = int(headers.get("X-WP-TotalPages") or 1)
        page += 1
        for p in json.loads(body):
            title = plain(p["title"]["rendered"])
            if p["date"][:10] == day and p["link"].count("/") == 4:  # other languages have /hi/, /ur/ ...
                found.append({"title": title, "url": p["link"], "published_date": day,
                              "topic": topic_of(title, p["categories"]), "text": plain(p["content"]["rendered"])})
    return found


def parse_scroll(page, url):
    """Read one Scroll article. The date comes from the article itself, in IST."""
    when = re.search(r'"datePublished":\s*"([^"]+)"', page)
    title = re.search(r'"headline":\s*"((?:[^"\\]|\\.)*)"', page)
    start = page.find("scroll-article-content")
    if not (when and title and start > 0):
        return None
    text = " ".join(plain(p) for p in re.findall(r"(?s)<p>(.*?)</p>", page[start:]))
    return {"title": plain(json.loads(f'"{title[1]}"', strict=False)), "url": url,
            "published_date": str(datetime.fromisoformat(when[1]).astimezone(IST).date()),
            "topic": "entertainment", "text": text}


@lru_cache(None)
def scroll_list(page):
    body, _ = get(f"https://scroll.in/reel/page/{page}")
    return sorted(set(re.findall(r'href="(https://scroll\.in/reel/\d+/[^"?#]+)"', body)))


def scroll_article(url):
    saved = CACHE / "scroll" / f"{url.split('/')[4]}.json"
    if saved.exists():
        return json.loads(saved.read_text("utf-8"))
    story = parse_scroll(get(url)[0], url)
    if story:
        saved.parent.mkdir(parents=True, exist_ok=True)
        saved.write_text(json.dumps(story, ensure_ascii=False), "utf-8")
    return story


def scroll(day):
    """Walk back through Scroll's film section until every new story is older than `day`."""
    found, seen = [], set()
    with _scroll_lock, ThreadPoolExecutor(3) as pool:  # one day at a time, at most 3 downloads at once
        for page in range(1, 40):
            new = [u for u in scroll_list(page) if u not in seen]
            seen.update(new)
            stories = [a for a in pool.map(scroll_article, new) if a]
            found += [a for a in stories if a["published_date"] == day]
            if not stories or max(a["published_date"] for a in stories) < day:
                break
    return found


def choose(stories):
    """Keep the longest few stories per topic, without repeats."""
    unique = {a["title"].lower(): a for a in stories if a["text"]}.values()
    return [a for t in ("sports", "entertainment", "current_affairs", "other")
            for a in sorted((a for a in unique if a["topic"] == t), key=lambda a: -len(a["text"]))[:PER_TOPIC]]


def news_for(day):
    day = str(date.fromisoformat(day))
    saved = CACHE / f"{day}.json"
    if saved.exists():
        return json.loads(saved.read_text("utf-8"))
    stories = choose(air(day) + scroll(day))
    if day < str(datetime.now(IST).date()):  # only save finished days
        CACHE.mkdir(parents=True, exist_ok=True)
        saved.write_text(json.dumps(stories, ensure_ascii=False, indent=1), "utf-8")
    return stories


def enough(stories):
    """Return (is there enough news?, {topic: word counts})."""
    words = {t: [len(a["text"].split()) for a in stories if a["topic"] == t]
             for t in ("sports", "entertainment", "current_affairs", "other")}
    sports, films, affairs = words["sports"], words["entertainment"], words["current_affairs"]
    return (len(sports) >= 3 and sum(sports) >= 200 and len(affairs) >= 3 and sum(affairs) >= 200
            and sum(films) >= 400), words


if __name__ == "__main__":
    first, last = (date.fromisoformat(d) for d in (sys.argv[1], sys.argv[-1]))
    days = [str(first + timedelta(n)) for n in range((last - first).days + 1)]
    print("day         ok   sports  films (words)          current affairs  other")
    with ThreadPoolExecutor(3) as pool:
        for d, stories in zip(days, pool.map(news_for, days)):
            ok, w = enough(stories)
            print(f"{d}  {'yes' if ok else 'NO ':4} {len(w['sports']):<7} {str(w['entertainment']):22} "
                  f"{len(w['current_affairs']):<16} {len(w['other'])}", flush=True)
