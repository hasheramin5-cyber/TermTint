"use strict";

(() => {
  const WORKER_PATH = "assets/playground-worker.js";
  const RUNTIME_SIZE_MB = "6.6";

  function makeButton(label, className) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = className;
    btn.textContent = label;
    return btn;
  }

  function initPlayground(container, index) {
    const version = container.getAttribute("data-version") || "";
    const wheelRel = container.getAttribute("data-wheel") || "";
    const wheelUrl = wheelRel ? new URL(wheelRel, window.location.href).href : "";
    const staticNodes = Array.from(
      container.querySelectorAll(".pg-static-example")
    );
    if (staticNodes.length === 0) {
      return;
    }

    const examples = staticNodes.map((node) => {
      const codeEl = node.querySelector(".pg-code");
      const outEl = node.querySelector(".pg-output");
      return {
        id: node.getAttribute("data-id") || "",
        label: node.getAttribute("data-label") || "Example",
        code: codeEl ? codeEl.textContent : "",
        outputHtml: outEl ? outEl.innerHTML : "",
      };
    });

    const staticList = container.querySelector(".pg-static-list");
    if (staticList) {
      staticList.hidden = true;
    }

    const app = document.createElement("div");
    app.className = "pg-app";

    let activeIdx = 0;
    const selectorButtons = [];
    if (examples.length > 1) {
      const selector = document.createElement("div");
      selector.className = "pg-examples";
      selector.setAttribute("role", "group");
      selector.setAttribute("aria-label", "Examples");
      examples.forEach((ex, idx) => {
        const btn = makeButton(ex.label, "pg-btn pg-tab");
        btn.setAttribute("aria-pressed", idx === 0 ? "true" : "false");
        btn.addEventListener("click", () => selectExample(idx));
        selectorButtons.push(btn);
        selector.appendChild(btn);
      });
      app.appendChild(selector);
    }

    const editorId = `pg-editor-${index}`;
    const label = document.createElement("label");
    label.htmlFor = editorId;
    label.className = "pg-label";
    label.textContent =
      "Python code (Tab inserts 4 spaces, Shift+Tab or Esc leaves, Ctrl/Cmd+Enter runs)";
    app.appendChild(label);

    const textarea = document.createElement("textarea");
    textarea.id = editorId;
    textarea.className = "pg-editor";
    textarea.spellcheck = false;
    textarea.setAttribute("autocapitalize", "off");
    textarea.setAttribute("autocomplete", "off");
    textarea.value = examples[0].code;
    textarea.rows = Math.max(6, Math.min(18, examples[0].code.split("\n").length + 1));
    app.appendChild(textarea);

    const controls = document.createElement("div");
    controls.className = "pg-controls";
    const runBtn = makeButton("Run", "pg-btn pg-primary");
    const stopBtn = makeButton("Stop", "pg-btn");
    stopBtn.disabled = true;
    const resetBtn = makeButton("Reset", "pg-btn");
    const copyBtn = makeButton("Copy", "pg-btn");
    controls.append(runBtn, stopBtn, resetBtn, copyBtn);
    app.appendChild(controls);

    const status = document.createElement("div");
    status.className = "pg-status";
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    status.textContent = "Ready (showing pre-rendered output).";
    app.appendChild(status);

    const terminal = document.createElement("pre");
    terminal.className = "terminal pg-terminal";
    terminal.setAttribute("aria-live", "polite");
    const promptLine = document.createElement("span");
    promptLine.className = "pg-prompt";
    promptLine.textContent = "$ python demo.py\n";
    const outputSpan = document.createElement("span");
    outputSpan.className = "pg-out";
    outputSpan.innerHTML = examples[0].outputHtml;
    const errSpan = document.createElement("span");
    errSpan.className = "pg-err";
    terminal.append(promptLine, outputSpan, errSpan);
    app.appendChild(terminal);

    container.appendChild(app);

    let worker = null;
    let running = false;
    let runId = 0;
    let liveUnavailable = false;
    let tabInsertsSpaces = true;

    function setStatus(text) {
      status.textContent = text;
    }

    function setRunning(state) {
      running = state;
      runBtn.disabled = state || liveUnavailable;
      stopBtn.disabled = !state;
    }

    function showPreRendered(idx) {
      outputSpan.innerHTML = examples[idx].outputHtml;
      errSpan.textContent = "";
    }

    function terminateWorker() {
      if (worker) {
        worker.terminate();
        worker = null;
      }
    }

    function markUnavailable() {
      terminateWorker();
      liveUnavailable = true;
      setRunning(false);
      showPreRendered(activeIdx);
      setStatus(
        `Live run unavailable; showing the pre-rendered output from termtint ${version}`
      );
    }

    function selectExample(idx) {
      if (running) {
        runId += 1;
        terminateWorker();
        setRunning(false);
      }
      activeIdx = idx;
      selectorButtons.forEach((btn, i) => {
        btn.setAttribute("aria-pressed", i === idx ? "true" : "false");
      });
      textarea.value = examples[idx].code;
      textarea.rows = Math.max(
        6,
        Math.min(18, examples[idx].code.split("\n").length + 1)
      );
      showPreRendered(idx);
      if (!liveUnavailable) {
        setStatus("Ready (showing pre-rendered output).");
      }
    }

    function ensureWorker() {
      if (worker) {
        return worker;
      }
      const w = new Worker(WORKER_PATH, { type: "module" });
      w.addEventListener("message", (event) => {
        const msg = event.data;
        if (!msg || msg.id !== runId) {
          return;
        }
        if (msg.type === "status") {
          if (msg.phase === "loading") {
            setStatus(
              `Loading Python runtime (first run only, about ${RUNTIME_SIZE_MB} MB)`
            );
          } else if (msg.phase === "running") {
            setStatus("Running");
          }
          return;
        }
        if (msg.type === "init_error") {
          markUnavailable();
          return;
        }
        if (msg.type === "runtime_error") {
          setRunning(false);
          outputSpan.textContent = "";
          errSpan.textContent = msg.message || "Runtime error.";
          setStatus(`Error in ${msg.elapsedMs} ms`);
          return;
        }
        if (msg.type === "result") {
          setRunning(false);
          outputSpan.innerHTML = msg.html || "";
          errSpan.innerHTML = msg.stderrHtml || "";
          if (msg.ok) {
            setStatus(`Done in ${msg.elapsedMs} ms`);
          } else {
            setStatus(`Exited with error in ${msg.elapsedMs} ms`);
          }
        }
      });
      w.addEventListener("error", () => {
        markUnavailable();
      });
      worker = w;
      return w;
    }

    function runCode() {
      if (running || liveUnavailable) {
        return;
      }
      if (typeof Worker === "undefined" || !wheelUrl) {
        markUnavailable();
        return;
      }
      runId += 1;
      setRunning(true);
      errSpan.textContent = "";
      try {
        const w = ensureWorker();
        w.postMessage({
          type: "run",
          id: runId,
          code: textarea.value,
          wheelUrl,
        });
      } catch (_err) {
        markUnavailable();
      }
    }

    runBtn.addEventListener("click", runCode);

    stopBtn.addEventListener("click", () => {
      if (!running) {
        return;
      }
      runId += 1;
      terminateWorker();
      setRunning(false);
      setStatus("Stopped");
    });

    resetBtn.addEventListener("click", () => {
      if (running) {
        runId += 1;
        terminateWorker();
        setRunning(false);
      }
      textarea.value = examples[activeIdx].code;
      showPreRendered(activeIdx);
      if (!liveUnavailable) {
        setStatus("Ready (showing pre-rendered output).");
      }
    });

    copyBtn.addEventListener("click", async () => {
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(textarea.value);
        } else {
          textarea.select();
          if (!document.execCommand("copy")) {
            throw new Error("execCommand copy returned false");
          }
        }
        const prev = status.textContent;
        setStatus("Copied code to clipboard.");
        window.setTimeout(() => {
          if (status.textContent === "Copied code to clipboard.") {
            setStatus(prev);
          }
        }, 1500);
      } catch (_err) {
        setStatus("Copy failed; select the code and copy manually.");
      }
    });

    textarea.addEventListener("focus", () => {
      tabInsertsSpaces = true;
    });

    textarea.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        tabInsertsSpaces = false;
        setStatus("Tab now moves focus (focus editor again to indent).");
      } else if (event.key === "Tab" && !event.shiftKey && tabInsertsSpaces) {
        event.preventDefault();
        const start = textarea.selectionStart;
        const end = textarea.selectionEnd;
        const val = textarea.value;
        textarea.value = val.slice(0, start) + "    " + val.slice(end);
        textarea.selectionStart = textarea.selectionEnd = start + 4;
      } else if (
        event.key === "Enter" &&
        (event.ctrlKey || event.metaKey) &&
        !event.isComposing
      ) {
        event.preventDefault();
        runCode();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    const nodes = document.querySelectorAll("[data-playground]");
    nodes.forEach((node, idx) => initPlayground(node, idx));
  });
})();
