# Automation School

Two courses for complete beginners, on one website: **Python for automation** (40 lessons, 10 projects) and **AI automation** (38 lessons, 9 projects, with a module on freelancing). Every lesson has a video, short notes, practice and a quiz. Python exercises run and are checked in the browser.

## Change a lesson

The lessons are plain text files in `content/`. After an edit, run:

```bash
python tools/build.py          # rebuilds docs/py.json and docs/ai.json
python tools/test_content.py   # every solution must pass its own check
python tools/check_videos.py   # asks YouTube if every video exists and may play here
```

To swap a video, change the `video:` line of a lesson. It holds the YouTube id, the title and the channel. `test_content.py` also needs `pip install beautifulsoup4`.

## Try it on your computer

```bash
python -m http.server 8000 --directory docs
```

Then open http://localhost:8000. Opening `index.html` directly does not work, because browsers block the lesson files and YouTube refuses to play.

## Put it online

In the repository's settings, open **Pages**, choose **Deploy from a branch**, then the `main` branch and the `/docs` folder.

## Good to know

Progress is kept in the visitor's own browser. Nothing is sent to a server.
