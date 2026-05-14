from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import uuid
from pathlib import Path
from urllib.parse import urlparse


APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "safetyalias_data.json"
HOST = "127.0.0.1"
PORT = 8765


DEFAULT_DATA = {
    "settings": {
        "enforce_unique_aliases": True,
        "match_whole_tokens": True,
        "theme": "light",
    },
    "mappings": [],
    "requests": [],
}


HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SafetyAlias</title>
  <style>
    :root {
      --bg: #f5f7f8;
      --ink: #182026;
      --muted: #5f6b73;
      --line: #d8e0e5;
      --panel: #ffffff;
      --accent: #197278;
      --accent-2: #c44536;
      --soft: #e9f3f2;
      --warn: #7a4c00;
      --warn-bg: #fff4d8;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    body.dark {
      --bg: #141719;
      --ink: #f1f5f6;
      --muted: #a9b5bb;
      --line: #334047;
      --panel: #1d2327;
      --accent: #45b4ac;
      --accent-2: #ff8b7d;
      --soft: #173b3d;
      --warn: #ffd27a;
      --warn-bg: #3a2d11;
    }

    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      min-height: 100vh;
    }

    header {
      background: var(--panel);
      border-bottom: 1px solid var(--line);
      padding: 18px clamp(16px, 4vw, 40px);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }

    h1 {
      margin: 0;
      font-size: 26px;
      line-height: 1.1;
      font-weight: 760;
    }

    .subtitle {
      margin-top: 4px;
      color: var(--muted);
      font-size: 14px;
    }

    main {
      width: min(1180px, 100%);
      margin: 0 auto;
      padding: 22px clamp(14px, 3vw, 28px) 34px;
    }

    .toolbar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }

    .tabs {
      display: inline-flex;
      border: 1px solid var(--line);
      background: var(--panel);
      border-radius: 8px;
      padding: 4px;
      gap: 4px;
    }

    .tab {
      border: 0;
      background: transparent;
      color: var(--muted);
      font: inherit;
      font-weight: 650;
      padding: 9px 12px;
      border-radius: 6px;
      cursor: pointer;
      min-width: 112px;
    }

    .tab.active {
      background: var(--accent);
      color: #fff;
    }

    .settings {
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
      color: var(--muted);
      font-size: 14px;
    }

    .theme-toggle {
      width: 40px;
      min-width: 40px;
      height: 40px;
      border-radius: 50%;
      padding: 0;
      display: inline-grid;
      place-items: center;
      background: var(--panel);
      color: var(--ink);
      border-color: var(--line);
      font-size: 18px;
      line-height: 1;
    }

    label.inline {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      white-space: nowrap;
    }

    input[type="checkbox"] {
      width: 17px;
      height: 17px;
      accent-color: var(--accent);
    }

    section {
      display: none;
    }

    section.active {
      display: block;
    }

    .band {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
      margin-bottom: 16px;
    }

    .form-grid {
      display: grid;
      grid-template-columns: 150px minmax(180px, 1fr) minmax(180px, 1fr) auto auto;
      gap: 10px;
      align-items: end;
    }

    .request-grid {
      display: grid;
      grid-template-columns: minmax(180px, 280px) minmax(260px, 1fr) auto;
      gap: 10px;
      align-items: end;
    }

    .field {
      display: grid;
      gap: 6px;
    }

    label {
      font-size: 13px;
      color: var(--muted);
      font-weight: 680;
    }

    input, select, textarea {
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 7px;
      background: #fff;
      color: var(--ink);
      font: inherit;
      font-size: 14px;
      padding: 10px 11px;
    }

    body.dark input, body.dark select, body.dark textarea {
      background: #111619;
      color: var(--ink);
    }

    textarea {
      min-height: 360px;
      resize: vertical;
      font-family: "Cascadia Code", Consolas, ui-monospace, monospace;
      line-height: 1.45;
    }

    textarea.compact {
      min-height: 140px;
    }

    button {
      border: 1px solid transparent;
      background: var(--accent);
      color: #fff;
      font: inherit;
      font-weight: 720;
      border-radius: 7px;
      padding: 10px 13px;
      cursor: pointer;
      min-height: 40px;
    }

    button.secondary {
      background: var(--panel);
      color: var(--accent);
      border-color: var(--line);
    }

    button.danger {
      background: var(--panel);
      color: var(--accent-2);
      border-color: #f0cac5;
    }

    button:disabled {
      opacity: .55;
      cursor: not-allowed;
    }

    .split {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      gap: 14px;
    }

    .actions {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
      margin-top: 10px;
    }

    .status {
      color: var(--muted);
      font-size: 14px;
      min-height: 20px;
    }

    .status.warn {
      color: var(--warn);
      background: var(--warn-bg);
      border: 1px solid #f2d489;
      border-radius: 7px;
      padding: 8px 10px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
      display: table;
    }

    th, td {
      text-align: left;
      border-bottom: 1px solid var(--line);
      padding: 10px;
      vertical-align: top;
      font-size: 14px;
    }

    th {
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: .04em;
      background: #f9fbfb;
    }

    body.dark th {
      background: #171d20;
    }

    tr:last-child td { border-bottom: 0; }
    code {
      font-family: "Cascadia Code", Consolas, ui-monospace, monospace;
      font-size: 13px;
      overflow-wrap: anywhere;
    }

    .pill {
      display: inline-block;
      padding: 3px 7px;
      border-radius: 999px;
      background: var(--soft);
      color: var(--accent);
      font-size: 12px;
      font-weight: 760;
    }

    .empty {
      border: 1px dashed var(--line);
      border-radius: 8px;
      padding: 24px;
      color: var(--muted);
      text-align: center;
      background: #fff;
    }

    body.dark .empty {
      background: var(--panel);
    }

    .row-actions {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }

    .candidate-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
      gap: 10px;
      margin-top: 12px;
    }

    .candidate {
      border: 1px solid var(--line);
      background: var(--panel);
      border-radius: 8px;
      padding: 10px;
      display: grid;
      gap: 8px;
    }

    .candidate code {
      min-height: 22px;
    }

    @media (max-width: 760px) {
      .form-grid, .split {
        grid-template-columns: 1fr;
      }
      .request-grid {
        grid-template-columns: 1fr;
      }
      .tab {
        min-width: 0;
      }
      table, thead, tbody, th, td, tr {
        display: block;
      }
      thead {
        display: none;
      }
      tr {
        border-bottom: 1px solid var(--line);
      }
      td {
        border-bottom: 0;
        padding: 8px 10px;
      }
      td::before {
        content: attr(data-label);
        display: block;
        color: var(--muted);
        font-size: 12px;
        font-weight: 760;
        margin-bottom: 3px;
      }
    }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>SafetyAlias</h1>
      <div class="subtitle">Local Alias Mapping for Safer AI Prompts</div>
    </div>
    <div class="settings">
      <label class="inline"><input id="uniqueAliases" type="checkbox" /> Enforce unique aliases</label>
      <label class="inline"><input id="wholeTokens" type="checkbox" /> Match whole tokens</label>
      <button id="themeToggle" class="theme-toggle" type="button" aria-label="Toggle dark mode" title="Toggle dark mode">☾</button>
    </div>
  </header>

  <main>
    <div class="toolbar">
      <nav class="tabs" aria-label="SafetyAlias sections">
        <button class="tab active" data-tab="mappings">Mappings</button>
        <button class="tab" data-tab="requests">Requests</button>
        <button class="tab" data-tab="prepare">Prepare for AI</button>
        <button class="tab" data-tab="restore">Restore Output</button>
      </nav>
      <div id="saveStatus" class="status"></div>
    </div>

    <section id="mappings" class="active">
      <div class="band">
        <form id="mappingForm" class="form-grid">
          <div class="field">
            <label for="mapType">Type</label>
            <select id="mapType">
              <option value="database">Database</option>
              <option value="schema">Schema</option>
              <option value="table">Table</option>
              <option value="column">Column</option>
              <option value="string">String</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div class="field">
            <label for="realValue">Real value</label>
            <input id="realValue" autocomplete="off" placeholder="customer_billing_prod" />
          </div>
          <div class="field">
            <label for="aliasValue">Alias</label>
            <input id="aliasValue" autocomplete="off" placeholder="db_alpha" />
          </div>
          <label class="inline"><input id="autoAlias" type="checkbox" /> Auto-generate alias</label>
          <button type="submit">Add Mapping</button>
        </form>
      </div>

      <div id="mappingList"></div>
      <div class="band">
        <div class="field">
          <label for="schemaImportInput">Bulk import names</label>
          <textarea id="schemaImportInput" class="compact" spellcheck="false" placeholder="Paste one name per line, or CSV rows like: column,customer_id"></textarea>
        </div>
        <div class="actions">
          <select id="schemaImportType" aria-label="Import type">
            <option value="column">Column</option>
            <option value="table">Table</option>
            <option value="database">Database</option>
            <option value="schema">Schema</option>
            <option value="string">String</option>
            <option value="other">Other</option>
          </select>
          <button id="importSchemaButton">Import With Auto Aliases</button>
          <div id="importStatus" class="status"></div>
        </div>
      </div>
    </section>

    <section id="requests">
      <div class="band">
        <form id="requestForm" class="request-grid">
          <div class="field">
            <label for="requestName">Request name</label>
            <input id="requestName" autocomplete="off" placeholder="Join customers to orders" />
          </div>
          <div class="field">
            <label for="requestBody">Prompt template</label>
            <textarea id="requestBody" class="compact" spellcheck="false" placeholder="Write a SQL query that joins customer_billing_prod.users to orders on user_id."></textarea>
          </div>
          <button type="submit">Save Request</button>
        </form>
      </div>
      <div id="requestList"></div>
    </section>

    <section id="prepare">
      <div class="band">
        <div class="actions">
          <select id="savedRequestSelect" aria-label="Saved request">
            <option value="">Load saved request...</option>
          </select>
          <button id="loadRequestButton" class="secondary">Load Request</button>
          <button id="detectButton" class="secondary">Detect Values</button>
          <button id="addDetectedButton" class="secondary" disabled>Create Aliases</button>
          <button id="aliasClipboardButton" class="secondary">Alias Clipboard</button>
          <div id="detectStatus" class="status"></div>
        </div>
      </div>
      <div class="split">
        <div class="field">
          <label for="prepareInput">Sensitive prompt or SQL</label>
          <textarea id="prepareInput" spellcheck="false"></textarea>
        </div>
        <div class="field">
          <label for="prepareOutput">AI-safe version</label>
          <textarea id="prepareOutput" spellcheck="false" readonly></textarea>
        </div>
      </div>
      <div class="actions">
        <button id="aliasButton">Convert to Aliases</button>
        <button class="secondary" data-copy="prepareOutput">Copy Output</button>
        <div id="prepareStatus" class="status"></div>
      </div>
      <div id="candidateList"></div>
    </section>

    <section id="restore">
      <div class="split">
        <div class="field">
          <label for="restoreInput">AI output with aliases</label>
          <textarea id="restoreInput" spellcheck="false"></textarea>
        </div>
        <div class="field">
          <label for="restoreOutput">Restored local version</label>
          <textarea id="restoreOutput" spellcheck="false" readonly></textarea>
        </div>
      </div>
      <div class="actions">
        <button id="restoreButton">Restore Real Values</button>
        <button class="secondary" data-copy="restoreOutput">Copy Output</button>
        <button id="restoreClipboardButton" class="secondary">Restore Clipboard</button>
        <div id="restoreStatus" class="status"></div>
      </div>
    </section>
  </main>

  <script>
    const state = { settings: {}, mappings: [], requests: [], candidates: [], matches: [] };
    const typeOptions = ["database", "schema", "table", "column", "string", "other"];
    const $ = (id) => document.getElementById(id);

    async function api(path, options = {}) {
      const response = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
      });
      const body = await response.json();
      if (!response.ok) throw new Error(body.error || "Request failed");
      return body;
    }

    function setStatus(target, message, warning = false) {
      const el = $(target);
      el.textContent = message || "";
      el.classList.toggle("warn", Boolean(warning && message));
    }

    async function loadData() {
      const data = await api("/api/data");
      state.settings = data.settings;
      state.mappings = data.mappings;
      state.requests = data.requests || [];
      $("uniqueAliases").checked = Boolean(state.settings.enforce_unique_aliases);
      $("wholeTokens").checked = Boolean(state.settings.match_whole_tokens);
      applyTheme(state.settings.theme || "light");
      renderMappings();
      renderRequests();
      renderRequestSelect();
    }

    async function saveSettings() {
      state.settings.enforce_unique_aliases = $("uniqueAliases").checked;
      state.settings.match_whole_tokens = $("wholeTokens").checked;
      state.settings.theme = document.body.classList.contains("dark") ? "dark" : "light";
      await api("/api/settings", {
        method: "PUT",
        body: JSON.stringify(state.settings),
      });
      setStatus("saveStatus", "Settings saved.");
      setTimeout(() => setStatus("saveStatus", ""), 1500);
    }

    function renderMappings() {
      const container = $("mappingList");
      if (!state.mappings.length) {
        container.innerHTML = '<div class="empty">No aliases yet. Add your first mapping above.</div>';
        return;
      }

      const rows = state.mappings.map((item) => `
        <tr data-row="${item.id}">
          <td data-label="Type" data-view><span class="pill">${escapeHtml(item.type)}</span></td>
          <td data-label="Real" data-view><code>${escapeHtml(item.real)}</code></td>
          <td data-label="Alias" data-view><code>${escapeHtml(item.alias)}</code></td>
          <td data-label="Actions" data-view>
            <div class="row-actions">
              <button class="secondary" data-edit="${item.id}">Edit</button>
              <button class="danger" data-delete="${item.id}">Delete</button>
            </div>
          </td>
          <td data-label="Type" data-editing hidden>
            <select data-edit-type="${item.id}">
              ${typeOptions.map((type) => `<option value="${type}" ${type === item.type ? "selected" : ""}>${titleCase(type)}</option>`).join("")}
            </select>
          </td>
          <td data-label="Real" data-editing hidden><input data-edit-real="${item.id}" value="${escapeHtml(item.real)}" /></td>
          <td data-label="Alias" data-editing hidden><input data-edit-alias="${item.id}" value="${escapeHtml(item.alias)}" /></td>
          <td data-label="Actions" data-editing hidden>
            <div class="row-actions">
              <button data-save="${item.id}">Save</button>
              <button class="secondary" data-cancel="${item.id}">Cancel</button>
            </div>
          </td>
        </tr>
      `).join("");

      container.innerHTML = `
        <table>
          <thead>
            <tr><th>Type</th><th>Real Value</th><th>Alias</th><th>Actions</th></tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      `;

      container.querySelectorAll("[data-delete]").forEach((button) => {
        button.addEventListener("click", async () => {
          await api(`/api/mappings/${button.dataset.delete}`, { method: "DELETE" });
          await loadData();
        });
      });

      container.querySelectorAll("[data-edit]").forEach((button) => {
        button.addEventListener("click", () => setEditing(button.dataset.edit, true));
      });
      container.querySelectorAll("[data-cancel]").forEach((button) => {
        button.addEventListener("click", () => setEditing(button.dataset.cancel, false));
      });
      container.querySelectorAll("[data-save]").forEach((button) => {
        button.addEventListener("click", async () => saveMappingEdit(button.dataset.save));
      });
    }

    function renderRequests() {
      const container = $("requestList");
      if (!state.requests.length) {
        container.innerHTML = '<div class="empty">No saved requests yet. Save a prompt template above.</div>';
        return;
      }

      const rows = state.requests.map((item) => `
        <tr data-request-row="${item.id}">
          <td data-request-view><code>${escapeHtml(item.name)}</code></td>
          <td data-request-view><code>${escapeHtml(item.body)}</code></td>
          <td data-request-view>
            <div class="row-actions">
              <button class="secondary" data-use-request="${item.id}">Use</button>
              <button class="secondary" data-edit-request="${item.id}">Edit</button>
              <button class="danger" data-delete-request="${item.id}">Delete</button>
            </div>
          </td>
          <td data-request-editing hidden><input data-request-name="${item.id}" value="${escapeHtml(item.name)}" /></td>
          <td data-request-editing hidden><textarea class="compact" data-request-body="${item.id}" spellcheck="false">${escapeHtml(item.body)}</textarea></td>
          <td data-request-editing hidden>
            <div class="row-actions">
              <button data-save-request="${item.id}">Save</button>
              <button class="secondary" data-cancel-request="${item.id}">Cancel</button>
            </div>
          </td>
        </tr>
      `).join("");

      container.innerHTML = `
        <table>
          <thead>
            <tr><th>Name</th><th>Template</th><th>Actions</th></tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      `;

      container.querySelectorAll("[data-use-request]").forEach((button) => {
        button.addEventListener("click", () => useRequest(button.dataset.useRequest));
      });
      container.querySelectorAll("[data-edit-request]").forEach((button) => {
        button.addEventListener("click", () => setRequestEditing(button.dataset.editRequest, true));
      });
      container.querySelectorAll("[data-cancel-request]").forEach((button) => {
        button.addEventListener("click", () => setRequestEditing(button.dataset.cancelRequest, false));
      });
      container.querySelectorAll("[data-save-request]").forEach((button) => {
        button.addEventListener("click", () => saveRequestEdit(button.dataset.saveRequest));
      });
      container.querySelectorAll("[data-delete-request]").forEach((button) => {
        button.addEventListener("click", async () => {
          await api(`/api/requests/${button.dataset.deleteRequest}`, { method: "DELETE" });
          await loadData();
        });
      });
    }

    function renderRequestSelect() {
      const options = ['<option value="">Load saved request...</option>'].concat(
        state.requests.map((item) => `<option value="${item.id}">${escapeHtml(item.name)}</option>`)
      );
      $("savedRequestSelect").innerHTML = options.join("");
    }

    function useRequest(id) {
      const request = state.requests.find((item) => item.id === id);
      if (!request) return;
      $("prepareInput").value = request.body;
      document.querySelector('[data-tab="prepare"]').click();
    }

    function setRequestEditing(id, editing) {
      const row = document.querySelector(`[data-request-row="${id}"]`);
      row.querySelectorAll("[data-request-view]").forEach((cell) => cell.hidden = editing);
      row.querySelectorAll("[data-request-editing]").forEach((cell) => cell.hidden = !editing);
    }

    async function saveRequestEdit(id) {
      try {
        await api(`/api/requests/${id}`, {
          method: "PUT",
          body: JSON.stringify({
            name: document.querySelector(`[data-request-name="${id}"]`).value,
            body: document.querySelector(`[data-request-body="${id}"]`).value,
          }),
        });
        setStatus("saveStatus", "Request updated.");
        await loadData();
      } catch (error) {
        setStatus("saveStatus", error.message, true);
      }
    }

    function renderCandidates() {
      const container = $("candidateList");
      const candidateMarkup = state.candidates.length
        ? `
          <div class="candidate-grid">
            ${state.candidates.map((item, index) => `
            <label class="candidate">
              <span class="inline"><input type="checkbox" data-candidate-enabled="${index}" checked /> Select</span>
              <code>${escapeHtml(item.real)}</code>
              <select data-candidate-type="${index}">
                ${typeOptions.map((type) => `<option value="${type}" ${type === item.type ? "selected" : ""}>${titleCase(type)}</option>`).join("")}
              </select>
              <input data-candidate-alias="${index}" value="${escapeHtml(item.alias || "")}" placeholder="Alias" />
            </label>
            `).join("")}
          </div>
        `
        : "";
      const matchMarkup = state.matches.length
        ? `
          <table>
            <thead>
              <tr><th>Already Mapped</th><th>Alias</th><th>Type</th></tr>
            </thead>
            <tbody>
              ${state.matches.map((item) => `
                <tr>
                  <td data-label="Already Mapped"><code>${escapeHtml(item.real)}</code></td>
                  <td data-label="Alias"><code>${escapeHtml(item.alias)}</code></td>
                  <td data-label="Type"><span class="pill">${escapeHtml(item.type)}</span></td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        `
        : "";

      container.innerHTML = candidateMarkup + matchMarkup;
      $("addDetectedButton").disabled = state.candidates.length === 0;
    }

    function titleCase(value) {
      return value.charAt(0).toUpperCase() + value.slice(1);
    }

    function setEditing(id, editing) {
      const row = document.querySelector(`[data-row="${id}"]`);
      row.querySelectorAll("[data-view]").forEach((cell) => cell.hidden = editing);
      row.querySelectorAll("[data-editing]").forEach((cell) => cell.hidden = !editing);
    }

    async function saveMappingEdit(id) {
      try {
        await api(`/api/mappings/${id}`, {
          method: "PUT",
          body: JSON.stringify({
            type: document.querySelector(`[data-edit-type="${id}"]`).value,
            real: document.querySelector(`[data-edit-real="${id}"]`).value,
            alias: document.querySelector(`[data-edit-alias="${id}"]`).value,
          }),
        });
        setStatus("saveStatus", "Mapping updated.");
        await loadData();
      } catch (error) {
        setStatus("saveStatus", error.message, true);
      }
    }

    function escapeHtml(value) {
      return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
    }

    async function convert(direction, inputId, outputId, statusId) {
      const result = await api("/api/convert", {
        method: "POST",
        body: JSON.stringify({
          direction,
          text: $(inputId).value,
        }),
      });
      $(outputId).value = result.text;
      const message = result.warnings.length
        ? `${result.replacements} replacements. ${result.warnings.join(" ")}`
        : `${result.replacements} replacements.`;
      setStatus(statusId, message, result.warnings.length > 0);
    }

    document.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
        document.querySelectorAll("section").forEach((item) => item.classList.remove("active"));
        tab.classList.add("active");
        $(tab.dataset.tab).classList.add("active");
      });
    });

    $("mappingForm").addEventListener("submit", async (event) => {
      event.preventDefault();
      try {
        await api("/api/mappings", {
          method: "POST",
          body: JSON.stringify({
            type: $("mapType").value,
            real: $("realValue").value,
            alias: $("aliasValue").value,
            auto_alias: $("autoAlias").checked,
          }),
        });
        $("realValue").value = "";
        $("aliasValue").value = "";
        setStatus("saveStatus", "Mapping added.");
        await loadData();
      } catch (error) {
        setStatus("saveStatus", error.message, true);
      }
    });

    $("requestForm").addEventListener("submit", async (event) => {
      event.preventDefault();
      try {
        await api("/api/requests", {
          method: "POST",
          body: JSON.stringify({
            name: $("requestName").value,
            body: $("requestBody").value,
          }),
        });
        $("requestName").value = "";
        $("requestBody").value = "";
        setStatus("saveStatus", "Request saved.");
        await loadData();
      } catch (error) {
        setStatus("saveStatus", error.message, true);
      }
    });

    $("uniqueAliases").addEventListener("change", saveSettings);
    $("wholeTokens").addEventListener("change", saveSettings);
    $("autoAlias").addEventListener("change", () => {
      $("aliasValue").disabled = $("autoAlias").checked;
      $("aliasValue").placeholder = $("autoAlias").checked ? "Generated when saved" : "db_alpha";
    });
    $("themeToggle").addEventListener("click", async () => {
      applyTheme(document.body.classList.contains("dark") ? "light" : "dark");
      await saveSettings();
    });
    $("aliasButton").addEventListener("click", () => convert("alias", "prepareInput", "prepareOutput", "prepareStatus"));
    $("restoreButton").addEventListener("click", () => convert("restore", "restoreInput", "restoreOutput", "restoreStatus"));
    $("loadRequestButton").addEventListener("click", () => useRequest($("savedRequestSelect").value));
    $("detectButton").addEventListener("click", async () => {
      const result = await api("/api/detect", {
        method: "POST",
        body: JSON.stringify({ text: $("prepareInput").value }),
      });
      state.candidates = result.candidates;
      state.matches = result.matches || [];
      renderCandidates();
      setStatus(
        "detectStatus",
        `${state.candidates.length} new private-looking values, ${state.matches.length} matching mapped values.`
      );
    });
    $("addDetectedButton").addEventListener("click", async () => {
      const mappings = state.candidates
        .map((item, index) => ({
          real: item.real,
          type: document.querySelector(`[data-candidate-type="${index}"]`).value,
          alias: document.querySelector(`[data-candidate-alias="${index}"]`).value,
          auto_alias: false,
          selected: document.querySelector(`[data-candidate-enabled="${index}"]`).checked,
        }))
        .filter((item) => item.selected);
      const result = await api("/api/mappings/bulk", {
        method: "POST",
        body: JSON.stringify({ mappings }),
      });
      state.settings = result.data.settings;
      state.mappings = result.data.mappings;
      state.requests = result.data.requests || [];
      state.candidates = [];
      state.matches = [];
      renderMappings();
      renderCandidates();
      setStatus("detectStatus", `${result.added} aliases created${result.skipped.length ? `, ${result.skipped.length} skipped` : ""}.`);
    });
    $("importSchemaButton").addEventListener("click", async () => {
      const defaultType = $("schemaImportType").value;
      const mappings = $("schemaImportInput").value
        .split(/\r?\n/)
        .map((line) => line.trim())
        .filter(Boolean)
        .map((line) => {
          const parts = line.split(",").map((part) => part.trim()).filter(Boolean);
          const hasType = parts.length > 1 && typeOptions.includes(parts[0].toLowerCase());
          return {
            type: hasType ? parts[0].toLowerCase() : defaultType,
            real: hasType ? parts.slice(1).join(",") : line,
            auto_alias: true,
          };
        });
      const result = await api("/api/mappings/bulk", {
        method: "POST",
        body: JSON.stringify({ mappings }),
      });
      $("schemaImportInput").value = "";
      state.settings = result.data.settings;
      state.mappings = result.data.mappings;
      state.requests = result.data.requests || [];
      renderMappings();
      setStatus("importStatus", `${result.added} aliases imported${result.skipped.length ? `, ${result.skipped.length} skipped` : ""}.`);
    });
    $("aliasClipboardButton").addEventListener("click", () => convertClipboard("alias", "prepareStatus"));
    $("restoreClipboardButton").addEventListener("click", () => convertClipboard("restore", "restoreStatus"));

    document.querySelectorAll("[data-copy]").forEach((button) => {
      button.addEventListener("click", async () => {
        const target = $(button.dataset.copy);
        await navigator.clipboard.writeText(target.value);
        button.textContent = "Copied";
        setTimeout(() => { button.textContent = "Copy Output"; }, 1000);
      });
    });

    loadData().catch((error) => setStatus("saveStatus", error.message, true));

    async function convertClipboard(direction, statusId) {
      try {
        const clipboardText = await navigator.clipboard.readText();
        const result = await api("/api/convert", {
          method: "POST",
          body: JSON.stringify({ direction, text: clipboardText }),
        });
        await navigator.clipboard.writeText(result.text);
        const action = direction === "alias" ? "Aliased" : "Restored";
        setStatus(statusId, `${action} clipboard with ${result.replacements} replacements.`, result.warnings.length > 0);
      } catch (error) {
        setStatus(statusId, `Clipboard access failed: ${error.message}`, true);
      }
    }

    function applyTheme(theme) {
      document.body.classList.toggle("dark", theme === "dark");
      $("themeToggle").textContent = theme === "dark" ? "☀" : "☾";
      $("themeToggle").setAttribute("aria-label", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
      $("themeToggle").setAttribute("title", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
    }
  </script>
</body>
</html>
"""


def load_data():
    if not DATA_FILE.exists():
        save_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    data.setdefault("settings", {})
    data.setdefault("mappings", [])
    data.setdefault("requests", [])
    data["settings"].setdefault("enforce_unique_aliases", True)
    data["settings"].setdefault("match_whole_tokens", True)
    data["settings"].setdefault("theme", "light")
    return data


def save_data(data):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def normalize_mapping(raw, mapping_id=None):
    mapping_type = str(raw.get("type", "other")).strip() or "other"
    real = str(raw.get("real", "")).strip()
    alias = str(raw.get("alias", "")).strip()
    if not real or not alias:
        raise ValueError("Real value and alias are required.")
    return {
        "id": mapping_id or str(uuid.uuid4()),
        "type": mapping_type,
        "real": real,
        "alias": alias,
    }


def generate_alias(mapping_type, mappings):
    prefixes = {
        "database": "db",
        "schema": "schema",
        "table": "table",
        "column": "field",
        "string": "string",
        "other": "alias",
    }
    prefix = prefixes.get(mapping_type, "alias")
    used_aliases = {item["alias"] for item in mappings}
    index = 1
    while True:
        candidate = f"{prefix}_{index:03d}"
        if candidate not in used_aliases:
            return candidate
        index += 1


def alias_is_duplicate(alias, mappings, current_id=None):
    return any(item["alias"] == alias and item.get("id") != current_id for item in mappings)


def normalize_request(raw, request_id=None):
    name = str(raw.get("name", "")).strip()
    body = str(raw.get("body", "")).strip()
    if not name or not body:
        raise ValueError("Request name and template are required.")
    return {
        "id": request_id or str(uuid.uuid4()),
        "name": name,
        "body": body,
    }


def infer_candidate_type(value):
    stripped = value.strip()
    if stripped.startswith(("'", '"')) and stripped.endswith(("'", '"')):
        return "string"
    if "." in stripped:
        return "other"
    lowered = stripped.lower()
    if lowered.endswith("_db") or lowered.startswith("db_") or "database" in lowered:
        return "database"
    if lowered.endswith("_schema") or lowered.startswith("schema_"):
        return "schema"
    if lowered.endswith("_table") or lowered.startswith("tbl_") or lowered.startswith("table_"):
        return "table"
    return "column"


def detect_candidates(text, existing_mappings):
    existing_real = {item["real"] for item in existing_mappings}
    found = {}

    patterns = [
        r"(?<![A-Za-z0-9_])(?:[A-Za-z_][A-Za-z0-9_]*\.)+[A-Za-z_][A-Za-z0-9_]*(?![A-Za-z0-9_])",
        r"(?<![A-Za-z0-9_])\[[^\]\r\n]{2,}\]",
        r"(?<![A-Za-z0-9_])`[^`\r\n]{2,}`",
        r"(?<![A-Za-z0-9_])\"[A-Za-z_][A-Za-z0-9_ ]{1,}\"(?![A-Za-z0-9_])",
        r"(?<![A-Za-z0-9_])'[^\r\n']{2,}'",
        r"(?<![A-Za-z0-9_])[A-Za-z][A-Za-z0-9]*_[A-Za-z0-9_]*(?![A-Za-z0-9_])",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text):
            value = match.group(0)
            if "." in value and not value.startswith(("'", '"', "`", "[")):
                parts = value.split(".")
                for index, part in enumerate(parts):
                    if index == 0:
                        part_type = "database"
                    elif len(parts) >= 3 and index == 1:
                        part_type = "schema"
                    elif index == len(parts) - 1 and len(parts) >= 4:
                        part_type = "column"
                    else:
                        part_type = "table"
                    found.setdefault(part, part_type)
                continue
            found.setdefault(value, infer_candidate_type(value))

    candidates = []
    for value, mapping_type in found.items():
        if value not in existing_real and is_private_candidate(value, mapping_type):
            candidates.append({"real": value, "type": mapping_type})
    return sorted(candidates, key=lambda item: (item["type"], item["real"].lower()))


def detect_existing_matches(text, existing_mappings, whole_tokens):
    matches = []
    for item in existing_mappings:
        if source_occurs(text, item["real"], whole_tokens):
            matches.append({
                "type": item["type"],
                "real": item["real"],
                "alias": item["alias"],
            })
    return sorted(matches, key=lambda item: (item["type"], item["real"].lower()))


def add_suggested_aliases(candidates, existing_mappings):
    mappings_with_suggestions = list(existing_mappings)
    suggested = []
    for item in candidates:
        candidate = dict(item)
        candidate["alias"] = generate_alias(candidate["type"], mappings_with_suggestions)
        mappings_with_suggestions.append({
            "id": f"suggested-{len(suggested)}",
            "type": candidate["type"],
            "real": candidate["real"],
            "alias": candidate["alias"],
        })
        suggested.append(candidate)
    return suggested


def source_occurs(text, source, whole_tokens):
    if whole_tokens:
        pattern = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(source)}(?![A-Za-z0-9_])")
        return pattern.search(text) is not None
    return source in text


def is_private_candidate(value, mapping_type):
    stripped = value.strip()
    lowered = stripped.lower().strip("'\"`[]")
    ignored = {
        "string", "integer", "int", "float", "decimal", "number", "boolean", "bool",
        "date", "datetime", "timestamp", "text", "varchar", "char", "null", "true",
        "false", "active", "inactive", "yes", "no", "none", "unknown",
    }
    if lowered in ignored:
        return False
    if mapping_type in {"database", "schema", "table"}:
        return True
    if stripped.startswith(("'", '"', "`", "[")):
        return len(lowered) > 1
    if "." in stripped:
        return True
    return "_" in stripped


def apply_replacements(text, mappings, source_key, target_key, whole_tokens):
    warnings = []
    replacement_count = 0
    duplicate_sources = find_duplicates([item[source_key] for item in mappings])
    if source_key == "alias" and duplicate_sources:
        warnings.append(
            "Some aliases map to multiple real values; restore used the first matching value for duplicates."
        )

    replacements = {}
    for item in mappings:
        replacements.setdefault(item[source_key], item[target_key])

    for source in sorted(replacements, key=len, reverse=True):
        target = replacements[source]
        if whole_tokens:
            pattern = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(source)}(?![A-Za-z0-9_])")
            text, count = pattern.subn(target, text)
        else:
            count = text.count(source)
            text = text.replace(source, target)
        replacement_count += count

    return text, replacement_count, warnings


def find_duplicates(values):
    seen = set()
    duplicates = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return duplicates


class SafetyAliasHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self.respond_text(HTML, "text/html; charset=utf-8")
            return
        if path == "/api/data":
            self.respond_json(load_data())
            return
        self.respond_json({"error": "Not found"}, status=404)

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/mappings":
            self.create_mapping()
            return
        if path == "/api/mappings/bulk":
            self.create_mappings_bulk()
            return
        if path == "/api/requests":
            self.create_request()
            return
        if path == "/api/detect":
            self.detect_text_candidates()
            return
        if path == "/api/convert":
            self.convert_text()
            return
        self.respond_json({"error": "Not found"}, status=404)

    def do_PUT(self):
        path = urlparse(self.path).path
        if path == "/api/settings":
            self.update_settings()
            return
        if path.startswith("/api/mappings/"):
            mapping_id = path.rsplit("/", 1)[-1]
            self.update_mapping(mapping_id)
            return
        if path.startswith("/api/requests/"):
            request_id = path.rsplit("/", 1)[-1]
            self.update_request(request_id)
            return
        self.respond_json({"error": "Not found"}, status=404)

    def do_DELETE(self):
        path = urlparse(self.path).path
        if path.startswith("/api/mappings/"):
            mapping_id = path.rsplit("/", 1)[-1]
            data = load_data()
            data["mappings"] = [item for item in data["mappings"] if item["id"] != mapping_id]
            save_data(data)
            self.respond_json(data)
            return
        if path.startswith("/api/requests/"):
            request_id = path.rsplit("/", 1)[-1]
            data = load_data()
            data["requests"] = [item for item in data["requests"] if item["id"] != request_id]
            save_data(data)
            self.respond_json(data)
            return
        self.respond_json({"error": "Not found"}, status=404)

    def create_mapping(self):
        try:
            data = load_data()
            body = self.read_json()
            if body.get("auto_alias"):
                body["alias"] = generate_alias(str(body.get("type", "other")).strip() or "other", data["mappings"])
            mapping = normalize_mapping(body)
            if data["settings"]["enforce_unique_aliases"] and alias_is_duplicate(mapping["alias"], data["mappings"]):
                self.respond_json({"error": "That alias is already used. Disable unique aliases to allow duplicates."}, status=400)
                return
            data["mappings"].append(mapping)
            save_data(data)
            self.respond_json(data, status=201)
        except ValueError as error:
            self.respond_json({"error": str(error)}, status=400)

    def create_mappings_bulk(self):
        try:
            data = load_data()
            body = self.read_json()
            raw_items = body.get("mappings", [])
            if not isinstance(raw_items, list):
                self.respond_json({"error": "Mappings must be a list."}, status=400)
                return
            added = 0
            skipped = []
            for raw in raw_items:
                item = dict(raw)
                if item.get("auto_alias", True):
                    item["alias"] = generate_alias(str(item.get("type", "other")).strip() or "other", data["mappings"])
                mapping = normalize_mapping(item)
                if data["settings"]["enforce_unique_aliases"] and alias_is_duplicate(mapping["alias"], data["mappings"]):
                    skipped.append(mapping["real"])
                    continue
                data["mappings"].append(mapping)
                added += 1
            save_data(data)
            self.respond_json({"data": data, "added": added, "skipped": skipped}, status=201)
        except ValueError as error:
            self.respond_json({"error": str(error)}, status=400)

    def update_mapping(self, mapping_id):
        try:
            data = load_data()
            body = self.read_json()
            mapping = normalize_mapping(body, mapping_id=mapping_id)
            for index, item in enumerate(data["mappings"]):
                if item["id"] == mapping_id:
                    if data["settings"]["enforce_unique_aliases"] and alias_is_duplicate(mapping["alias"], data["mappings"], mapping_id):
                        self.respond_json({"error": "That alias is already used. Disable unique aliases to allow duplicates."}, status=400)
                        return
                    data["mappings"][index] = mapping
                    save_data(data)
                    self.respond_json(data)
                    return
            self.respond_json({"error": "Mapping not found."}, status=404)
        except ValueError as error:
            self.respond_json({"error": str(error)}, status=400)

    def create_request(self):
        try:
            data = load_data()
            request = normalize_request(self.read_json())
            data["requests"].append(request)
            save_data(data)
            self.respond_json(data, status=201)
        except ValueError as error:
            self.respond_json({"error": str(error)}, status=400)

    def update_request(self, request_id):
        try:
            data = load_data()
            request = normalize_request(self.read_json(), request_id=request_id)
            for index, item in enumerate(data["requests"]):
                if item["id"] == request_id:
                    data["requests"][index] = request
                    save_data(data)
                    self.respond_json(data)
                    return
            self.respond_json({"error": "Request not found."}, status=404)
        except ValueError as error:
            self.respond_json({"error": str(error)}, status=400)

    def detect_text_candidates(self):
        body = self.read_json()
        text = str(body.get("text", ""))
        data = load_data()
        candidates = detect_candidates(text, data["mappings"])
        matches = detect_existing_matches(text, data["mappings"], data["settings"]["match_whole_tokens"])
        self.respond_json({
            "candidates": add_suggested_aliases(candidates, data["mappings"]),
            "matches": matches,
        })

    def update_settings(self):
        incoming = self.read_json()
        data = load_data()
        wants_unique = bool(incoming.get("enforce_unique_aliases"))
        if wants_unique and find_duplicates([item["alias"] for item in data["mappings"]]):
            self.respond_json({"error": "Duplicate aliases already exist. Delete duplicates before enforcing uniqueness."}, status=400)
            return
        data["settings"]["enforce_unique_aliases"] = wants_unique
        data["settings"]["match_whole_tokens"] = bool(incoming.get("match_whole_tokens"))
        data["settings"]["theme"] = "dark" if incoming.get("theme") == "dark" else "light"
        save_data(data)
        self.respond_json(data)

    def convert_text(self):
        body = self.read_json()
        direction = body.get("direction")
        text = str(body.get("text", ""))
        data = load_data()
        mappings = data["mappings"]
        if direction == "alias":
            converted, count, warnings = apply_replacements(
                text, mappings, "real", "alias", data["settings"]["match_whole_tokens"]
            )
        elif direction == "restore":
            converted, count, warnings = apply_replacements(
                text, mappings, "alias", "real", data["settings"]["match_whole_tokens"]
            )
        else:
            self.respond_json({"error": "Unknown conversion direction."}, status=400)
            return
        self.respond_json({"text": converted, "replacements": count, "warnings": warnings})

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        return json.loads(raw)

    def respond_text(self, body, content_type, status=200):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def respond_json(self, body, status=200):
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer((HOST, PORT), SafetyAliasHandler)
    print(f"SafetyAlias running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


if __name__ == "__main__":
    main()
