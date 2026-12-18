// Vishwakarma: what must work for every visitor, with or without the motion library.
// The phone menu, the reel of clips, and the players for the READMEs' videos.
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
  // <figure class="player"><video muted playsinline preload="none" poster="…" aria-label="…">…</video>
  //   <figcaption class="player__bar"><span>…</span></figcaption></figure>
  // In a stage where several share one place (the journey), the motion script says which one is shown,
  // with the events "vk:show" and "vk:hide"; the stage carries the class "is-sequenced".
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
