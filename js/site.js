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
      if (played || still.matches) return;
      played = true;
      play();
    });
    el.addEventListener("vk:hide", pause);
    set("idle");
    watch.observe(el);
  }
})();
