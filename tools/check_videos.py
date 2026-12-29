"""Ask YouTube about every lesson video: does it exist, may other sites play it, and is the title right?"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
videos = []
for cid in ("py", "ai"):
    for module in json.loads((ROOT / f"docs/{cid}.json").read_text(encoding="utf-8"))["modules"]:
        for lesson in module["lessons"]:
            videos += [(lesson["id"], key, lesson[key]) for key in ("video", "video2") if key in lesson]

MEANING = {400: "not found", 401: "exists, but may not be played on other sites", 403: "exists, but may not be played on other sites", 404: "not found or private"}

def look(item):
    url = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/watch?v={item[2]['id']}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=15) as reply:
                return item, "ok", json.load(reply)
        except urllib.error.HTTPError as error:
            if error.code in MEANING:
                return item, MEANING[error.code], None
            problem = f"HTTP {error.code}"
        except OSError as error:
            problem = str(error)
        time.sleep(2)
    return item, "could not check: " + problem, None

with ThreadPoolExecutor(6) as pool:
    results = list(pool.map(look, videos))
bad = [r for r in results if r[1] != "ok"]
print(f"{len(results) - len(bad)} of {len(results)} videos can play on the site")
for (lesson, key, v), status, _ in bad:
    print(f"PROBLEM {lesson} {key} {v['id']} {v['title']!r}: {status}")
if "--details" in sys.argv:
    for (lesson, key, v), status, info in results:
        if info:
            print(lesson, key, v["id"], "|", info["title"], "|", info["author_name"], "| page says:", v["title"], "|", v["by"])
sys.exit(bool(bad))
