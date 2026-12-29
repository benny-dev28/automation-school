"""Turn content/*.txt into docs/py.json and docs/ai.json (one module per line)."""
import json, random, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTION = re.compile(r"^@(\w+)(?: (.*))?$")
KNOWN = {"course", "module", "lesson", "project", "notes", "code", "code2", "files", "tfiles", "stdin", "tstdin",
         "try", "start", "check", "sol", "lab", "do", "quiz", "steps", "done", "stretch", "expecterror"}


def sections(text):
    name, head, body = None, "", []
    for line in text.splitlines():
        m = SECTION.match(line)
        if m and m[1] in KNOWN:
            if name:
                yield name, head, "\n".join(body).strip("\n")
            name, head, body = m[1], m[2] or "", []
        else:
            body.append(line)
    yield name, head, "\n".join(body).strip("\n")


def meta(body):
    out = {}
    for line in body.splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            out[key.strip()] = value.strip()
    return out


def video(text):
    vid, title, channel = [p.strip() for p in (text + " | ").split("|")[:3]]
    assert re.fullmatch(r"[\w-]{11}", vid), vid
    return {"id": vid, "title": title, "by": channel}


def bullets(body):
    return [l[2:] for l in body.splitlines() if l.startswith("- ")]


FILE = re.compile(r"^[\w./-]+\.(txt|csv|json|log|jpg|png|pdf)$")


def files(body):
    out, name = {}, None
    for line in body.splitlines():
        if FILE.match(line):
            name = line
            out[name] = ""
        else:
            out[name] += line + "\n"
    return out


def quiz(body):
    out = []
    for line in body.splitlines():
        if line.startswith("Q: "):
            out.append({"q": line[3:], "a": [], "why": ""})
        elif line.startswith(("- ", "* ")):
            if line[0] == "*":
                out[-1]["ok"] = len(out[-1]["a"])
            out[-1]["a"].append(line[2:])
        elif line.startswith("= "):
            out[-1]["why"] = line[2:]
    for q in out:
        assert len(q["a"]) == 3 and "ok" in q and q["why"], q
    return out


def code(head, body):
    lang, _, label = head.partition(" | ")
    return {"lang": lang, "label": label, "src": body}


def parse():
    courses, item = {}, None
    for path in sorted((ROOT / "content").glob("*.txt"), key=lambda p: (p.name[0] != "p", p.name)):
        for name, head, body in sections(path.read_text(encoding="utf-8")):
            if name == "course":
                course = courses[head] = {"id": head, **meta(body), "modules": []}
            elif name == "module":
                mid, level, title = head.split(" | ")
                course = courses[mid.split("-")[0]]
                module = {"id": mid, "level": level, "title": title, **meta(body), "lessons": [], "project": None}
                course["modules"].append(module)
            elif name == "lesson":
                item = {"id": head, **meta(body)}
                for key in ("video", "video2"):
                    if key in item:
                        item[key] = video(item[key])
                module["lessons"].append(item)
            elif name == "project":
                item = {"id": head + "-project", **meta(body)}
                module["project"] = item
            elif name in ("code", "code2"):
                item[name] = code(head, body)
            elif name in ("files", "tfiles"):
                item[name] = files(body)
            elif name == "quiz":
                item["quiz"] = quiz(body)
                rng = random.Random(item["id"])      # same order on every build
                for q in item["quiz"]:
                    right = q["a"][q["ok"]]
                    rng.shuffle(q["a"])
                    q["ok"] = q["a"].index(right)
            elif name in ("do", "steps", "done", "stretch"):
                item[name] = bullets(body)
            elif name == "lab":
                task, _, prompt = body.partition("\n---\n")
                item["lab"] = {"task": task, "prompt": prompt}
            elif name == "expecterror":
                item["expecterror"] = True
            else:
                item[name] = body
    return courses


if __name__ == "__main__":
    docs, claude = ROOT / "docs", ROOT / "site"
    shutil.copy(ROOT / "tools/harness.py", docs / "harness.txt")
    for cid, course in parse().items():
        modules = course.pop("modules")
        lines = ",\n".join(json.dumps(m, ensure_ascii=False) for m in modules)
        head = json.dumps(course, ensure_ascii=False)[:-1]
        text = f'{head}, "modules": [\n{lines}\n]}}\n'
        json.loads(text)
        (docs / f"{cid}.json").write_text(text, encoding="utf-8")
        print(cid, len(modules), "modules,", sum(len(m["lessons"]) for m in modules), "lessons")
    if claude.exists():                    # the copy that runs inside Claude shares everything but index.html and worker.js
        for name in ("app.js", "style.css", "py.json", "ai.json"):
            shutil.copy(docs / name, claude / name)
        shutil.copy(docs / "harness.txt", claude / "python/harness.txt")
