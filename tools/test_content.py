"""Every solution must pass its check, every starter must fail it, and all code must be valid Python."""
import random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build, harness

bad = 0
def fail(where, why):
    global bad
    bad += 1
    print("FAIL", where, "|", why)

n = dict(lessons=0, exercises=0, examples=0, projects=0, videos=set())
answers = [0, 0, 0]
for course in build.parse().values():
    for module in course["modules"]:
        assert module["project"], module["id"]
        p = module["project"]
        n["projects"] += 1
        for key in ("title", "time", "brief", "steps", "done", "stretch"):
            if not p.get(key): fail(p["id"], "missing " + key)
        if p.get("start") and course["id"] == "py" or "import" in p.get("start", ""):
            try: compile(p["start"], p["id"], "exec")
            except SyntaxError as e: fail(p["id"], e)
        for l in module["lessons"]:
            n["lessons"] += 1
            for key in ("title", "video", "goal", "notes", "quiz"):
                if not l.get(key): fail(l["id"], "missing " + key)
            if not any(k in l for k in ("try", "do", "lab")): fail(l["id"], "nothing to practise")
            for v in ("video", "video2"):
                if v in l: n["videos"].add(l[v]["id"])
            for q in l["quiz"]: answers[q["ok"]] += 1
            for key in ("code", "code2"):
                c = l.get(key)
                if c and c["lang"] == "python":
                    try: compile(c["src"], l["id"], "exec")
                    except SyntaxError as e: fail(l["id"], e)
                    if "on your computer" not in c["label"] and key == "code" and "requests" not in c["src"] and "pytest" not in c["src"]:
                        r = harness.run(c["src"], l.get("files"), l.get("stdin", ""))
                        n["examples"] += 1
                        if bool(r["error"]) != bool(l.get("expecterror")): fail(l["id"], f"example: {r['error']}")
            if "try" in l:
                n["exercises"] += 1
                args = l.get("tfiles"), l.get("tstdin", ""), l["check"]
                r = harness.run(l["sol"], *args)
                if not r["passed"]: fail(l["id"], f"solution: {r['error']} {r['message']}")
                r = harness.run(l["start"], *args)
                if r["passed"]: fail(l["id"], "the starter already passes")
                if "could not use" in r["message"]: print("note", l["id"], r["message"])
n["videos"] = len(n["videos"])
print(n, "quiz answer positions:", answers)
sys.exit(1 if bad else 0)
