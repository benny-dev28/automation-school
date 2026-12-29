# Runs a learner's code, captures what it prints, and marks it.
# The same file runs in the browser (Pyodide) and in tools/test_content.py.
import io, os, shutil, sys, traceback, json
from pathlib import Path

WORK = "/tmp/lesson" if sys.platform != "emscripten" else "/lesson"


class _Out(io.TextIOBase):
    def __init__(self, emit):
        self.parts, self.emit, self.size = [], emit, 0

    def writable(self):
        return True

    def write(self, text):
        self.size += len(text)
        if self.size > 200_000:
            raise RuntimeError("Your code printed too much text, so it was stopped. Is a loop running for ever?")
        self.parts.append(text)
        self.emit(text)
        return len(text)


def _tidy(error, source):
    """A traceback that only shows the learner's own lines."""
    if isinstance(error, SyntaxError) and error.filename == "your code":
        shown = (error.text or "").rstrip()
        return f"{type(error).__name__} on line {error.lineno}: {error.msg}\n    {shown.strip()}"
    lines = source.splitlines()
    out = []
    for frame in traceback.extract_tb(error.__traceback__):
        if frame.filename == "your code":
            text = lines[frame.lineno - 1].strip() if 0 < frame.lineno <= len(lines) else ""
            out.append(f"  line {frame.lineno}: {text}")
    head = "Error. Read the last line first.\n" + "\n".join(out[-6:]) + "\n" if out else ""
    return f"{head}{type(error).__name__}: {error}"


def run(source, files=None, stdin="", check="", emit=lambda text: None):
    os.chdir("/")
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    os.chdir(WORK)
    for name, text in (files or {}).items():
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    before = {str(p): p.read_bytes() for p in Path(".").rglob("*") if p.is_file()}

    answers = iter(stdin.splitlines())

    def ask(prompt=""):
        try:
            answer = next(answers)
        except StopIteration:
            raise EOFError("input() needs an answer. Type it in the box above the output, one answer per line.") from None
        print(f"{prompt}{answer}")
        return answer

    out = _Out(emit)
    ns = {"__name__": "__main__", "__file__": f"{WORK}/script.py", "input": ask}
    old = sys.stdout, sys.stderr, sys.argv
    sys.stdout = sys.stderr = out
    sys.argv = ["script.py"]
    result = {"error": None, "passed": None, "message": ""}
    try:
        exec(compile(source, "your code", "exec"), ns)
    except SystemExit as stop:
        if stop.code not in (None, 0):
            print(stop.code)
    except KeyboardInterrupt:
        result["error"] = "Stopped."
    except BaseException as error:
        result["error"] = _tidy(error, source)
    if check:
        printed = "".join(out.parts)
        env = {
            "ns": ns, "source": source, "output": printed, "stdin": stdin,
            "exists": lambda name: Path(name).exists(),
            "read": lambda name: Path(name).read_text(encoding="utf-8"),
            "listing": lambda name: sorted(p.name for p in Path(name).iterdir()),
        }
        if result["error"]:
            result["passed"], result["message"] = False, "Fix the error first, then check again."
        else:
            sys.stdout = sys.stderr = io.StringIO()
            try:
                exec(compile(check, "check", "exec"), env)
                result["passed"] = True
            except AssertionError as error:
                result["passed"], result["message"] = False, str(error)
            except Exception as error:
                result["passed"] = False
                result["message"] = f"The check could not use your answer ({type(error).__name__}: {error}). Look at the task again."
    sys.stdout, sys.stderr, sys.argv = old
    os.chdir(WORK)
    made = []
    for p in sorted(Path(".").rglob("*")):
        if p.is_file() and before.get(str(p)) != p.read_bytes():
            made.append([str(p), p.read_text(encoding="utf-8", errors="replace")[:4000]])
    gone = sorted(name for name in before if not Path(name).exists())
    result["files"], result["gone"] = made[:12], gone
    return result


def run_json(source, files, stdin, check, emit):
    return json.dumps(run(source, json.loads(files), stdin, check, emit))
