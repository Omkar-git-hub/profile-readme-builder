(() => {
  const state = { profile: null, dirty: false };

  const $ = (id) => document.getElementById(id);
  const splitCsv = (val) => val.split(",").map((s) => s.trim()).filter(Boolean);
  const joinCsv = (arr) => (Array.isArray(arr) ? arr.join(", ") : "");

  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    setTimeout(() => el.classList.add("hidden"), 3200);
  }

  function setStatus(valid, errors = []) {
    const badge = $("validation-status");
    const errList = $("error-list");
    errList.innerHTML = "";
    if (valid) {
      badge.textContent = "Valid";
      badge.className = "status status-ok";
    } else {
      badge.textContent = `${errors.length || 1} Error(s)`;
      badge.className = "status status-err";
      errors.forEach((e) => {
        const li = document.createElement("li");
        li.textContent = `${e.field}: ${e.message}`;
        errList.appendChild(li);
      });
    }
  }

  function populateForm(p) {
    $("f-name").value = p.basic?.name || "";
    $("f-username").value = p.basic?.github_username || "";
    $("f-title").value = p.basic?.professional_title || "";
    $("f-bio").value = p.basic?.bio || "";
    $("f-location").value = p.basic?.location || "";
    $("f-avatar").value = p.basic?.avatar_url || "";
    $("f-intro").value = p.basic?.introduction || "";

    $("f-about-heading").value = p.about?.heading || "About Me";
    $("f-about-desc").value = p.about?.description || "";
    $("f-about-custom").value = p.about?.custom_content || "";

    $("f-sk-lang").value = joinCsv(p.skills?.programming_languages);
    $("f-sk-fw").value = joinCsv(p.skills?.frameworks);
    $("f-sk-lib").value = joinCsv(p.skills?.libraries);
    $("f-sk-tools").value = joinCsv(p.skills?.tools);
    $("f-sk-plat").value = joinCsv(p.skills?.platforms);
    $("f-sk-db").value = joinCsv(p.skills?.databases);
    $("f-sk-tech").value = joinCsv(p.skills?.technologies);

    $("f-soc-gh").value = p.social?.github || "";
    $("f-soc-li").value = p.social?.linkedin || "";
    $("f-soc-port").value = p.social?.portfolio || "";
    $("f-soc-web").value = p.social?.personal_website || "";

    $("theme-select").value = p.display?.theme || "dark-professional";
    renderSectionList();
  }

  function collectFormIntoProfile() {
    const p = state.profile;
    p.basic = {
      ...p.basic,
      name: $("f-name").value,
      github_username: $("f-username").value,
      professional_title: $("f-title").value || null,
      bio: $("f-bio").value || null,
      location: $("f-location").value || null,
      avatar_url: $("f-avatar").value || null,
      introduction: $("f-intro").value || null,
    };
    p.about = {
      ...p.about,
      heading: $("f-about-heading").value || "About Me",
      description: $("f-about-desc").value || null,
      custom_content: $("f-about-custom").value || null,
    };
    p.skills = {
      programming_languages: splitCsv($("f-sk-lang").value),
      frameworks: splitCsv($("f-sk-fw").value),
      libraries: splitCsv($("f-sk-lib").value),
      tools: splitCsv($("f-sk-tools").value),
      platforms: splitCsv($("f-sk-plat").value),
      databases: splitCsv($("f-sk-db").value),
      technologies: splitCsv($("f-sk-tech").value),
    };
    p.social = {
      ...p.social,
      github: $("f-soc-gh").value || null,
      linkedin: $("f-soc-li").value || null,
      portfolio: $("f-soc-port").value || null,
      personal_website: $("f-soc-web").value || null,
    };
    p.display.theme = $("theme-select").value;
    return p;
  }

  function renderSectionList() {
    const list = $("section-list");
    list.innerHTML = "";
    const order = state.profile.display?.section_ordering || [];
    const vis = state.profile.display?.section_visibility || {};

    order.forEach((id, idx) => {
      const li = document.createElement("li");
      li.className = "section-item";
      const label = document.createElement("label");
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = vis[id] !== false;
      cb.addEventListener("change", async () => {
        state.profile.display.section_visibility[id] = cb.checked;
        state.dirty = true;
        await refreshPreview();
      });
      label.append(cb, ` ${id}`);

      const btns = document.createElement("div");
      const up = document.createElement("button");
      up.type = "button";
      up.className = "btn";
      up.textContent = "↑";
      up.disabled = idx === 0;
      up.addEventListener("click", async () => {
        [order[idx - 1], order[idx]] = [order[idx], order[idx - 1]];
        state.dirty = true;
        renderSectionList();
        await refreshPreview();
      });
      const down = document.createElement("button");
      down.type = "button";
      down.className = "btn";
      down.textContent = "↓";
      down.disabled = idx === order.length - 1;
      down.addEventListener("click", async () => {
        [order[idx + 1], order[idx]] = [order[idx], order[idx + 1]];
        state.dirty = true;
        renderSectionList();
        await refreshPreview();
      });
      btns.append(up, down);
      li.append(label, btns);
      list.appendChild(li);
    });
  }

  function renderVisualPreview(markdown, assetsSvg) {
    let html = markdown.replace(/<!--[\s\S]*?-->/g, "");
    // Inline generated local SVGs in place of <img src="assets/..." ... />
    html = html.replace(/<img\s+[^>]*src="(assets\/[^"]+)"[^>]*\/?>/gi, (_, path) => {
      return assetsSvg && assetsSvg[path] ? `<div class="svg-box">${assetsSvg[path]}</div>` : "";
    });
    // Render fenced code blocks
    html = html.replace(/```[a-zA-Z0-9_-]*\n([\s\S]*?)```/g, (_, code) => {
      const escaped = code.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
      return `<pre class="raw-markdown"><code>${escaped}</code></pre>`;
    });
    // Render Markdown headings, blockquotes, links, bold, inline code
    html = html
      .replace(/^### (.+)$/gm, "<h3>$1</h3>")
      .replace(/^## (.+)$/gm, "<h2>$1</h2>")
      .replace(/^# (.+)$/gm, "<h1>$1</h1>")
      .replace(/^> (.+)$/gm, "<blockquote>$1</blockquote>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\[([^\]]+)\]\((https?:\/\/[^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    return html;
  }

  async function refreshPreview() {
    const res = await fetch("/api/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile: state.profile }),
    });
    if (!res.ok) {
      const err = await res.json();
      setStatus(false, Array.isArray(err.detail) ? err.detail : [{ field: "profile", message: "Invalid input" }]);
      return;
    }
    const data = await res.json();
    setStatus(true);
    $("svg-banner-container").innerHTML = "";
    $("svg-stats-container").innerHTML = "";
    $("markdown-preview").innerHTML = renderVisualPreview(data.markdown, data.assets_svg || {});
    $("raw-markdown").textContent = data.markdown;
  }

  async function init() {
    const res = await fetch("/api/profile");
    const data = await res.json();
    state.profile = data.profile;
    $("yaml-editor").value = data.yaml_text;
    populateForm(state.profile);
    await refreshPreview();
  }

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab, .tab-panel").forEach((el) => el.classList.remove("active"));
      btn.classList.add("active");
      $(`tab-${btn.dataset.tab}`).classList.add("active");
    });
  });

  document.querySelectorAll(".ptab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".ptab, .ptab-panel").forEach((el) => el.classList.remove("active"));
      btn.classList.add("active");
      $(`ptab-${btn.dataset.ptab}`).classList.add("active");
    });
  });

  $("profile-form").addEventListener("input", () => {
    state.dirty = true;
    collectFormIntoProfile();
    refreshPreview();
  });

  $("theme-select").addEventListener("change", async () => {
    state.dirty = true;
    collectFormIntoProfile();
    await refreshPreview();
  });

  $("btn-validate").addEventListener("click", async () => {
    collectFormIntoProfile();
    const res = await fetch("/api/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile: state.profile }),
    });
    const data = await res.json();
    setStatus(data.valid, data.errors);
    if (data.valid && data.yaml_text) $("yaml-editor").value = data.yaml_text;
    showToast(data.valid ? "Configuration is valid." : "Validation failed.");
  });

  $("btn-apply-yaml").addEventListener("click", async () => {
    const res = await fetch("/api/validate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ yaml_text: $("yaml-editor").value }),
    });
    const data = await res.json();
    setStatus(data.valid, data.errors);
    if (data.valid && data.profile) {
      state.profile = data.profile;
      state.dirty = true;
      populateForm(state.profile);
      await refreshPreview();
      showToast("YAML applied to preview.");
    }
  });

  $("btn-save").addEventListener("click", async () => {
    collectFormIntoProfile();
    const res = await fetch("/api/save", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile: state.profile }),
    });
    if (res.ok) {
      const data = await res.json();
      $("yaml-editor").value = data.yaml_text;
      state.dirty = false;
      setStatus(true);
      showToast("Saved profile.yml.");
    } else {
      showToast("Save failed — fix validation errors first.");
    }
  });

  $("btn-generate").addEventListener("click", async () => {
    collectFormIntoProfile();
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile: state.profile }),
    });
    const data = await res.json();
    showToast(res.ok ? data.message : "Generation failed.");
  });

  $("btn-export").addEventListener("click", async () => {
    collectFormIntoProfile();
    const res = await fetch("/api/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile: state.profile }),
    });
    if (!res.ok) {
      showToast("Export failed.");
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "profile-readme.zip";
    a.click();
    URL.revokeObjectURL(url);
    showToast("Downloaded profile-readme.zip.");
  });

  $("btn-copy-md").addEventListener("click", async () => {
    await navigator.clipboard.writeText($("raw-markdown").textContent);
    showToast("Copied Markdown to clipboard.");
  });

  window.addEventListener("beforeunload", (e) => {
    if (state.dirty) {
      e.preventDefault();
      e.returnValue = "";
    }
  });

  init();
})();
