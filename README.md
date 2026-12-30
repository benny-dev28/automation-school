# Automation School has moved

The school is now at https://aiautomationschool.github.io, and its code is in https://github.com/aiautomationschool/aiautomationschool.github.io. This old copy only sends people there. Make changes in the new repository.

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

- Everyone signs in with Google before they see the lessons, so the teacher knows who is learning. This is for knowing your students, not for secrecy: the lesson files in this repository are public.
- Progress is stored in Firebase, in `learners/<user>/progress`. The rules in `firestore.rules` let each person open only their own, and let teachers read everyone's. After changing that file, publish it in the Firebase console under **Firestore Database > Rules**.
- To make someone a teacher, add a document to the `teachers` collection in the Firebase console, with that person's user ID (from **Authentication > Users**) as the document ID. Teachers get a Students page.
- A learner who finishes every lesson and project of a course can ask for a certificate. A teacher looks at the work on the Students page and approves it, or sends it back with a note. Anyone can check a certificate's number at `#verify`.
- The Firebase settings in `docs/account.js` are public by design. The rules protect the data, not the key.
- `docs/firebase.js` is a small build of the Firebase library. To update it: `cd tools/firebase && npm install && npm run build`.
