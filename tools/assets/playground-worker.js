"use strict";

const PYODIDE_VERSION = "314.0.8";
const PYODIDE_INDEX = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const PYODIDE_URL = PYODIDE_INDEX + "pyodide.mjs";

const BOOTSTRAP_PY = `
import contextlib
import io
import os
import sys
import traceback

import termtint
from termtint.ansi import ansi_to_html


def _tt_run(source):
    os.environ["FORCE_COLOR"] = "1"
    os.environ["COLORTERM"] = "truecolor"
    for key in ("NO_COLOR", "CLICOLOR", "CLICOLOR_FORCE", "TERM"):
        os.environ.pop(key, None)
    termtint.reset_color_state()
    termtint.reset_theme()

    out_buf = io.StringIO()
    err_buf = io.StringIO()
    ok = True
    try:
        code_obj = compile(source, "demo.py", "exec")
        ns = {"__name__": "__main__"}
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            exec(code_obj, ns)
    except BaseException:
        ok = False
        err_buf.write(traceback.format_exc())

    return [ok, ansi_to_html(out_buf.getvalue()), ansi_to_html(err_buf.getvalue())]
`;

let pyodide = null;
let ready = false;

async function ensureReady(id, wheelUrl) {
  if (ready) {
    return;
  }
  self.postMessage({ type: "status", id, phase: "loading" });
  const { loadPyodide } = await import(PYODIDE_URL);
  pyodide = await loadPyodide({ indexURL: PYODIDE_INDEX });
  await pyodide.loadPackage("micropip");
  pyodide.globals.set("_tt_wheel_url", wheelUrl);
  await pyodide.runPythonAsync(`
import os
import micropip

os.environ["FORCE_COLOR"] = "1"
os.environ["COLORTERM"] = "truecolor"
await micropip.install(_tt_wheel_url, deps=False)
`);
  await pyodide.runPythonAsync(BOOTSTRAP_PY);
  ready = true;
}

self.addEventListener("message", async (event) => {
  const msg = event.data;
  if (!msg || msg.type !== "run") {
    return;
  }
  const { id, code, wheelUrl } = msg;
  try {
    await ensureReady(id, wheelUrl);
  } catch (err) {
    const detail = err && err.message ? err.message : String(err);
    self.postMessage({ type: "init_error", id, message: detail });
    return;
  }

  self.postMessage({ type: "status", id, phase: "running" });
  const t0 = performance.now();
  try {
    pyodide.globals.set("_tt_source", code);
    const resultProxy = pyodide.runPython("_tt_run(_tt_source)");
    const result = resultProxy.toJs();
    resultProxy.destroy();
    const elapsedMs = Math.round(performance.now() - t0);
    self.postMessage({
      type: "result",
      id,
      ok: Boolean(result[0]),
      html: String(result[1] || ""),
      stderrHtml: String(result[2] || ""),
      elapsedMs,
    });
  } catch (err) {
    const elapsedMs = Math.round(performance.now() - t0);
    const detail = err && err.message ? err.message : String(err);
    self.postMessage({
      type: "runtime_error",
      id,
      message: detail,
      elapsedMs,
    });
  }
});
