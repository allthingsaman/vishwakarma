// Vishwakarma: what must work for every visitor, with or without the motion library.
// The phone menu, and the reel of clips (plays once by itself only when motion is allowed).
(() => {
  // ---------- The phone menu (a disclosure; the links stay in the page without script) ----------
  const btn = document.querySelector(".menu-button");
  const menu = document.getElementById("site-menu");
  if (btn && menu) {
    btn.hidden = false;
    document.documentElement.classList.add("has-menu");
    const set = (open) => { btn.setAttribute("aria-expanded", String(open)); menu.classList.toggle("is-open", open); };
    btn.addEventListener("click", () => set(btn.getAttribute("aria-expanded") !== "true"));
    menu.addEventListener("click", (e) => { if (e.target.closest("a")) set(false); });
    addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menu.classList.contains("is-open")) { set(false); btn.focus(); }
    });
  }

  // ---------- The reel: three clips one after another, once; then they rest on their posters ----------
  const reel = document.querySelector(".reel");
  if (!reel) return;
  const vids = [...reel.querySelectorAll("video")];
  const control = reel.querySelector(".reel__control");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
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
})();
