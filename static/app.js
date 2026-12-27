/* Offline 3-Panel Dark UI for Local RAG Assistant */
(function () {
  "use strict";

  const USER_AVATAR_SVG = `
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
      <circle cx="12" cy="7" r="4"/>
    </svg>`;

  const BOT_AVATAR_SVG = `
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <rect x="4" y="6" width="16" height="12" rx="3"/>
      <path d="M12 6V3"/>
      <circle cx="12" cy="2.5" r="1"/>
      <circle cx="9" cy="11.5" r="1.1" fill="currentColor"/>
      <circle cx="15" cy="11.5" r="1.1" fill="currentColor"/>
      <path d="M8.5 15h7"/>
      <path d="M2 10v4M22 10v4"/>
    </svg>`;

  const state = {
    chats: [],
    activeChatId: null,
    streaming: false,
    pdfMeta: { total_pages: 157, pages: [] },
    zoom: 1.0,
    citedPages: [],
    highlightToken: "",
    cycleIndex: 0,
    openMenuChatId: null,
    renamingChatId: null,
  };

  // DOM refs
  const el = {
    topbarRam: document.getElementById("topbarRam"),
    retrievalMethod: document.getElementById("retrievalMethod"),
    groundingToggle: document.getElementById("groundingToggle"),
    newChatBtn: document.getElementById("newChatBtn"),
    chatList: document.getElementById("chatList"),
    indexFooter: document.getElementById("indexFooter"),
    activeChatTitle: document.getElementById("activeChatTitle"),
    chatSubtitle: document.getElementById("chatSubtitle"),
    summarizeBtn: document.getElementById("summarizeBtn"),
    summaryBanner: document.getElementById("summaryBanner"),
    summaryContent: document.getElementById("summaryContent"),
    closeSummaryBtn: document.getElementById("closeSummaryBtn"),
    chatFeed: document.getElementById("chatFeed"),
    composerForm: document.getElementById("composerForm"),
    queryInput: document.getElementById("queryInput"),
    sendBtn: document.getElementById("sendBtn"),
    pdfTotalPagesLabel: document.getElementById("pdfTotalPagesLabel"),
    pdfTotalCount: document.getElementById("pdfTotalCount"),
    pageInput: document.getElementById("pageInput"),
    zoomOutBtn: document.getElementById("zoomOutBtn"),
    zoomInBtn: document.getElementById("zoomInBtn"),
    zoomLabel: document.getElementById("zoomLabel"),
    citationsPillBtn: document.getElementById("citationsPillBtn"),
    thumbRail: document.getElementById("thumbRail"),
    pdfScroller: document.getElementById("pdfScroller"),
    markerRail: document.getElementById("markerRail"),
  };

  let pageObserver = null;
  let scrollSpyTicking = false;
  let activePopover = null;

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderMarkdown(text) {
    const escaped = escapeHtml(text);
    const lines = escaped.split(/\r?\n/);
    const out = [];
    let listType = null;

    const closeList = () => {
      if (listType) {
        out.push(listType === "ul" ? "</ul>" : "</ol>");
        listType = null;
      }
    };

    const inlineFormat = (s) =>
      s
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
        .replace(/\*([^*]+)\*/g, "<em>$1</em>");

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) {
        closeList();
        continue;
      }
      const ulMatch = line.match(/^[-*•]\s+(.*)$/);
      const olMatch = line.match(/^\d+\.\s+(.*)$/);
      if (ulMatch) {
        if (listType !== "ul") {
          closeList();
          out.push("<ul>");
          listType = "ul";
        }
        out.push(`<li>${inlineFormat(ulMatch[1])}</li>`);
      } else if (olMatch) {
        if (listType !== "ol") {
          closeList();
          out.push("<ol>");
          listType = "ol";
        }
        out.push(`<li>${inlineFormat(olMatch[1])}</li>`);
      } else {
        closeList();
        out.push(`<p>${inlineFormat(line)}</p>`);
      }
    }
    closeList();
    return out.join("");
  }

  async function apiJson(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      ...opts,
    });
    if (!res.ok) {
      const txt = await res.text();
      throw new Error(txt || `HTTP ${res.status}`);
    }
    return res.json();
  }

  function closePopover() {
    if (activePopover) {
      activePopover.remove();
      activePopover = null;
    }
    state.openMenuChatId = null;
  }

  document.addEventListener("click", (e) => {
    if (activePopover && !activePopover.contains(e.target) && !e.target.closest(".chat-menu-btn")) {
      closePopover();
    }
  });

  function renderChatList() {
    el.chatList.innerHTML = "";
    for (const chat of state.chats) {
      const row = document.createElement("div");
      row.className = `chat-row ${chat.id === state.activeChatId ? "active" : ""}`;
      row.setAttribute("role", "listitem");

      if (state.renamingChatId === chat.id) {
        const inp = document.createElement("input");
        inp.type = "text";
        inp.className = "chat-rename-input";
        inp.value = chat.title;
        inp.addEventListener("click", (ev) => ev.stopPropagation());
        const commit = async () => {
          const nextTitle = inp.value.trim() || chat.title;
          state.renamingChatId = null;
          if (nextTitle !== chat.title) {
            await apiJson(`/api/chats/${chat.id}`, {
              method: "PATCH",
              body: JSON.stringify({ title: nextTitle }),
            });
            chat.title = nextTitle;
          }
          renderChatList();
          renderActiveHeader();
        };
        inp.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter") {
            ev.preventDefault();
            commit();
          } else if (ev.key === "Escape") {
            state.renamingChatId = null;
            renderChatList();
          }
        });
        inp.addEventListener("blur", commit);
        row.appendChild(inp);
        el.chatList.appendChild(row);
        setTimeout(() => {
          inp.focus();
          inp.select();
        }, 0);
        continue;
      }

      const titleSpan = document.createElement("span");
      titleSpan.className = "chat-row-title";
      titleSpan.textContent = chat.title;
      row.appendChild(titleSpan);

      const menuBtn = document.createElement("button");
      menuBtn.type = "button";
      menuBtn.className = "chat-menu-btn";
      menuBtn.textContent = "⋮";
      menuBtn.title = "Chat options";
      menuBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        openChatMenu(chat, menuBtn);
      });
      row.appendChild(menuBtn);

      row.addEventListener("click", () => selectChat(chat.id));
      el.chatList.appendChild(row);
    }
  }

  function openChatMenu(chat, anchorEl) {
    closePopover();
    state.openMenuChatId = chat.id;
    const rect = anchorEl.getBoundingClientRect();
    const pop = document.createElement("div");
    pop.className = "chat-popover";
    pop.style.top = `${rect.bottom + 4}px`;
    pop.style.left = `${Math.min(rect.left, window.innerWidth - 130)}px`;

    const renameBtn = document.createElement("button");
    renameBtn.type = "button";
    renameBtn.textContent = "Rename";
    renameBtn.addEventListener("click", () => {
      closePopover();
      state.renamingChatId = chat.id;
      renderChatList();
    });

    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.className = "danger";
    delBtn.textContent = "Delete";
    delBtn.addEventListener("click", async () => {
      closePopover();
      await deleteChat(chat.id);
    });

    pop.appendChild(renameBtn);
    pop.appendChild(delBtn);
    document.body.appendChild(pop);
    activePopover = pop;
  }

  function getActiveChat() {
    return state.chats.find((c) => c.id === state.activeChatId) || null;
  }

  function renderActiveHeader() {
    const chat = getActiveChat();
    el.activeChatTitle.textContent = `# ${chat ? chat.title : "New Chat"}`;
    el.chatSubtitle.textContent = `Connected to CS (AIDS).pdf (${state.pdfMeta.total_pages} pages)`;
  }

  function createMessageNode(msg) {
    const row = document.createElement("div");
    row.className = `msg-row ${msg.role}`;

    const avatar = document.createElement("div");
    avatar.className = `avatar ${msg.role === "user" ? "user-avatar" : "bot-avatar"}`;
    avatar.innerHTML = msg.role === "user" ? USER_AVATAR_SVG : BOT_AVATAR_SVG;

    const bubble = document.createElement("div");
    bubble.className = "bubble";

    if (msg.role === "user") {
      bubble.textContent = msg.content;
    } else {
      updateAssistantBubble(bubble, msg);
    }

    row.appendChild(avatar);
    row.appendChild(bubble);
    return row;
  }

  function updateAssistantBubble(bubble, msg) {
    bubble.innerHTML = "";

    if (msg.abstained) {
      const alert = document.createElement("div");
      alert.className = "guardrail-alert";
      alert.innerHTML = `<strong>Grounding Guardrail:</strong> Exact answer not found in the curriculum document.`;
      bubble.appendChild(alert);
    }

    const body = document.createElement("div");
    if (!msg.content && msg.pending) {
      body.innerHTML = `<span class="typing-pulse">Retrieving &amp; thinking locally with phi4-mini...</span>`;
    } else {
      body.innerHTML = renderMarkdown(msg.content);
    }
    bubble.appendChild(body);

    const pages = msg.citations || [];
    if (!msg.pending || pages.length > 0) {
      const footer = document.createElement("div");
      footer.className = "bubble-footer";

      const statsText = msg.pending
        ? `Retrieving done (${msg.retrieval_time_s ?? "--"}s) | Streaming tokens... | Citations:`
        : `⏱ ${msg.latency_s ?? "--"}s latency | Peak RAM: ${msg.peak_ram_gb ?? "--"} GB | Citations:`;

      const span = document.createElement("span");
      span.textContent = statsText;
      footer.appendChild(span);

      for (const p of pages) {
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "cite-chip";
        chip.textContent = `Page ${p}`;
        chip.addEventListener("click", () => jumpToPage(p));
        footer.appendChild(chip);
      }
      bubble.appendChild(footer);
    }
  }

  function renderFeed() {
    el.chatFeed.innerHTML = "";
    const chat = getActiveChat();
    if (!chat || chat.messages.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.innerHTML = `
        <h2>On-Device Curriculum Assistant</h2>
        <p>Ask any question about the 157-page AICTE B.Tech CSE (AI&amp;DS) syllabus. Citations highlight live in the right PDF panel.</p>
        <div class="prompt-chips">
          <button type="button" class="prompt-chip" data-q="summarize semester 4 syllabus">Summarize Semester 4 syllabus</button>
          <button type="button" class="prompt-chip" data-q="What are the three mandatory audit courses and their semesters?">Audit courses list</button>
          <button type="button" class="prompt-chip" data-q="What minimum attendance percentage is required to avoid FR?">Attendance % trap</button>
        </div>
      `;
      empty.querySelectorAll(".prompt-chip").forEach((btn) => {
        btn.addEventListener("click", () => {
          el.queryInput.value = btn.getAttribute("data-q");
          el.composerForm.requestSubmit();
        });
      });
      el.chatFeed.appendChild(empty);
      return;
    }

    for (const msg of chat.messages) {
      el.chatFeed.appendChild(createMessageNode(msg));
    }
    el.chatFeed.scrollTop = el.chatFeed.scrollHeight;
  }

  async function selectChat(chatId) {
    const chat = state.chats.find((c) => c.id === chatId);
    if (!chat) return;
    state.activeChatId = chatId;
    el.summaryBanner.classList.add("hidden");
    renderChatList();
    renderActiveHeader();
    renderFeed();

    // Restore last assistant citations in the PDF viewer
    const lastBot = [...chat.messages].reverse().find((m) => m.role === "assistant" && m.citations?.length);
    if (lastBot) {
      applyCitations(lastBot.citations, lastBot.hl_id || "", false);
    } else {
      applyCitations([], "", false);
    }
  }

  async function createNewChat() {
    const chat = await apiJson("/api/chats", { method: "POST" });
    state.chats.unshift(chat);
    state.activeChatId = chat.id;
    el.summaryBanner.classList.add("hidden");
    renderChatList();
    renderActiveHeader();
    renderFeed();
    applyCitations([], "", false);
    el.queryInput.focus();
  }

  async function deleteChat(chatId) {
    await apiJson(`/api/chats/${chatId}`, { method: "DELETE" });
    state.chats = state.chats.filter((c) => c.id !== chatId);
    if (state.chats.length === 0) {
      await createNewChat();
      return;
    }
    if (state.activeChatId === chatId) {
      await selectChat(state.chats[0].id);
    } else {
      renderChatList();
    }
  }

  /* -------- Right 157-Page PDF Panel -------- */
  function pageUrl(pageNum, hlToken) {
    return hlToken ? `/api/pdf/page/${pageNum}?hl=${encodeURIComponent(hlToken)}` : `/api/pdf/page/${pageNum}`;
  }

  function thumbUrl(pageNum, hlToken) {
    return hlToken ? `/api/pdf/thumb/${pageNum}?hl=${encodeURIComponent(hlToken)}` : `/api/pdf/thumb/${pageNum}`;
  }

  function buildPdfViewer(meta) {
    state.pdfMeta = meta;
    el.pdfTotalPagesLabel.textContent = meta.total_pages;
    el.pdfTotalCount.textContent = meta.total_pages;
    el.pageInput.max = meta.total_pages;
    el.pdfScroller.innerHTML = "";

    if (pageObserver) {
      pageObserver.disconnect();
    }

    pageObserver = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          const slot = entry.target;
          const img = slot.querySelector("img.pdf-page-img");
          const pageNum = Number(slot.dataset.page);
          const desiredSrc = pageUrl(pageNum, state.citedPages.includes(pageNum) ? state.highlightToken : "");
          if (img && img.dataset.loadedSrc !== desiredSrc) {
            img.src = desiredSrc;
            img.dataset.loadedSrc = desiredSrc;
          }
        }
      },
      { root: el.pdfScroller, rootMargin: "650px 0px" }
    );

    for (const pInfo of meta.pages) {
      const slot = document.createElement("div");
      slot.className = "pdf-page-slot";
      slot.dataset.page = String(pInfo.page);
      slot.dataset.ratio = String(pInfo.height / Math.max(1, pInfo.width));

      const badge = document.createElement("div");
      badge.className = "pdf-page-badge";
      badge.textContent = pInfo.page === 1 ? "PDF p.1 (Cover)" : `PDF p.${pInfo.page} (Doc p.${pInfo.page - 1})`;

      const img = document.createElement("img");
      img.className = "pdf-page-img";
      img.alt = `PDF Page ${pInfo.page}`;
      img.decoding = "async";

      slot.appendChild(badge);
      slot.appendChild(img);
      el.pdfScroller.appendChild(slot);
      pageObserver.observe(slot);
    }

    applyZoom();
  }

  function applyZoom() {
    const baseWidth = Math.max(260, el.pdfScroller.clientWidth - 34);
    const targetW = Math.round(baseWidth * state.zoom);
    el.zoomLabel.textContent = `${Math.round(state.zoom * 100)}%`;

    const slots = el.pdfScroller.querySelectorAll(".pdf-page-slot");
    for (const slot of slots) {
      const ratio = Number(slot.dataset.ratio || 1.414);
      slot.style.width = `${targetW}px`;
      slot.style.height = `${Math.round(targetW * ratio)}px`;
    }
  }

  function applyCitations(pages, hlToken, autoScroll) {
    state.citedPages = Array.isArray(pages) ? pages : [];
    state.highlightToken = hlToken || "";
    state.cycleIndex = 0;

    el.citationsPillBtn.textContent = `${state.citedPages.length} Active Citation${state.citedPages.length === 1 ? "" : "s"} Highlighted`;

    // Update center slots (borders, badges, and refresh highlighted image if visible/loaded)
    const slots = el.pdfScroller.querySelectorAll(".pdf-page-slot");
    for (const slot of slots) {
      const pNum = Number(slot.dataset.page);
      const isCited = state.citedPages.includes(pNum);
      slot.classList.toggle("cited", isCited);

      const badge = slot.querySelector(".pdf-page-badge");
      if (badge) {
        const printed = pNum > 1 ? `Printed p. ${pNum - 1}` : "Cover";
        badge.textContent = isCited
          ? `📌 CITED — Page ${pNum} (${printed})`
          : pNum === 1
          ? "PDF p.1 (Cover)"
          : `PDF p.${pNum} (Doc p.${pNum - 1})`;
      }

      const img = slot.querySelector("img.pdf-page-img");
      if (img && img.dataset.loadedSrc) {
        const want = pageUrl(pNum, isCited ? state.highlightToken : "");
        if (img.dataset.loadedSrc !== want) {
          img.src = want;
          img.dataset.loadedSrc = want;
        }
      }
    }

    // Update Sub-column 1: Left Cited Thumbnails Rail
    el.thumbRail.innerHTML = "";
    if (state.citedPages.length === 0) {
      el.thumbRail.innerHTML = `<div class="thumb-empty">No active citations</div>`;
    } else {
      for (const pNum of state.citedPages) {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "thumb-card";
        card.innerHTML = `<img src="${thumbUrl(pNum, state.highlightToken)}" alt="P. ${pNum}" /><span>P. ${pNum}</span>`;
        card.addEventListener("click", () => jumpToPage(pNum));
        el.thumbRail.appendChild(card);
      }
    }

    // Update Sub-column 3: Right Edge Marker Rail
    el.markerRail.innerHTML = "";
    const total = Math.max(1, state.pdfMeta.total_pages);
    for (const pNum of state.citedPages) {
      const pill = document.createElement("button");
      pill.type = "button";
      pill.className = "marker-pill";
      const pct = Math.min(96, Math.max(4, ((pNum - 0.5) / total) * 100));
      pill.style.top = `${pct}%`;
      pill.textContent = `• P.${pNum}`;
      pill.title = `Jump to PDF Page ${pNum}`;
      pill.addEventListener("click", () => jumpToPage(pNum));
      el.markerRail.appendChild(pill);
    }

    if (autoScroll && state.citedPages.length > 0) {
      jumpToPage(state.citedPages[0]);
    }
  }

  function jumpToPage(pageNum) {
    const p = Math.max(1, Math.min(state.pdfMeta.total_pages, Number(pageNum) || 1));
    const slot = el.pdfScroller.querySelector(`.pdf-page-slot[data-page="${p}"]`);
    if (!slot) return;
    el.pageInput.value = String(p);
    // Ensure image loads right away
    const img = slot.querySelector("img.pdf-page-img");
    const want = pageUrl(p, state.citedPages.includes(p) ? state.highlightToken : "");
    if (img && img.dataset.loadedSrc !== want) {
      img.src = want;
      img.dataset.loadedSrc = want;
    }
    slot.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  el.pdfScroller.addEventListener("scroll", () => {
    if (scrollSpyTicking) return;
    scrollSpyTicking = true;
    requestAnimationFrame(() => {
      scrollSpyTicking = false;
      const scrollerTop = el.pdfScroller.getBoundingClientRect().top;
      let closestPage = 1;
      let bestDist = Infinity;
      const slots = el.pdfScroller.querySelectorAll(".pdf-page-slot");
      for (const slot of slots) {
        const dist = Math.abs(slot.getBoundingClientRect().top - scrollerTop);
        if (dist < bestDist) {
          bestDist = dist;
          closestPage = Number(slot.dataset.page);
        }
      }
      el.pageInput.value = String(closestPage);
    });
  });

  el.pageInput.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      ev.preventDefault();
      jumpToPage(el.pageInput.value);
    }
  });

  el.zoomOutBtn.addEventListener("click", () => {
    state.zoom = Math.max(0.6, Math.round((state.zoom - 0.15) * 100) / 100);
    applyZoom();
  });

  el.zoomInBtn.addEventListener("click", () => {
    state.zoom = Math.min(1.8, Math.round((state.zoom + 0.15) * 100) / 100);
    applyZoom();
  });

  el.citationsPillBtn.addEventListener("click", () => {
    if (state.citedPages.length === 0) return;
    const p = state.citedPages[state.cycleIndex % state.citedPages.length];
    state.cycleIndex += 1;
    jumpToPage(p);
  });

  window.addEventListener("resize", () => applyZoom());

  /* -------- Streaming Ask & Summary -------- */
  async function handleAsk(question) {
    if (state.streaming || !question.trim()) return;
    let chat = getActiveChat();
    if (!chat) {
      await createNewChat();
      chat = getActiveChat();
    }

    state.streaming = true;
    el.sendBtn.disabled = true;
    el.queryInput.value = "";

    const userMsg = { role: "user", content: question };
    const botMsg = {
      role: "assistant",
      content: "",
      citations: [],
      hl_id: "",
      abstained: false,
      pending: true,
    };
    chat.messages.push(userMsg, botMsg);

    // Replace empty state or append both nodes
    if (el.chatFeed.querySelector(".empty-state")) {
      renderFeed();
    } else {
      el.chatFeed.appendChild(createMessageNode(userMsg));
      el.chatFeed.appendChild(createMessageNode(botMsg));
      el.chatFeed.scrollTop = el.chatFeed.scrollHeight;
    }

    const botBubble = el.chatFeed.lastElementChild.querySelector(".bubble");

    try {
      const response = await fetch(`/api/chats/${chat.id}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          retrieval_mode: el.retrievalMethod.value,
          grounding: el.groundingToggle.checked,
        }),
      });
      if (!response.ok || !response.body) {
        throw new Error(`HTTP ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const frames = buffer.split("\n\n");
        buffer = frames.pop() || "";

        for (const frame of frames) {
          if (!frame.trim()) continue;
          let eventName = "message";
          let dataLine = "";
          for (const line of frame.split("\n")) {
            if (line.startsWith("event:")) eventName = line.slice(6).trim();
            else if (line.startsWith("data:")) dataLine += line.slice(5).trim();
          }
          if (!dataLine) continue;
          const payload = JSON.parse(dataLine);

          if (eventName === "citations") {
            botMsg.citations = payload.pages || [];
            botMsg.hl_id = payload.hl_id || "";
            botMsg.retrieval_time_s = payload.retrieval_time_s;
            if (payload.chat_title && chat.title !== payload.chat_title) {
              chat.title = payload.chat_title;
              renderChatList();
              renderActiveHeader();
            }
            updateAssistantBubble(botBubble, botMsg);
            applyCitations(botMsg.citations, botMsg.hl_id, true);
          } else if (eventName === "token") {
            botMsg.content += payload.delta || "";
            updateAssistantBubble(botBubble, botMsg);
            el.chatFeed.scrollTop = el.chatFeed.scrollHeight;
          } else if (eventName === "done") {
            botMsg.pending = false;
            botMsg.abstained = Boolean(payload.abstained);
            botMsg.latency_s = payload.latency_s;
            botMsg.peak_ram_gb = payload.peak_ram_gb;
            if (Array.isArray(payload.cited_pages) && payload.cited_pages.length > 0) {
              // Keep all retrieved pages available, or preserve ordered citations
              botMsg.citations = payload.pages || botMsg.citations;
            }
            updateAssistantBubble(botBubble, botMsg);
            el.topbarRam.textContent = `RAM: ${payload.peak_ram_gb} GB`;
            el.chatFeed.scrollTop = el.chatFeed.scrollHeight;
          } else if (eventName === "error") {
            botMsg.pending = false;
            botMsg.content = `Error: ${payload.detail || "Local inference failed."}`;
            updateAssistantBubble(botBubble, botMsg);
          }
        }
      }
    } catch (err) {
      botMsg.pending = false;
      botMsg.content = `Error: ${err.message}`;
      updateAssistantBubble(botBubble, botMsg);
    } finally {
      state.streaming = false;
      el.sendBtn.disabled = false;
      el.queryInput.focus();
    }
  }

  el.composerForm.addEventListener("submit", (ev) => {
    ev.preventDefault();
    handleAsk(el.queryInput.value);
  });

  el.newChatBtn.addEventListener("click", createNewChat);

  el.summarizeBtn.addEventListener("click", async () => {
    const chat = getActiveChat();
    if (!chat || chat.messages.length === 0) return;
    el.summarizeBtn.disabled = true;
    el.summarizeBtn.textContent = "Summarizing...";
    try {
      const data = await apiJson(`/api/chats/${chat.id}/summary`, { method: "POST" });
      el.summaryContent.innerHTML = renderMarkdown(data.summary || "No summary produced.");
      el.summaryBanner.classList.remove("hidden");
    } catch (err) {
      el.summaryContent.textContent = `Could not summarize chat: ${err.message}`;
      el.summaryBanner.classList.remove("hidden");
    } finally {
      el.summarizeBtn.disabled = false;
      el.summarizeBtn.textContent = "Chat Summary";
    }
  });

  el.closeSummaryBtn.addEventListener("click", () => {
    el.summaryBanner.classList.add("hidden");
  });

  async function init() {
    try {
      const [health, meta, chats] = await Promise.all([
        apiJson("/api/health"),
        apiJson("/api/pdf/meta"),
        apiJson("/api/chats"),
      ]);
      el.indexFooter.textContent = `Local Index: Hybrid + Reranker | ${meta.total_pages} Pages (${health.total_chunks} Chunks)`;
      if (health.ram_gb !== undefined) {
        el.topbarRam.textContent = `RAM: ${health.ram_gb} GB`;
      }
      buildPdfViewer(meta);
      state.chats = chats;
      if (state.chats.length === 0) {
        await createNewChat();
      } else {
        await selectChat(state.chats[0].id);
      }
    } catch (err) {
      el.chatFeed.innerHTML = `<div class="empty-state"><h2>Startup Error</h2><p>${escapeHtml(err.message)}</p></div>`;
    }
  }

  init();
})();
