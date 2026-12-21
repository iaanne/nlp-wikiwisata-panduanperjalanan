"""Antarmuka web percakapan Wikiwisata bergaya HelloLocal."""

from __future__ import annotations

from html import escape


def render_ui_html(default_config: str = "B4") -> str:
    """Bangun halaman HTML chat UI Wikiwisata sesuai palet & tata letak referensi."""
    configs = {
        "B0": ("B0 · Jawaban langsung", "Model menjawab dari pengetahuannya sendiri tanpa mencari sumber."),
        "B1": (
            "B1 · Prompt terstruktur",
            "Model mengikuti format jawaban dan aturan kapan harus menahan jawaban, tanpa mencari sumber.",
        ),
        "B2": (
            "B2 · RAG dasar",
            "Model mencari potongan Wikiwisata yang maknanya mirip dengan pertanyaan dan memakainya untuk menjawab.",
        ),
        "B3": (
            "B3 · RAG hybrid",
            "Pencarian menggabungkan kata kunci dan kemiripan makna, lalu menyaring dan mengurutkan ulang hasilnya.",
        ),
        "B4": (
            "B4 · RAG adaptif",
            "Sistem menyesuaikan pencarian dengan pertanyaan, lalu mengecek apakah sumber mendukung klaim jawaban.",
        ),
        "B4-NOVERIFY": (
            "B4 tanpa verifier",
            "Kontrol pembanding dengan pencarian adaptif dan pemeriksaan klaim dimatikan.",
        ),
        "B5": (
            "B5 · Adaptasi QLoRA",
            "B4 memakai QLoRA untuk menyesuaikan model dengan tugas Wikiwisata.",
        ),
        "B5-NOVERIFY": (
            "B5 tanpa verifier",
            "Kontrol pembanding dengan adapter QLoRA aktif dan pemeriksaan klaim dimatikan.",
        ),
        "B6": (
            "B6 · Alat bantu",
            "Sistem dapat memakai alat seperti pencarian tempat, hitung jarak, dan konversi kurs.",
        ),
    }
    default_description = configs.get(default_config, configs["B0"])[1]
    options = "\n".join(
        f'<option value="{cfg}"{" selected" if cfg == default_config else ""} '
        f'data-description="{escape(description)}">{escape(label)}</option>'
        for cfg, (label, description) in configs.items()
    )

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Wikiwisata — Asisten Rencana Perjalanan</title>
  <style>
    :root {{
      --nav-bg: #A2B575;
      --canvas-bg: #F5E7CC;
      --nav-pill-bg: #F6E6CD;
      --bot-bubble: #E6AA3C;
      --user-bubble: #ACC59E;
      --chip-bg: #F6E8CE;
      --chip-border: #DFA53A;
      --input-bg: #FAF8F5;
      --input-border: #BEB5A4;
      --send-bg: #E7AE43;
      --text-dark: #241D0A;
      --text-heading: #2C281E;
      --text-subtitle: #675E41;
      --text-user: #23301D;
      --placeholder: #787163;
    }}

    * {{
      box-sizing: border-box;
    }}

    html, body {{
      margin: 0;
      padding: 0;
      height: 100%;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
      background-color: var(--canvas-bg);
      color: var(--text-dark);
      -webkit-font-smoothing: antialiased;
    }}

    body {{
      display: flex;
      flex-direction: column;
      height: 100vh;
      overflow: hidden;
    }}

    /* Top Navbar */
    .navbar {{
      background-color: var(--nav-bg);
      height: 74px;
      padding: 0 48px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-shrink: 0;
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 14px;
      user-select: none;
    }}

    .brand-logo {{
      width: 48px;
      height: 48px;
      flex-shrink: 0;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .brand-name {{
      font-size: 22px;
      font-weight: 600;
      letter-spacing: -0.015em;
      color: #2B2D22;
    }}

    .nav-controls {{
      display: flex;
      align-items: center;
      gap: 22px;
    }}

    /* Dropdown Tanggal Perjalanan (menggantikan Dharampeth) */
    .date-control-wrap {{
      position: relative;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}

    .nav-date-select {{
      appearance: none;
      -webkit-appearance: none;
      background: transparent;
      border: none;
      font-family: inherit;
      font-size: 14.5px;
      font-weight: 500;
      color: #282B1F;
      padding: 6px 22px 6px 8px;
      border-radius: 8px;
      cursor: pointer;
      transition: background-color 0.15s ease;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23282B1F' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'/%3E%3C/svg%3E");
      background-repeat: no-repeat;
      background-position: right 5px center;
    }}

    .nav-date-select:hover {{
      background-color: rgba(255, 255, 255, 0.18);
    }}

    .nav-date-select:focus {{
      outline: none;
      background-color: rgba(255, 255, 255, 0.25);
    }}

    .custom-date-input {{
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 500;
      color: #282B1F;
      background: rgba(246, 230, 205, 0.85);
      border: 1px solid rgba(40, 43, 31, 0.25);
      border-radius: 999px;
      padding: 5px 12px;
      cursor: pointer;
    }}

    .custom-date-input.hidden {{
      display: none;
    }}

    /* Dropdown Konfigurasi (menggantikan pill HelloLocal Guide) */
    .nav-config-pill {{
      appearance: none;
      -webkit-appearance: none;
      max-width: 100%;
      background-color: var(--nav-pill-bg);
      color: #2A281E;
      border: none;
      border-radius: 999px;
      padding: 10px 36px 10px 20px;
      font-family: inherit;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
      transition: transform 0.12s ease, background-color 0.15s ease;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='13' height='13' viewBox='0 0 24 24' fill='none' stroke='%232A281E' stroke-width='2.3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'/%3E%3C/svg%3E");
      background-repeat: no-repeat;
      background-position: right 14px center;
    }}

    .nav-config-pill:hover {{
      background-color: #FAF0DF;
    }}

    .evaluation-link {{
      color: inherit;
      font-size: 14px;
      font-weight: 650;
      text-underline-offset: 4px;
      white-space: nowrap;
    }}

    .nav-config-pill:focus {{
      outline: 2px solid rgba(42, 40, 30, 0.3);
      outline-offset: 1px;
    }}

    /* Main Centered Chat Container */
    .main-stage {{
      flex: 1;
      display: flex;
      justify-content: center;
      padding: 28px 24px 26px;
      min-height: 0;
    }}

    .chat-shell {{
      width: 100%;
      max-width: 780px;
      height: 100%;
      display: flex;
      flex-direction: column;
      min-height: 0;
    }}

    /* Chat Header */
    .chat-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 22px;
      flex-shrink: 0;
    }}

    .assistant-identity {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}

    .robot-avatar {{
      width: 52px;
      height: 52px;
      flex-shrink: 0;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .assistant-titles h1 {{
      margin: 0;
      font-size: 22px;
      font-weight: 600;
      color: var(--text-heading);
      letter-spacing: -0.015em;
      line-height: 1.22;
    }}

    .assistant-titles p {{
      margin: 2px 0 0 0;
      font-size: 13.5px;
      font-weight: 400;
      color: var(--text-subtitle);
    }}

    .assistant-titles .config-description {{
      margin-top: 6px;
      max-width: 64ch;
      font-size: 14px;
      line-height: 1.4;
      color: var(--text-dark);
    }}

    .clear-chat-btn {{
      background: transparent;
      border: none;
      padding: 8px;
      cursor: pointer;
      color: #262219;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background-color 0.15s ease;
    }}

    .clear-chat-btn:hover {{
      background-color: rgba(38, 34, 25, 0.08);
    }}

    /* Chat Messages Thread */
    .chat-thread {{
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
      gap: 16px;
      overflow-y: auto;
      padding: 4px 4px 20px 2px;
      scroll-behavior: smooth;
    }}

    .msg-row {{
      display: flex;
      width: 100%;
    }}

    .msg-row.bot {{
      justify-content: flex-start;
    }}

    .msg-row.user {{
      justify-content: flex-end;
    }}

    .bubble {{
      border-radius: 13px;
      padding: 15px 20px;
      font-size: 14.5px;
      line-height: 1.52;
      word-wrap: break-word;
    }}

    .bubble.bot {{
      background-color: var(--bot-bubble);
      color: var(--text-dark);
      max-width: 78%;
    }}

    .bubble.user {{
      background-color: var(--user-bubble);
      color: var(--text-user);
      max-width: 68%;
      padding: 13px 20px;
    }}

    .answer-body {{
      white-space: pre-wrap;
      margin: 0;
    }}

    .abstain-note {{
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid rgba(36, 29, 10, 0.16);
      font-size: 13px;
      color: rgba(36, 29, 10, 0.86);
    }}

    .evidence-block {{
      margin-top: 11px;
      padding-top: 9px;
      border-top: 1px solid rgba(36, 29, 10, 0.18);
      font-size: 13px;
    }}

    .evidence-title {{
      font-weight: 600;
      margin-bottom: 4px;
      font-size: 12.5px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      opacity: 0.85;
    }}

    .citation-list {{
      margin: 4px 0 0 0;
      padding-left: 18px;
    }}

    .citation-list li {{
      margin-bottom: 3px;
    }}

    details.claims-details {{
      margin-top: 8px;
      font-size: 12.8px;
    }}

    details.claims-details summary {{
      cursor: pointer;
      font-weight: 600;
      opacity: 0.88;
      user-select: none;
    }}

    .claims-list {{
      margin: 6px 0 0 0;
      padding-left: 18px;
    }}

    .claims-list li {{
      margin-bottom: 4px;
    }}

    .claim-tag {{
      display: inline-block;
      padding: 1px 7px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.42);
      margin-right: 4px;
    }}

    .trace-footer {{
      margin-top: 9px;
      font-size: 11.2px;
      opacity: 0.72;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}

    /* Typing Indicator */
    .typing-dots {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 2px;
    }}

    .typing-dots span {{
      width: 7px;
      height: 7px;
      background-color: rgba(36, 29, 10, 0.65);
      border-radius: 50%;
      animation: bounce 1.2s infinite ease-in-out both;
    }}

    .typing-dots span:nth-child(1) {{ animation-delay: -0.24s; }}
    .typing-dots span:nth-child(2) {{ animation-delay: -0.12s; }}

    @keyframes bounce {{
      0%, 80%, 100% {{ transform: scale(0.65); opacity: 0.45; }}
      40% {{ transform: scale(1); opacity: 1; }}
    }}

    /* Bottom Composer + Suggestion Chips */
    .composer-area {{
      flex-shrink: 0;
      padding-top: 8px;
    }}

    .chips-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 14px;
    }}

    .chip-btn {{
      background-color: var(--chip-bg);
      border: 1.2px solid var(--chip-border);
      color: #362E1E;
      border-radius: 999px;
      padding: 7px 18px;
      font-family: inherit;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 0.15s ease, transform 0.1s ease;
    }}

    .chip-btn:hover {{
      background-color: #EFE0BE;
    }}

    .chip-btn:active {{
      transform: scale(0.98);
    }}

    .input-pill {{
      display: flex;
      align-items: center;
      background-color: var(--input-bg);
      border: 1.2px solid var(--input-border);
      border-radius: 999px;
      height: 52px;
      padding: 0 7px 0 22px;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }}

    .input-pill:focus-within {{
      border-color: #9A8F7A;
      box-shadow: 0 2px 8px rgba(36, 29, 10, 0.06);
    }}

    .input-pill input {{
      flex: 1;
      border: none;
      background: transparent;
      font-family: inherit;
      font-size: 14.5px;
      color: var(--text-dark);
      outline: none;
      padding-right: 12px;
    }}

    .input-pill input::placeholder {{
      color: var(--placeholder);
    }}

    .send-circle-btn {{
      width: 38px;
      height: 38px;
      border-radius: 50%;
      border: none;
      background-color: var(--send-bg);
      color: #241B07;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      flex-shrink: 0;
      transition: filter 0.15s ease, transform 0.1s ease;
    }}

    .send-circle-btn:hover {{
      filter: brightness(0.96);
    }}

    .send-circle-btn:disabled {{
      opacity: 0.55;
      cursor: not-allowed;
    }}

    @media (max-width: 680px) {{
      .navbar {{
        padding: 8px 18px;
        height: auto;
        min-height: 66px;
        flex-wrap: wrap;
        gap: 8px 16px;
      }}
      .brand-name {{
        font-size: 18px;
      }}
      .nav-controls {{
        gap: 10px;
        flex-wrap: wrap;
        max-width: 100%;
      }}
      .bubble.bot, .bubble.user {{
        max-width: 90%;
      }}
    }}
  </style>
</head>
<body>
  <!-- Top Olive-Sage Navbar -->
  <header class="navbar">
    <div class="brand">
      <div class="brand-logo" aria-hidden="true">
        <svg width="46" height="46" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="24" cy="24" r="22.5" fill="#FFFFFF" stroke="#4D5B37" stroke-width="1.5"/>
          <path d="M24 10C19.5 10 16 13.6 16 18.1C16 23.6 24 30.5 24 30.5C24 30.5 32 23.6 32 18.1C32 13.6 28.5 10 24 10Z" stroke="#53623C" stroke-width="1.6" stroke-linejoin="round"/>
          <path d="M24 13.5C21.5 15.8 21.5 20.5 24 23C26.5 20.5 26.5 15.8 24 13.5Z" stroke="#53623C" stroke-width="1.3"/>
          <circle cx="24" cy="18" r="5" stroke="#53623C" stroke-width="1.2"/>
          <text x="24" y="38" text-anchor="middle" fill="#4D5B37" font-size="5.3" font-weight="600" font-family="system-ui, sans-serif">Wikiwisata</text>
        </svg>
      </div>
      <span class="brand-name">Wikiwisata</span>
    </div>

    <div class="nav-controls">
      <!-- Dropdown Tanggal Perjalanan (posisi Dharampeth) -->
      <div class="date-control-wrap">
        <select id="travel_date_select" class="nav-date-select" aria-label="Tanggal Perjalanan" title="Pilih Tanggal Perjalanan">
          <option value="2026-12-01" selected>1 Des 2026</option>
          <option value="2026-12-15">15 Des 2026</option>
          <option value="2026-12-31">31 Des 2026</option>
          <option value="2026-11-29">29 Nov 2026</option>
          <option value="2024-06-01">1 Jun 2024</option>
          <option value="custom">Pilih tanggal...</option>
        </select>
        <input id="travel_date" type="date" value="2026-12-01" class="custom-date-input hidden" aria-label="Kalender Tanggal Perjalanan" />
      </div>

      <!-- Dropdown Konfigurasi (posisi pill HelloLocal Guide) -->
      <select id="config_id" class="nav-config-pill" aria-label="Konfigurasi Sistem"
              aria-describedby="config-description">
        {options}
      </select>
      <a class="evaluation-link" href="/evaluasi">Hasil evaluasi</a>
    </div>
  </header>

  <!-- Main Chat Canvas -->
  <main class="main-stage">
    <div class="chat-shell">
      <!-- Chat Header -->
      <div class="chat-header">
        <div class="assistant-identity">
          <div class="robot-avatar" aria-hidden="true">
            <svg width="52" height="52" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg">
              <circle cx="26" cy="26" r="24.5" fill="#FFFFFF" stroke="#5B644D" stroke-width="1.5"/>
              <!-- Antena kiri & kanan -->
              <line x1="14" y1="13" x2="14" y2="23" stroke="#1E2B1B" stroke-width="1.8" stroke-linecap="round"/>
              <circle cx="14" cy="12" r="1.8" fill="#1E2B1B"/>
              <line x1="38" y1="13" x2="38" y2="23" stroke="#1E2B1B" stroke-width="1.8" stroke-linecap="round"/>
              <circle cx="38" cy="12" r="1.8" fill="#1E2B1B"/>
              <!-- Telinga samping -->
              <rect x="12.5" y="23" width="2.5" height="9" rx="1.2" fill="#1E2B1B"/>
              <rect x="37" y="23" width="2.5" height="9" rx="1.2" fill="#1E2B1B"/>
              <!-- Topi atas kepala -->
              <rect x="21" y="13" width="10" height="3" rx="1.5" fill="#1E2B1B"/>
              <!-- Kepala robot -->
              <rect x="15" y="16" width="22" height="23" rx="6" fill="#FFFFFF" stroke="#1E2B1B" stroke-width="2"/>
              <!-- Visor mata -->
              <rect x="18" y="20.5" width="16" height="9" rx="4.5" fill="#152013"/>
              <ellipse cx="22.3" cy="25" rx="1.7" ry="2.6" fill="#FFFFFF"/>
              <ellipse cx="29.7" cy="25" rx="1.7" ry="2.6" fill="#FFFFFF"/>
              <!-- Mulut -->
              <line x1="22.5" y1="34" x2="29.5" y2="34" stroke="#1E2B1B" stroke-width="2.2" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="assistant-titles">
            <h1>Wikiwisata</h1>
            <p>Asisten rencana perjalanan</p>
            <p id="config-description" class="config-description" aria-live="polite">{escape(default_description)}</p>
          </div>
        </div>

        <button type="button" id="clear-chat-btn" class="clear-chat-btn" title="Bersihkan percakapan" aria-label="Bersihkan percakapan">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
            <line x1="6" y1="6" x2="18" y2="18" />
            <line x1="18" y1="6" x2="6" y2="18" />
          </svg>
        </button>
      </div>

      <!-- Thread Percakapan -->
      <div id="chat-thread" class="chat-thread" role="log" aria-live="polite"></div>

      <!-- Suggestion Chips + Bottom Input Pill -->
      <div class="composer-area">
        <div class="chips-row" id="chips-row">
          <button type="button" class="chip-btn" data-prompt="Jam buka dan harga tiket masuk Keraton Yogyakarta saat ini?">Jam buka &amp; tiket</button>
          <button type="button" class="chip-btn" data-prompt="Susun rencana perjalanan 2 hari di Yogyakarta dengan anggaran Rp1.000.000 beserta rincian biayanya.">Rencana &amp; budget</button>
          <button type="button" class="chip-btn" data-prompt="Bandara mana yang melayani penerbangan domestik Kota Yogyakarta saat ini?">Info terbaru vs lama</button>
          <button type="button" class="chip-btn" data-prompt="Berapa tarif visa Schengen untuk pemegang paspor Indonesia?">Uji batas bukti</button>
        </div>

        <form id="query-form" class="input-pill" autocomplete="off">
          <input
            id="question"
            type="text"
            placeholder="Tanyakan tempat wisata, rute, harga tiket, atau rencana perjalanan..."
            required
          />
          <button type="submit" id="submit-btn" class="send-circle-btn" aria-label="Kirim pertanyaan">
            <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="#241B07" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <path d="M5 5L20 12L5 19L8.2 12L5 5Z" />
              <line x1="8.2" y1="12" x2="20" y2="12" />
            </svg>
          </button>
        </form>
      </div>
    </div>
  </main>

  <script>
    const INITIAL_GREETING =
      "Halo! Saya dapat membantu Anda menyusun rencana perjalanan, mengecek jam buka, harga tiket, atau rute transportasi berdasarkan bukti dokumen Wikiwisata. Apa yang ingin Anda cari hari ini?";

    const chatThread = document.getElementById("chat-thread");
    const form = document.getElementById("query-form");
    const questionInput = document.getElementById("question");
    const submitBtn = document.getElementById("submit-btn");
    const dateSelect = document.getElementById("travel_date_select");
    const customDateInput = document.getElementById("travel_date");
    const configSelect = document.getElementById("config_id");
    const configDescription = document.getElementById("config-description");
    const clearChatBtn = document.getElementById("clear-chat-btn");
    const chipButtons = document.querySelectorAll(".chip-btn");
    let requestPending = false;

    function escapeHtml(str) {{
      return String(str ?? "").replace(/[&<>"']/g, (m) => ({{
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
      }}[m]));
    }}

    function getTravelDate() {{
      if (dateSelect.value === "custom") {{
        return customDateInput.value || "2026-12-01";
      }}
      return dateSelect.value;
    }}

    configSelect.addEventListener("change", () => {{
      configDescription.textContent = configSelect.selectedOptions[0].dataset.description;
    }});

    dateSelect.addEventListener("change", () => {{
      if (dateSelect.value === "custom") {{
        customDateInput.classList.remove("hidden");
        customDateInput.focus();
      }} else {{
        customDateInput.classList.add("hidden");
        customDateInput.value = dateSelect.value;
      }}
    }});

    function appendWelcome() {{
      chatThread.innerHTML = "";
      const row = document.createElement("div");
      row.className = "msg-row bot";
      row.innerHTML = `<div class="bubble bot"><p class="answer-body">${{escapeHtml(INITIAL_GREETING)}}</p></div>`;
      chatThread.appendChild(row);
    }}

    function appendUserBubble(text) {{
      const row = document.createElement("div");
      row.className = "msg-row user";
      row.innerHTML = `<div class="bubble user"><p class="answer-body">${{escapeHtml(text)}}</p></div>`;
      chatThread.appendChild(row);
      chatThread.scrollTop = chatThread.scrollHeight;
    }}

    function appendTypingBubble() {{
      const row = document.createElement("div");
      row.className = "msg-row bot";
      row.innerHTML = `
        <div class="bubble bot">
          <div class="typing-dots" aria-label="Sedang memproses">
            <span></span><span></span><span></span>
          </div>
        </div>
      `;
      chatThread.appendChild(row);
      chatThread.scrollTop = chatThread.scrollHeight;
      return row;
    }}

    function appendAssistantResponse(data, {{configId, travelDate}}) {{
      const verdict = data.verdict || "abstain";
      const meta = data.meta || {{}};
      const citations = Array.isArray(data.citations) ? data.citations : [];
      const claims = Array.isArray(data.claims) ? data.claims : [];

      let mainText = (data.answer || "").trim();
      let abstainNoteHtml = "";

      if (verdict === "abstain") {{
        const reason = (data.abstain_reason || "").trim();
        if (!mainText) {{
          mainText = reason
            ? `Maaf, saya belum dapat menjawab pertanyaan ini karena bukti tidak ditemukan pada dokumen saat ini (${{reason}}).`
            : "Maaf, informasi tersebut tidak ditemukan pada dokumen Wikiwisata yang tersedia saat ini.";
        }} else if (reason && !mainText.toLowerCase().includes(reason.toLowerCase())) {{
          abstainNoteHtml = `<div class="abstain-note"><strong>Tidak ada bukti (Abstain):</strong> ${{escapeHtml(reason)}}</div>`;
        }}
      }}

      let citationsHtml = "";
      if (citations.length > 0) {{
        const items = citations.map((cit) => {{
          const datePart = cit.lastedit ? ` · data: ${{escapeHtml(cit.lastedit)}}` : "";
          return `<li><strong>${{escapeHtml(cit.title)}}</strong> (${{escapeHtml(cit.section)}}) — rev ${{escapeHtml(cit.rev_id)}}${{datePart}}</li>`;
        }}).join("");
        citationsHtml = `
          <div class="evidence-block">
            <div class="evidence-title">Sitasi &amp; Tanggal Data</div>
            <ul class="citation-list">${{items}}</ul>
          </div>
        `;
      }}

      let claimsHtml = "";
      if (claims.length > 0) {{
        const claimItems = claims.map((c) => {{
          const ev = Array.isArray(c.evidence_ids) && c.evidence_ids.length
            ? ` [${{escapeHtml(c.evidence_ids.join(", "))}}]`
            : "";
          return `<li><span class="claim-tag">${{escapeHtml(c.status)}}</span>${{escapeHtml(c.text)}}${{ev}}</li>`;
        }}).join("");
        claimsHtml = `
          <details class="claims-details">
            <summary>Rincian klaim (${{claims.length}})</summary>
            <ul class="claims-list">${{claimItems}}</ul>
          </details>
        `;
      }}

      const traceHtml = `
        <div class="trace-footer">
          ${{escapeHtml(meta.config_id || configId)}} · tanggal jalan ${{escapeHtml(travelDate)}} · ${{escapeHtml(meta.latency_ms ?? "-")}} ms · trace ${{escapeHtml(meta.request_id || "-")}}
        </div>
      `;

      const row = document.createElement("div");
      row.className = "msg-row bot";
      row.innerHTML = `
        <div class="bubble bot">
          <p class="answer-body">${{escapeHtml(mainText)}}</p>
          ${{abstainNoteHtml}}
          ${{citationsHtml}}
          ${{claimsHtml}}
          ${{traceHtml}}
        </div>
      `;
      chatThread.appendChild(row);
      chatThread.scrollTop = chatThread.scrollHeight;
    }}

    async function sendQuestion(questionText) {{
      const trimmed = questionText.trim();
      if (!trimmed || requestPending) return;

      const requestContext = {{configId: configSelect.value, travelDate: getTravelDate()}};
      requestPending = true;
      clearChatBtn.disabled = true;
      chipButtons.forEach((btn) => {{ btn.disabled = true; }});
      appendUserBubble(trimmed);
      questionInput.value = "";
      submitBtn.disabled = true;
      const typingRow = appendTypingBubble();

      try {{
        const res = await fetch("/predict", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{
            question: trimmed,
            travel_date: requestContext.travelDate,
            config_id: requestContext.configId,
            source: "ui"
          }})
        }});
        if (!res.ok) throw new Error(`HTTP ${{res.status}}`);
        const data = await res.json();
        typingRow.remove();
        appendAssistantResponse(data, requestContext);
      }} catch (err) {{
        typingRow.remove();
        appendAssistantResponse({{
          verdict: "abstain",
          answer: "Maaf, terjadi gangguan saat menghubungi server lokal Wikiwisata.",
          abstain_reason: String(err),
          citations: [],
          claims: [],
          meta: {{ config_id: requestContext.configId }}
        }}, requestContext);
      }} finally {{
        requestPending = false;
        clearChatBtn.disabled = false;
        chipButtons.forEach((btn) => {{ btn.disabled = false; }});
        submitBtn.disabled = false;
        questionInput.focus();
      }}
    }}

    form.addEventListener("submit", (e) => {{
      e.preventDefault();
      sendQuestion(questionInput.value);
    }});

    chipButtons.forEach((btn) => {{
      btn.addEventListener("click", () => {{
        const prompt = btn.getAttribute("data-prompt") || "";
        sendQuestion(prompt);
      }});
    }});

    clearChatBtn.addEventListener("click", () => {{
      appendWelcome();
      questionInput.focus();
    }});

    appendWelcome();
  </script>
</body>
</html>
"""


def main() -> None:
    """Jalankan server UI + API Wikiwisata."""
    from wikiwisata.serving.api import main as api_main

    api_main()


if __name__ == "__main__":
    main()
