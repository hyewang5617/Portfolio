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


if __name__ == "__main__":
    for feed in ("https://v3.velog.io/rss/@hyewang5617", "https://api.velog.io/rss/@hyewang5617"):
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
