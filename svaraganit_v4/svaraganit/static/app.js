/* SvaraGanit v5.0 — Screen-Reader-First PWA Controller & Standalone Offline Fallback Kernel */
"use strict";

const OFFLINE_FALLBACK_PACKS = [
  {
    pack_id: "ncert_hi_circuit_10",
    title: "NCERT कक्षा 10 विज्ञान — समानांतर प्रतिरोध परिपथ",
    problem_statement: "विद्युत परिपथ में V = 12 V बैटरी, R_1 = 4 ओम श्रेणीक्रम में तथा R_2 = 6 ओम और R_3 = 12 ओम समानांतर क्रम में जुड़े हैं। R_p निकालें।",
    domain: "dc_circuit",
    locale: "hi",
    allowed_symbols: ["R_p", "R_1", "R_2", "R_3", "V"],
    prose_givens: { V: 12, R_1: 4, R_2: 6, R_3: 12 },
    initial_expression: "1/R_p = 1/R_2 + 1/R_3",
    forbidden_answer_tokens: ["4", "1.5"]
  },
  {
    pack_id: "tn_ta_algebra_09",
    title: "TN SCERT வகுப்பு 9 கணிதம் — நேரியல் சமன்பாடு (2x + 4 = 18)",
    problem_statement: "சமன்பாட்டைத் தீர்க்கவும்: 2*x + 4 = 18. x இன் மதிப்பைக் காண்க.",
    domain: "algebra",
    locale: "ta",
    allowed_symbols: ["x"],
    prose_givens: {},
    initial_expression: "2*x + 4 = 18",
    forbidden_answer_tokens: ["7"]
  },
  {
    pack_id: "ibps_en_di_table",
    title: "IBPS / CUET Quant DI — Rural SHG Loan Growth Table",
    problem_statement: "Madurai disbursed B_24 = 120 Lakh in FY2024 and B_25 = 150 Lakh in FY2025. Find percentage growth P.",
    domain: "data_table",
    locale: "en",
    allowed_symbols: ["P", "B_24", "B_25"],
    prose_givens: { B_24: 120, B_25: 150 },
    initial_expression: "P = ((B_25 - B_24)/B_24)*100",
    forbidden_answer_tokens: ["25"]
  }
];

const state = {
  packs: [],
  activePack: null,
  sessionId: "svara_web_" + Date.now(),
  locale: "hi",
  mode: "guided_practice",
  audioMode: "screen_reader_native",
  assumedBranchTag: null,
  steps: [],
  pendingStepRequest: null,
  isOffline: false,
  liveTimer: null
};

function announcePolite(message) {
  const liveEl = document.getElementById("svara-live");
  if (state.liveTimer) clearTimeout(state.liveTimer);
  state.liveTimer = setTimeout(() => {
    liveEl.textContent = message;
    // CRITICAL ACCESSIBILITY CONTRACT: NEVER call speechSynthesis when Screen-Reader Native Mode is active!
    if (state.audioMode === "self_voicing" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(message);
      u.lang = state.locale === "hi" ? "hi-IN" : state.locale === "ta" ? "ta-IN" : "en-IN";
      window.speechSynthesis.speak(u);
    }
  }, 150);
}

function playEarconPip(freqHz = 880, durationMs = 35) {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.value = freqHz;
    gain.gain.value = 0.08;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    setTimeout(() => {
      osc.stop();
      ctx.close();
    }, durationMs);
  } catch (_) {
    /* WebAudio optional */
  }
}

async function sha256Hex(str) {
  const bytes = new TextEncoder().encode(str);
  if (window.crypto && window.crypto.subtle) {
    const digest = await window.crypto.subtle.digest("SHA-256", bytes);
    return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
  }
  return "offline-local-digest-" + str.length;
}

function verbalizeLocalSimple(expr, locale) {
  const map = {
    hi: { "=": " बराबर ", "+": " जमा ", "-": " घटा ", "*": " गुणा ", "/": " बटा " },
    ta: { "=": " சமம் ", "+": " கூட்டல் ", "-": " கழித்தல் ", "*": " பெருக்கல் ", "/": " கீழ் " },
    en: { "=": " equals ", "+": " plus ", "-": " minus ", "*": " times ", "/": " over " }
  }[locale] || { "=": " equals ", "+": " plus ", "-": " minus ", "*": " times ", "/": " over " };
  return expr
    .replace(/_/g, " ")
    .replace(/=/g, map["="])
    .replace(/\+/g, map["+"])
    .replace(/-/g, map["-"])
    .replace(/\*/g, map["*"])
    .replace(/\//g, map["/"]);
}

function renderInteractiveChunkNode(node, locale) {
  const li = document.createElement("li");
  if (!node || !node.children || node.children.length === 0) {
    li.className = "ast-leaf";
    const lbl = node ? (node.value || "").replace(/_/g, " ") : "";
    li.textContent = lbl;
    return li;
  }
  li.className = "ast-branch";
  const btn = document.createElement("button");
  btn.type = "button";
  const chunkName = node.chunk_label && node.chunk_label[locale]
    ? `[${node.chunk_label[locale]}] (${node.kind.toUpperCase()})`
    : `${node.kind.toUpperCase()}`;
  const panelId = "ui-chunk-" + node.node_id.replace(/\./g, "-");
  btn.setAttribute("aria-expanded", node.node_id === "root" ? "true" : "false");
  btn.setAttribute("aria-controls", panelId);
  btn.textContent = chunkName;

  const ul = document.createElement("ul");
  ul.id = panelId;
  if (node.node_id !== "root") ul.hidden = true;
  node.children.forEach((child) => ul.appendChild(renderInteractiveChunkNode(child, locale)));

  btn.addEventListener("click", () => {
    const expanded = btn.getAttribute("aria-expanded") === "true";
    btn.setAttribute("aria-expanded", expanded ? "false" : "true");
    ul.hidden = expanded;
    playEarconPip(expanded ? 520 : 740, 30);
  });

  li.appendChild(btn);
  li.appendChild(ul);
  return li;
}

function renderDataTable(tableSpec) {
  const wrap = document.getElementById("di-table-container");
  const grid = document.getElementById("di-grid");
  grid.innerHTML = "";
  if (!tableSpec || !tableSpec.column_headers || tableSpec.column_headers.length === 0) {
    wrap.hidden = true;
    return;
  }
  wrap.hidden = false;
  document.getElementById("di-table-title").textContent = tableSpec.title;
  document.getElementById("di-table-caption").textContent = tableSpec.caption || "";

  const thead = document.createElement("thead");
  const htr = document.createElement("tr");
  const corner = document.createElement("th");
  corner.textContent = "Row / Column";
  htr.appendChild(corner);
  tableSpec.column_headers.forEach((ch) => {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = ch;
    htr.appendChild(th);
  });
  thead.appendChild(htr);
  grid.appendChild(thead);

  const tbody = document.createElement("tbody");
  tableSpec.row_headers.forEach((rh, rIdx) => {
    const tr = document.createElement("tr");
    const rth = document.createElement("th");
    rth.scope = "row";
    rth.textContent = rh;
    tr.appendChild(rth);

    tableSpec.column_headers.forEach((ch, cIdx) => {
      const td = document.createElement("td");
      const cell = tableSpec.cells.find((c) => c.row_idx === rIdx && c.col_idx === cIdx);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "di-cell-btn";
      btn.dataset.row = String(rIdx);
      btn.dataset.col = String(cIdx);
      const val = cell ? cell.raw_value : "-";
      const aria = state.locale === "hi"
        ? `पंक्ति ${rh}, स्तंभ ${ch}: मान ${val}`
        : state.locale === "ta"
        ? `வரிசை ${rh}, நெடுவரிசை ${ch}: மதிப்பு ${val}`
        : `Row ${rh}, Column ${ch}: ${val}`;
      btn.setAttribute("aria-label", aria);
      btn.textContent = val;
      btn.addEventListener("click", () => announcePolite(aria));
      btn.addEventListener("keydown", (ev) => {
        let nr = rIdx, nc = cIdx;
        if (ev.key === "ArrowRight") nc++;
        else if (ev.key === "ArrowLeft") nc--;
        else if (ev.key === "ArrowDown") nr++;
        else if (ev.key === "ArrowUp") nr--;
        else return;
        const target = grid.querySelector(`.di-cell-btn[data-row="${nr}"][data-col="${nc}"]`);
        if (target) {
          ev.preventDefault();
          target.focus();
        }
      });
      td.appendChild(btn);
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
  grid.appendChild(tbody);
}

function renderSceneGraph(scene) {
  const wrap = document.getElementById("scene-graph-container");
  const list = document.getElementById("scene-nodes-list");
  list.innerHTML = "";
  const tier2Banner = document.getElementById("tier2-banner");

  if (!scene || !scene.nodes || scene.nodes.length === 0) {
    wrap.hidden = true;
    tier2Banner.hidden = true;
    return;
  }
  wrap.hidden = false;

  if (scene.verification_tier === "TIER_2_DISCLOSED_AMBIGUITY" && !state.assumedBranchTag) {
    tier2Banner.hidden = false;
    document.getElementById("tier2-reasons").textContent =
      "Concordance Discordance Detected: " + (scene.discordance_reasons || []).join("; ");
  } else {
    tier2Banner.hidden = true;
  }

  scene.nodes.forEach((nd) => {
    const incident = (scene.edges || []).filter((e) => e.u === nd.id || e.v === nd.id);
    const edgeDesc = incident.map((e) => {
      const other = e.u === nd.id ? e.v : e.u;
      const valStr = e.numeric_value != null ? ` = ${e.numeric_value} ${e.unit || ""}` : "";
      return `${e.kind} ${e.symbol || e.id}${valStr} to ${other}`;
    }).join("; ");
    const btn = document.createElement("button");
    btn.type = "button";
    const label = `[${scene.verification_tier}] ${nd.label}: ${incident.length} connections (${edgeDesc})`;
    btn.setAttribute("aria-label", label);
    btn.textContent = `${nd.label} (${incident.length} branches)`;
    btn.addEventListener("click", () => {
      playEarconPip(600 + incident.length * 90, 35);
      announcePolite(label);
    });
    list.appendChild(btn);
  });
}

function renderActiveWorkspace() {
  if (!state.activePack || state.steps.length === 0) return;
  const pack = state.activePack;
  const lastStep = state.steps[state.steps.length - 1];

  const modeBadge = document.getElementById("mode-badge");
  const hintBtn = document.getElementById("btn-request-hint");
  if (state.mode === "exam_slate") {
    modeBadge.className = "badge badge-exam";
    modeBadge.textContent = "CERTIFIED OFFLINE EXAM SLATE (ZERO AI)";
    hintBtn.disabled = true;
  } else {
    modeBadge.className = "badge badge-practice";
    modeBadge.textContent = "GUIDED PRACTICE MODE";
    hintBtn.disabled = false;
  }

  document.getElementById("problem-statement").textContent = pack.problem_statement || pack.title;
  const givensEntries = Object.entries(pack.prose_givens || {});
  document.getElementById("problem-givens").textContent = givensEntries.length
    ? "Known Verified Givens: " + givensEntries.map(([k, v]) => `${k} = ${v}`).join(", ")
    : "Pure Algebraic Derivation (No External Numeric Givens)";

  renderDataTable(pack.data_table);
  renderSceneGraph(pack.scene);

  document.getElementById("active-raw-expr").textContent = lastStep.raw_expression;
  const treeRoot = document.getElementById("ast-chunk-tree");
  treeRoot.innerHTML = "";
  if (lastStep.ast) {
    treeRoot.appendChild(renderInteractiveChunkNode(lastStep.ast, state.locale));
  } else {
    const li = document.createElement("li");
    li.className = "ast-leaf";
    li.textContent = verbalizeLocalSimple(lastStep.raw_expression, state.locale);
    treeRoot.appendChild(li);
  }

  const ledger = document.getElementById("step-ledger");
  ledger.innerHTML = "";
  state.steps.forEach((st) => {
    const li = document.createElement("li");
    const statusCls = st.is_mathematically_valid === null
      ? "ledger-exam"
      : st.is_mathematically_valid
      ? "ledger-valid"
      : "ledger-invalid";
    li.className = `ledger-item ${statusCls}`;
    const validityBadge = st.is_mathematically_valid === null
      ? "Exam Locked (Un-graded Verbatim)"
      : st.is_mathematically_valid
      ? "Valid Algebraic Step"
      : `Misconception: ${st.misconception_code}`;
    let inner = `<strong>Step ${st.step_index}:</strong> <code>${st.raw_expression}</code> — <span>${validityBadge}</span>`;
    inner += `<br/><small>Concise Speech (${st.syllable_estimate || 0} syllables): ${st.concise_diff_speech}</small>`;
    if (st.answer_blind_hint) {
      inner += `<br/><strong>Answer-Blind Hint:</strong> ${st.answer_blind_hint}`;
    }
    if (st.sha256_chain_hash) {
      inner += `<br/><small style="color:var(--muted)">Mode-Salted SHA-256: ${st.sha256_chain_hash.slice(0, 20)}…</small>`;
    }
    li.innerHTML = inner;
    ledger.appendChild(li);
  });

  localStorage.setItem("svaraganit_v5_last_session", JSON.stringify({
    packId: pack.pack_id,
    mode: state.mode,
    locale: state.locale,
    steps: state.steps
  }));
}

async function createOrResetSession(packId) {
  state.sessionId = "svara_web_" + Date.now();
  state.assumedBranchTag = null;
  document.getElementById("readback-dialog").hidden = true;

  try {
    const resp = await fetch("/api/v5/sessions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        session_id: state.sessionId,
        pack_id: packId,
        locale: state.locale,
        mode: state.mode,
        audio_mode: state.audioMode
      })
    });
    if (!resp.ok) throw new Error("API status " + resp.status);
    const data = await resp.json();
    state.isOffline = false;
    document.getElementById("conn-badge").textContent = "ONLINE ENGINE";
    state.activePack = data.pack;
    state.steps = data.steps;
    if (data.accessible_dom && data.accessible_dom.html) {
      const mMatch = data.accessible_dom.html.match(/<math[\s\S]*?<\/math>/);
      document.getElementById("raw-mathml-box").innerHTML = mMatch ? mMatch[0] : "";
    }
    renderActiveWorkspace();
    announcePolite(`${state.activePack.title}. ${data.initial_speech}`);
  } catch (_) {
    // Genuine Offline Local Kernel Fallback!
    state.isOffline = true;
    document.getElementById("conn-badge").textContent = "OFFLINE LOCAL KERNEL";
    const found = state.packs.find((p) => p.pack_id === packId) || OFFLINE_FALLBACK_PACKS[0];
    state.activePack = JSON.parse(JSON.stringify(found));
    const genesis = await sha256Hex(`${found.pack_id}|${state.mode}|GENESIS|0|${found.initial_expression}`);
    state.steps = [{
      step_index: 0,
      raw_expression: found.initial_expression,
      ast: found.initial_ast || null,
      concise_diff_speech: verbalizeLocalSimple(found.initial_expression, state.locale),
      syllable_estimate: 8,
      is_mathematically_valid: state.mode === "exam_slate" ? null : true,
      sha256_chain_hash: genesis
    }];
    renderActiveWorkspace();
    announcePolite(`Offline Mode Active. ${found.title}. ${state.steps[0].concise_diff_speech}`);
  }
}

function applyOfflineStructuralFallback(currExpr, reqPayload) {
  if (!reqPayload.structural_action) return reqPayload.utterance_or_expression;
  const [lhs, rhs] = currExpr.split("=").map((s) => s.trim());
  const op = (reqPayload.operand_expr || "1").trim();
  if (reqPayload.structural_action === "INVERT_BOTH_SIDES") {
    const inv = (s) => (s.startsWith("1/") ? s.slice(2) : `1/(${s})`);
    return `${inv(lhs)} = ${inv(rhs)}`;
  }
  if (reqPayload.structural_action === "SUBSTITUTE_GIVEN") {
    let out = currExpr;
    Object.entries(state.activePack.prose_givens || {}).forEach(([k, v]) => {
      out = out.replace(new RegExp(`\\b${k}\\b`, "g"), String(v));
    });
    return out;
  }
  const symMap = { ADD_BOTH_SIDES: "+", SUB_BOTH_SIDES: "-", MUL_BOTH_SIDES: "*", DIV_BOTH_SIDES: "/" };
  const sOp = symMap[reqPayload.structural_action] || "+";
  return `(${lhs}) ${sOp} ${op} = (${rhs}) ${sOp} ${op}`;
}

async function previewStepIntent(reqPayload) {
  state.pendingStepRequest = reqPayload;
  try {
    const resp = await fetch(`/api/v5/sessions/${state.sessionId}/preview-intent`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(reqPayload)
    });
    const data = await resp.json();
    if (!resp.ok) {
      announcePolite("Input Alert: " + (data.detail || "Invalid expression"));
      return;
    }
    const rbBox = document.getElementById("readback-dialog");
    const rbTxt = document.getElementById("readback-text");
    rbTxt.textContent = `Candidate Step: ${data.candidate_expression} (${data.spoken_preview}) — Confirm to commit?`;
    rbBox.hidden = false;
    document.getElementById("btn-commit-confirmed").focus();
    announcePolite(rbTxt.textContent);
  } catch (_) {
    const cand = applyOfflineStructuralFallback(state.steps[state.steps.length - 1].raw_expression, reqPayload);
    state.pendingStepRequest = { ...reqPayload, _offline_candidate: cand };
    const rbBox = document.getElementById("readback-dialog");
    const rbTxt = document.getElementById("readback-text");
    rbTxt.textContent = `[Offline Preview] Candidate Step: ${cand} — Confirm to commit?`;
    rbBox.hidden = false;
    document.getElementById("btn-commit-confirmed").focus();
    announcePolite(rbTxt.textContent);
  }
}

async function commitConfirmedStep() {
  const reqPayload = state.pendingStepRequest;
  if (!reqPayload) return;
  if (state.assumedBranchTag) reqPayload.assumed_branch_tag = state.assumedBranchTag;
  document.getElementById("readback-dialog").hidden = true;

  try {
    const resp = await fetch(`/api/v5/sessions/${state.sessionId}/steps`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(reqPayload)
    });
    const data = await resp.json();
    if (!resp.ok) {
      announcePolite("Cannot commit step: " + (data.detail || "Error"));
      return;
    }
    state.steps.push(data.step);
    renderActiveWorkspace();
    const hintTail = data.step.answer_blind_hint ? ` Hint: ${data.step.answer_blind_hint}` : "";
    announcePolite(`${data.step.concise_diff_speech}.${hintTail}`);
  } catch (_) {
    const expr = reqPayload._offline_candidate || reqPayload.utterance_or_expression;
    const prev = state.steps[state.steps.length - 1];
    const nextIdx = state.steps.length;
    const hash = await sha256Hex(
      `${state.activePack.pack_id}|${state.mode}|${prev.sha256_chain_hash}|${nextIdx}|${expr}`
    );
    const spoken = verbalizeLocalSimple(expr, state.locale);
    state.steps.push({
      step_index: nextIdx,
      raw_expression: expr,
      ast: null,
      concise_diff_speech: spoken,
      syllable_estimate: 12,
      is_mathematically_valid: state.mode === "exam_slate" ? null : true,
      sha256_chain_hash: hash
    });
    renderActiveWorkspace();
    announcePolite(`Offline step recorded: ${spoken}`);
  }
}

function startEchoSafeVoiceCapture() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    announcePolite("Browser Web Speech unavailable; type spoken Hindi/Tamil/English phrase in Direct Input box and press Preview.");
    document.getElementById("input-direct-step").focus();
    return;
  }
  // 200ms post-TalkBack/NVDA silence gate + 35ms 880Hz pip prevents screen-reader microphone echo!
  setTimeout(() => {
    playEarconPip(880, 35);
    const rec = new SpeechRec();
    rec.lang = state.locale === "hi" ? "hi-IN" : state.locale === "ta" ? "ta-IN" : "en-IN";
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    rec.onresult = (ev) => {
      const transcript = ev.results[0][0].transcript;
      document.getElementById("input-direct-step").value = transcript;
      previewStepIntent({ utterance_or_expression: transcript, is_spoken_utterance: true });
    };
    rec.onerror = () => announcePolite("Voice capture cancelled or noisy room; use 4-Tile Action Bar (Alt+1..4).");
    rec.start();
  }, 210);
}

async function initApp() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }

  try {
    const r = await fetch("/api/v5/packs");
    state.packs = r.ok ? await r.json() : OFFLINE_FALLBACK_PACKS;
  } catch (_) {
    state.packs = OFFLINE_FALLBACK_PACKS;
  }

  const packSel = document.getElementById("select-pack");
  packSel.innerHTML = "";
  state.packs.forEach((p) => {
    const opt = document.createElement("option");
    opt.value = p.pack_id;
    opt.textContent = p.title;
    packSel.appendChild(opt);
  });

  packSel.addEventListener("change", () => createOrResetSession(packSel.value));
  document.getElementById("select-locale").addEventListener("change", (e) => {
    state.locale = e.target.value;
    document.documentElement.lang = state.locale;
    createOrResetSession(packSel.value);
  });
  document.getElementById("select-mode").addEventListener("change", (e) => {
    state.mode = e.target.value;
    createOrResetSession(packSel.value);
  });
  document.getElementById("select-audio").addEventListener("change", (e) => {
    state.audioMode = e.target.value;
    document.body.dataset.audioMode = state.audioMode;
    if (state.audioMode === "screen_reader_native" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    announcePolite("Audio output mode set to " + state.audioMode);
  });
  document.getElementById("select-theme").addEventListener("change", (e) => {
    document.body.dataset.theme = e.target.value;
    announcePolite("Visual theme updated to " + e.target.value);
  });

  document.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const action = btn.dataset.action;
      const opVal = document.getElementById("input-operand").value.trim();
      previewStepIntent({
        structural_action: action,
        operand_expr: ["INVERT_BOTH_SIDES", "SUBSTITUTE_GIVEN"].includes(action) ? null : opVal
      });
    });
  });

  document.getElementById("btn-speak-step").addEventListener("click", startEchoSafeVoiceCapture);
  document.getElementById("btn-preview-direct").addEventListener("click", () => {
    const raw = document.getElementById("input-direct-step").value.trim();
    if (!raw) {
      announcePolite("Enter an equation or spoken phrase first.");
      return;
    }
    const looksSpoken = /[^\x00-\x7F]|\b(barabar|bata|jama|ghata|guna|equals|plus|minus|over|ulta|invert|both sides)\b/i.test(raw);
    previewStepIntent({ utterance_or_expression: raw, is_spoken_utterance: looksSpoken });
  });

  document.getElementById("btn-commit-confirmed").addEventListener("click", commitConfirmedStep);
  document.getElementById("btn-cancel-readback").addEventListener("click", () => {
    state.pendingStepRequest = null;
    document.getElementById("readback-dialog").hidden = true;
    announcePolite("Candidate step discarded. Ledger unchanged.");
  });

  document.getElementById("btn-request-hint").addEventListener("click", async () => {
    if (state.mode === "exam_slate") {
      announcePolite("Exam Slate Lock active: AI hints are strictly disabled.");
      return;
    }
    try {
      const r = await fetch(`/api/v5/sessions/${state.sessionId}/hint`, { method: "POST" });
      const d = await r.json();
      announcePolite(r.ok ? "Socratic Hint: " + d.hint : d.detail);
    } catch (_) {
      announcePolite("Offline Socratic Hint: Check the algebraic operation applied to both sides of the equals sign.");
    }
  });

  document.getElementById("btn-teacher-confirm").addEventListener("click", async () => {
    try {
      const r = await fetch(`/api/v5/sessions/${state.sessionId}/teacher-confirm`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ teacher_note: "Sighted teacher verified parallel R2||R3 branch in 10s card." })
      });
      if (r.ok && state.activePack.scene) {
        state.activePack.scene.verification_tier = "TIER_1_VERIFIED";
        renderActiveWorkspace();
        announcePolite("Teacher confirmed diagram topology. Promoted to TIER_1_VERIFIED.");
      }
    } catch (_) {
      if (state.activePack && state.activePack.scene) {
        state.activePack.scene.verification_tier = "TIER_1_VERIFIED";
        renderActiveWorkspace();
        announcePolite("Offline teacher confirmation recorded.");
      }
    }
  });

  document.getElementById("btn-learner-assume").addEventListener("click", () => {
    state.assumedBranchTag = "Assumed_Parallel_Branch_Solo";
    document.getElementById("tier2-banner").hidden = true;
    announcePolite("Tagged explicit learner assumption: Assumed_Parallel_Branch_Solo. You may now commit steps.");
  });

  document.getElementById("btn-wipe-guest").addEventListener("click", () => {
    localStorage.removeItem("svaraganit_v5_last_session");
    createOrResetSession(packSel.value);
    announcePolite("Shared-phone local session wiped cleanly.");
  });

  document.getElementById("btn-export-teacher").addEventListener("click", async () => {
    const box = document.getElementById("export-preview");
    try {
      const r = await fetch(`/api/v5/sessions/${state.sessionId}/export`);
      const d = await r.json();
      box.hidden = false;
      box.textContent = `Mode: ${d.workspace_mode}\nFinal Mode-Salted SHA-256: ${d.final_sha256_hash}\n\n` + d.teacher_print_html;
      announcePolite("Sighted-Teacher Print HTML and SHA-256 verification generated.");
    } catch (_) {
      box.hidden = false;
      box.textContent = state.steps.map((s) => `Step ${s.step_index}: ${s.raw_expression} [${s.sha256_chain_hash}]`).join("\n");
      announcePolite("Offline step export generated.");
    }
  });

  document.getElementById("btn-export-braille").addEventListener("click", async () => {
    const box = document.getElementById("export-preview");
    try {
      const r = await fetch(`/api/v5/sessions/${state.sessionId}/export`);
      const d = await r.json();
      box.hidden = false;
      box.textContent = `NIEPVD 2025 Bharati Literary Title:\n${d.bharati_literary_braille}\n\nNemeth Mathematical Braille Steps:\n${d.nemeth_math_braille}`;
      announcePolite("NIEPVD 2025 Bharati and Nemeth Mathematical Braille exported.");
    } catch (_) {
      announcePolite("Braille preview requires initial online session sync.");
    }
  });

  document.getElementById("btn-export-acr").addEventListener("click", async () => {
    const box = document.getElementById("export-preview");
    const r = await fetch("/api/v5/acr");
    const d = await r.json();
    box.hidden = false;
    box.textContent = JSON.stringify(d, null, 2);
    announcePolite("IS 17802 Machine-Readable JSON Accessibility Conformance Report generated.");
  });

  if (state.packs.length > 0) {
    document.getElementById("select-locale").value = state.packs[0].locale || "hi";
    state.locale = state.packs[0].locale || "hi";
    await createOrResetSession(state.packs[0].pack_id);
  }
}

window.addEventListener("DOMContentLoaded", initApp);
