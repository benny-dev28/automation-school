// Runs learners' Python away from the page, so a loop that never ends can be stopped.
const CDN = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
importScripts(CDN + 'pyodide.js');

const realFetch = self.fetch.bind(self);
let got = 0, warm = false;
self.fetch = async (url, options) => {       // count the bytes, to show real progress the first time
  const res = await realFetch(url, options);
  if (warm || !res.ok || !res.body) return res;
  const count = new TransformStream({
    transform(chunk, out) { got += chunk.byteLength; postMessage({ type: 'progress', bytes: got }); out.enqueue(chunk); }
  });
  return new Response(res.body.pipeThrough(count), { status: 200, headers: { 'content-type': res.headers.get('content-type') || '' } });
};

const ready = (async () => {
  const [py, harness] = await Promise.all([loadPyodide({ indexURL: CDN }), realFetch('harness.txt').then(r => r.text())]);
  py.FS.writeFile('/home/pyodide/harness.py', harness);
  const run = py.runPython('import sys; sys.path.insert(0, "/home/pyodide"); import harness; harness.run_json');
  warm = true;
  postMessage({ type: 'ready' });
  return { py, run };
})();
ready.catch(e => postMessage({ type: 'failed', message: String(e?.message || e) }));

onmessage = async ({ data }) => {
  const { py, run } = await ready;
  // Fetch packages such as BeautifulSoup when the code imports them. If that fails, the import explains it.
  try { await py.loadPackagesFromImports(data.source, { messageCallback() {}, errorCallback() {} }); } catch {}
  postMessage({ type: 'started', id: data.id });
  const out = run(data.source, JSON.stringify(data.files || {}), data.stdin || '', data.check || '',
    text => postMessage({ type: 'out', id: data.id, text }));
  postMessage({ type: 'result', id: data.id, result: JSON.parse(out) });
};
