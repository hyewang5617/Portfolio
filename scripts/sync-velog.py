import json
import re
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path
from urllib.request import urlopen


def recent_posts(xml):
    posts = []
    for item in ET.fromstring(xml).findall("./channel/item"):
        url = item.findtext("link", "").strip()
        if not url.startswith("https://velog.io/@hyewang5617/"):
            continue
        description = item.findtext("description", "")
        content = item.findtext("{http://purl.org/rss/1.0/modules/content/}encoded", description)
        image = re.search(r'<img\b[^>]*\bsrc=["\'](https://[^"\']+)', content, re.I)
        media = item.find("{http://search.yahoo.com/mrss/}thumbnail")
        thumbnail = media.get("url", "") if media is not None else ""
        summary = " ".join(unescape(re.sub(r"<[^>]+>", " ", description)).split())
        posts.append((
            parsedate_to_datetime(item.findtext("pubDate")),
            dict(title=item.findtext("title", ""), url=url, summary=summary[:139] + "…" if len(summary) > 140 else summary,
                 image=thumbnail or (unescape(image[1]) if image else "")),
        ))
    return [dict(post, date=date.date().isoformat()) for date, post in sorted(posts, key=lambda row: row[0], reverse=True)[:4]]


def profile_posts(html):
    # shortcut: follows Velog's public article markup, update if the site changes it.
    posts = []
    for article in re.findall(r"<article\b[^>]*>(.*?)</article>", html, re.S):
        link = re.search(r'href="(/@hyewang5617/[^"]+)"', article)
        title = re.search(r"<h2\b[^>]*>(.*?)</h2>", article, re.S)
        date = re.search(r'<time\b[^>]*datetime="(\d{4}-\d{2}-\d{2})', article, re.I)
        if not (link and title and date):
            continue
        summary = re.search(r"<p\b[^>]*>(.*?)</p>", article, re.S)
        image = re.search(r'<img\b[^>]*\bsrc="(https://[^"]+)"', article)
        clean = lambda value: unescape(re.sub(r"<[^>]+>", "", value)).strip()
        excerpt = clean(summary[1]) if summary else ""
        posts.append(dict(title=clean(title[1]), url="https://velog.io" + unescape(link[1]),
                          date=date[1], image=unescape(image[1]) if image else "",
                          summary=excerpt[:139] + "…" if len(excerpt) > 140 else excerpt))
    return posts[:4]


if __name__ == "__main__":
    try:
        with urlopen("https://velog.io/@hyewang5617/posts", timeout=25) as response:
            posts = profile_posts(response.read().decode("utf-8"))
    except OSError as error:
        print(f"Velog profile: {error}")
        posts = []
    for feed in ("https://v3.velog.io/rss/@hyewang5617", "https://api.velog.io/rss/@hyewang5617"):
        if posts:
            break
        try:
            with urlopen(feed, timeout=25) as response:
                posts = recent_posts(response.read())
            if posts:
                break
        except (OSError, ET.ParseError, ValueError) as error:
            print(f"{feed}: {error}")
    else:
        raise SystemExit("Velog returned no usable posts. Keeping the previous snapshot.")
    Path("velog-posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
