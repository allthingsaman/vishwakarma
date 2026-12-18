// Vishwakarma: what must work for every visitor, with or without the motion library.
// The phone menu, the reel of clips, the players for the READMEs' videos, the tabs, the contact form
// and the live version numbers.
// A video starts by itself only when motion is allowed; every one has a button to pause and play it.
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)");

  // ---------- The phone menu (a disclosure; the links stay in the page without script) ----------
  const menuButton = document.querySelector(".menu-button");
  const menu = document.getElementById("site-menu");
  if (menuButton && menu) {
    menuButton.hidden = false;
    document.documentElement.classList.add("has-menu");
    const set = (open) => { menuButton.setAttribute("aria-expanded", String(open)); menu.classList.toggle("is-open", open); };
    menuButton.addEventListener("click", () => set(menuButton.getAttribute("aria-expanded") !== "true"));
    menu.addEventListener("click", (e) => { if (e.target.closest("a")) set(false); });
    addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menu.classList.contains("is-open")) { set(false); menuButton.focus(); }
    });
  }

  // ---------- The reel: three clips one after another, once; then they rest on their posters ----------
  const reel = document.querySelector(".reel");
  if (reel) {
    const vids = [...reel.querySelectorAll("video")];
    const control = reel.querySelector(".reel__control");
    const words = { idle: "Play the clips", playing: "Pause", paused: "Play", done: "Play again" };
    let at = -1;
    let state = "idle";

    const show = () => {
      control.textContent = words[state];
      vids.forEach((v, k) => v.parentElement.classList.toggle("is-playing", k === at && state !== "idle" && state !== "done"));
    };
    const set = (s) => { state = s; show(); };
    const playAt = (k) => {
      at = k;
      const v = vids[k];
      v.preload = "auto";
      if (vids[k + 1]) vids[k + 1].preload = "auto";
      v.currentTime = 0;
      set("playing");
      v.play().catch(() => set("paused"));            // a browser that refuses: the visitor presses Play
    };
    vids.forEach((v, k) => v.addEventListener("ended", () => {
      if (k < vids.length - 1) { playAt(k + 1); return; }
      vids.forEach((x) => x.load());                   // back to the posters
      at = -1;
      set("done");
    }));

    control.hidden = false;
    control.addEventListener("click", () => {
      if (state === "playing") { vids[at].pause(); set("paused"); }
      else if (state === "paused") { set("playing"); vids[at].play().catch(() => set("paused")); }
      else playAt(0);
    });

    // Starts once by itself, after the opening has drawn, only when motion is allowed and the reel is in view.
    // It pauses when it leaves the screen and waits for the visitor to press Play.
    let started = false;
    new IntersectionObserver((entries) => {
      for (const e of entries) {
        if (e.isIntersecting && !started && !still.matches) {
          started = true;
          setTimeout(() => { if (state === "idle") playAt(0); }, 1600);
        } else if (!e.isIntersecting && state === "playing") {
          vids[at].pause(); set("paused");
        }
      }
    }, { threshold: 0.4 }).observe(reel);
    show();
  }

  // ---------- Players: one README video each, played once when it is on screen, then back to its poster ----------
  // <figure class="player"><video muted playsinline preload="none" … aria-label="…">…</video>
  //   <noscript><img …></noscript> (the poster waits in data-poster; it is set one screen ahead, below)
  //   <figcaption class="player__bar"><span>…</span></figcaption></figure>
  // In a stage where several share one place (the journey), the motion script says which one is shown,
  // with the events "vk:show" and "vk:hide"; the stage carries the class "is-sequenced".
  // A poster attribute downloads at once, wherever the video is; data-poster waits until one screen ahead.
  const posterAhead = "IntersectionObserver" in window && new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.poster = e.target.dataset.poster; posterAhead.unobserve(e.target); }
  }, { rootMargin: "100% 0px" });
  document.querySelectorAll("video[data-poster]").forEach((v) => (posterAhead ? posterAhead.observe(v) : (v.poster = v.dataset.poster)));

  const label = { idle: "Play", playing: "Pause", paused: "Play", done: "Play again" };
  const players = [...document.querySelectorAll(".player")];
  const watch = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.target.closest(".is-sequenced")) continue;           // the stage decides there
      if (e.intersectionRatio >= 0.6) e.target.dispatchEvent(new Event("vk:show"));
      else if (!e.isIntersecting) e.target.dispatchEvent(new Event("vk:hide"));
    }
  }, { threshold: [0, 0.6] });

  for (const el of players) {
    const v = el.querySelector("video");
    const bar = el.querySelector(".player__bar") || el;
    const name = v.getAttribute("aria-label") || "the video";
    const button = document.createElement("button");
    button.type = "button";
    button.className = "player__button btn btn--quiet";
    bar.append(button);
    let state = "idle";
    let played = false;                                          // it starts by itself once, never again
    const set = (s) => {
      state = s;
      button.textContent = label[s];
      button.setAttribute("aria-label", `${label[s]}: ${name}`);
      el.classList.toggle("is-playing", s === "playing");
    };
    const play = () => {
      v.preload = "auto";
      if (state === "done") v.currentTime = 0;
      set("playing");
      v.play().catch(() => set("paused"));
    };
    const pause = () => { if (state === "playing") { v.pause(); set("paused"); } };
    v.addEventListener("ended", () => { v.load(); set("done"); });   // back to the poster
    button.addEventListener("click", () => (state === "playing" ? pause() : play()));
    el.addEventListener("vk:show", () => {
      if (played || still.matches || el.dataset.autoplay === "off") return;   // a long film waits for its button
      played = true;
      play();
    });
    el.addEventListener("vk:hide", pause);
    set("idle");
    watch.observe(el);
  }

  // ---------- Tabs (DesignKaro's native pattern): without script every panel shows, each with its heading ----------
  document.querySelectorAll(".tabs").forEach((box) => {
    const tabs = [...box.querySelectorAll('[role="tab"]')];
    const show = (tab, focus) => tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      const panel = document.getElementById(t.getAttribute("aria-controls"));
      panel.hidden = !on;
      if (!on) panel.querySelector(".player")?.dispatchEvent(new Event("vk:hide"));
      if (on && focus) t.focus();
    });
    box.querySelector('[role="tablist"]').hidden = false;
    box.classList.add("is-tabbed");
    show(tabs.find((t) => t.getAttribute("aria-selected") === "true") || tabs[0]);
    box.addEventListener("click", (e) => { const t = e.target.closest('[role="tab"]'); if (t) show(t); });
    box.addEventListener("keydown", (e) => {
      const i = tabs.indexOf(document.activeElement);
      if (i < 0) return;
      const j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (j !== undefined) { e.preventDefault(); show(tabs[(j + tabs.length) % tabs.length], true); }
    });
  });

  // ---------- The contact form (DesignKaro's validation pattern, then Web3Forms by fetch) ----------
  // Without script the browser checks the fields and the form posts to Web3Forms, which sends the visitor to
  // thanks.html. With script: checks when a field is left, then on each key; the answer shows in the page;
  // the typed text stays when anything fails. Until the owner's key is in, it says plainly to use the e-mail.
  document.querySelectorAll("form.validate").forEach((form) => {
    form.noValidate = true;
    const check = (f) => {
      const msg = document.getElementById(f.getAttribute("aria-describedby"));
      msg.dataset.hint ??= msg.textContent;
      const bad = !f.checkValidity();
      f.setAttribute("aria-invalid", String(bad));
      msg.textContent = bad ? (f.dataset.error || f.validationMessage) : msg.dataset.hint;
      msg.classList.toggle("is-error", bad);
      return !bad;
    };
    form.addEventListener("focusout", (e) => {
      const f = e.target;
      if (f.willValidate && f.value && f.hasAttribute("aria-describedby")) { f.dataset.touched = ""; check(f); }
    });
    form.addEventListener("input", (e) => { if ("touched" in e.target.dataset) check(e.target); });

    // ?topic=tulika (from "Help build it") picks that topic
    const wanted = new URLSearchParams(location.search).get("topic");
    const pick = wanted && form.querySelector(`[data-topic="${CSS.escape(wanted)}"]`);
    if (pick) pick.checked = true;

    const status = form.querySelector('[role="status"]');
    const button = form.querySelector('[type="submit"]');
    const mail = document.querySelector('a[href^="mailto:"]');
    const say = (text, isError, withMail) => {
      status.textContent = text;
      status.classList.toggle("is-error", !!isError);
      if (withMail && mail) {
        const a = mail.cloneNode(true);
        status.append(" ", a, ".");
      }
    };

    form.addEventListener("submit", async (e) => {
      const fields = [...form.elements].filter((f) => f.willValidate && f.hasAttribute("aria-describedby"));
      fields.forEach((f) => { f.dataset.touched = ""; });      // from now on each one follows the typing
      const bad = fields.filter((f) => !check(f));
      if (bad.length) { e.preventDefault(); bad[0].focus(); return; }
      if (!("fetch" in window)) return;                          // the plain post, then thanks.html
      e.preventDefault();
      const key = form.elements.access_key?.value;
      if (!key || key === form.dataset.keyMissing) {
        say("Messages from this form are not connected yet, so it has not been sent. Your text is still here: copy it, and send it by e-mail to", true, true);
        return;
      }
      const data = Object.fromEntries(new FormData(form));
      delete data.redirect;                                      // only for the plain post
      data.subject = `Vishwakarma site: ${data.topic || "a message"}`;
      button.disabled = true;
      const was = button.textContent;
      button.textContent = "Sending…";
      say("Sending your message…");
      try {
        const r = await fetch(form.action, {
          method: "POST",
          headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify(data),
        });
        const answer = await r.json().catch(() => ({}));
        if (!r.ok || !answer.success) throw new Error(answer.message || answer.body?.message || `error ${r.status}`);
        form.reset();
        if (pick) pick.checked = true;
        form.querySelectorAll("[aria-invalid]").forEach((f) => { f.removeAttribute("aria-invalid"); delete f.dataset.touched; });
        say(`Thank you, it's sent. The reply will come to ${data.email}.`);
      } catch (err) {
        say(`It did not go through (${err.message}). Your text is still here: try again in a minute, or send it by e-mail to`, true, true);
      } finally {
        button.disabled = false;
        button.textContent = was;
      }
    });
  });

  // ---------- Copy buttons for the lines to type (the clipboard needs HTTPS; without it the button stays hidden) ----------
  if (navigator.clipboard && window.isSecureContext) {
    document.querySelectorAll("[data-copy]").forEach((b) => {
      b.hidden = false;
      const label = b.textContent;
      b.addEventListener("click", async () => {
        try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; }
        catch {
          // No clipboard access: select the command so Ctrl+C copies it.
          const code = b.closest(".cmd")?.querySelector("pre");
          if (code) getSelection().selectAllChildren(code);
          b.textContent = "Press Ctrl+C";
        }
        setTimeout(() => (b.textContent = label), 2500);
      });
    });
  }

  // ---------- Moving to a tool's page: its mascot travels from the card (the page's CSS names the other end) ----------
  const travellers = () => document.querySelectorAll(".card__mascot, .card__sketch");
  document.querySelectorAll(".card__open").forEach((a) => a.addEventListener("click", () => {
    travellers().forEach((m) => { m.style.viewTransitionName = ""; });
    const m = a.closest(".card")?.querySelector(".card__mascot, .card__sketch");
    if (m) m.style.viewTransitionName = "tool-mascot";
  }));
  addEventListener("pageshow", () => travellers().forEach((m) => { m.style.viewTransitionName = ""; }));   // back again: no name left over

  // ---------- Live versions: each repo's newest tag and its number of releases, from GitHub ----------
  // The page carries the versions of its build day; GitHub's answer replaces them. Kept for the visit
  // (GitHub allows 60 calls an hour without a login, and this makes 5).
  const versionEls = [...document.querySelectorAll("[data-version], [data-releases]")];
  if (versionEls.length && "fetch" in window) {
    const repos = [...new Set(versionEls.map((e) => e.dataset.version || e.dataset.releases))];
    const parse = (n) => n.replace(/^v/i, "").split(".").map((x) => parseInt(x, 10) || 0);
    const newer = (a, b) => { const x = parse(a), y = parse(b); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) - (y[i] || 0); return 0; };
    const get = async (repo) => {
      const key = "vk-tags-" + repo;
      try { const kept = JSON.parse(sessionStorage.getItem(key)); if (kept) return kept; } catch {}
      const r = await fetch(`https://api.github.com/repos/allthingsaman/${repo}/tags?per_page=100`, { headers: { Accept: "application/vnd.github+json" } });
      if (!r.ok) throw new Error(r.status);
      const names = (await r.json()).map((t) => t.name).filter((n) => /^v?\d/.test(n));
      if (!names.length) throw new Error("no tags");
      const answer = { latest: names.sort((a, b) => newer(b, a))[0], count: names.length };
      try { sessionStorage.setItem(key, JSON.stringify(answer)); } catch {}
      return answer;
    };
    const later = window.requestIdleCallback || ((f) => setTimeout(f, 1200));
    later(async () => {
      const found = {};
      await Promise.all(repos.map(async (repo) => { try { found[repo] = await get(repo); } catch {} }));
      document.querySelectorAll("[data-version]").forEach((e) => { const f = found[e.dataset.version]; if (f) e.textContent = f.latest; });
      document.querySelectorAll("[data-releases]").forEach((e) => { const f = found[e.dataset.releases]; if (f) e.textContent = f.count; });
      const total = document.querySelector("[data-releases-total]");
      if (total && repos.every((r) => found[r])) total.textContent = repos.reduce((n, r) => n + found[r].count, 0);
    });
  }
})();
