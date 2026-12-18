// Vishwakarma: the motion (DesignKaro's cinematic level). Everything here plays once and stops.
// Without GSAP, under reduced motion, or with JavaScript off, the page is complete as written.
(() => {
  const root = document.documentElement;
  const release = () => root.classList.remove("motion-wait");
  const { gsap, ScrollTrigger, SplitText, DrawSVGPlugin } = window;
  if (!gsap || !ScrollTrigger || !SplitText || !DrawSVGPlugin) { release(); return; }   // a blocked file: show everything now
  gsap.registerPlugin(ScrollTrigger, SplitText, DrawSVGPlugin);
  gsap.defaults({ duration: 0.42, ease: "expo.out" });
  ScrollTrigger.config({ ignoreMobileResize: true });
  // Every held section snaps step by step (DesignKaro's measured settings: labelsDirectional, no inertia).
  const snap = { snapTo: "labelsDirectional", inertia: false, duration: { min: 0.2, max: 0.5 }, ease: "power1.inOut" };

  let intro = root.classList.contains("motion-wait");   // false when the 2 s hold already showed the opening

  const mm = gsap.matchMedia();
  mm.add({ motion: "(prefers-reduced-motion: no-preference)", wide: "(min-width: 40rem)" }, (ctx) => {
    const { motion, wide } = ctx.conditions;
    const undo = [];
    if (!motion) { release(); return; }
    root.classList.add("motion");

    // ---------- The opening: the architect draws the hamsa, then the headline rises ----------
    if (intro) {
      intro = false;
      const mark = document.querySelector(".mark");
      if (mark) {
        const draw = gsap.timeline({ defaults: { ease: "power2.inOut" } });
        draw.from(mark.querySelectorAll(".mark__guides [data-draw]"), { drawSVG: 0, duration: 0.55, stagger: 0.08 }, 0)
          .from(mark.querySelector(".mark__dash"), { opacity: 0, duration: 0.3, ease: "none" }, 0.35)
          .from(mark.querySelectorAll(".mark__ink[data-draw], .mark__ink [data-draw]"), { drawSVG: 0, duration: 0.34, stagger: 0.11 }, 0.3)
          .from(mark.querySelectorAll(".mark__beak, .mark__eye"), {
            opacity: 0, scale: 0.6, transformOrigin: "100% 50%", duration: 0.3, ease: "expo.out",
          }, ">-0.05");
      }
      // Phones: the lead is already there (it never waits), so only the rest fades in.
      gsap.from(wide ? "[data-hero-after]" : "[data-hero-after]:not(.hero__lead)", { autoAlpha: 0, y: 12, duration: 0.6, stagger: 0.08, delay: 0.6, ease: "expo.out" });
      const title = document.querySelector(".hero__title");
      if (title) {
        // The split follows <br> even when CSS hides it: on phones the lines wrap by themselves instead.
        if (!ctx.conditions.wide) title.querySelectorAll("br").forEach((br) => br.replaceWith(" "));
        // Split only once the font is in: lines measured in the wider fallback font would break in the wrong places.
        document.fonts.ready.then(() => {
          if (!root.classList.contains("motion-wait")) return;   // the 2 s hold already showed it: no late rise
          SplitText.create(title, {
            type: "lines", mask: "lines", linesClass: "line", autoSplit: true,
            onSplit: (self) => {
              const rise = gsap.from(self.lines, { yPercent: 115, duration: 0.7, stagger: 0.08, delay: 0.25, ease: "expo.out", lazy: false });
              release();                                   // the lines sit below their masks now
              return rise;
            },
          });
        });
      } else release();
    } else release();

    // ---------- The journey: one stage, the five steps take turns as you scroll (wide screens only) ----------
    // DesignKaro's "one-at-a-time viewer": a screen of scroll per step, an "end" label so the stage lets go.
    const journey = document.querySelector(".journey");
    if (journey && wide) {
      const steps = gsap.utils.toArray(".journey__step", journey);
      const stops = gsap.utils.toArray(".journey__route li:not(.journey__line)", journey);
      const fill = journey.querySelector(".journey__fill");
      const player = (k) => steps[k] && steps[k].querySelector(".player");
      journey.classList.add("is-sequenced");
      gsap.set(steps.slice(1), { opacity: 0 });                 // opacity only: every step stays readable to a screen reader
      gsap.set(fill, { scaleX: 0 });
      let current = -1;
      const show = (k) => {
        if (k === current) return;
        player(current)?.dispatchEvent(new Event("vk:hide"));
        current = k;
        steps.forEach((s, i) => s.classList.toggle("is-current", i === k));
        stops.forEach((s, i) => s.classList.toggle("is-reached", i <= k));
        if (tl.scrollTrigger?.isActive) player(k)?.dispatchEvent(new Event("vk:show"));
      };
      const tl = gsap.timeline({
        defaults: { ease: "none", immediateRender: false },
        onUpdate: () => show(Math.min(steps.length - 1, Math.round(tl.time()))),
        scrollTrigger: {
          trigger: journey, start: "top top", end: () => "+=" + innerHeight * steps.length,
          pin: true, scrub: 0.5, snap, refreshPriority: 1, invalidateOnRefresh: true,
          onToggle: (self) => player(current)?.dispatchEvent(new Event(self.isActive ? "vk:show" : "vk:hide")),
        },
      });
      tl.addLabel("s0", 0);
      tl.fromTo(fill, { scaleX: 0 }, { scaleX: 1, duration: steps.length - 1 }, 0);
      for (let i = 1; i < steps.length; i++) {
        tl.fromTo(steps[i - 1], { opacity: 1, y: 0 }, { opacity: 0, y: -12, duration: 0.45 }, i - 1)
          .fromTo(steps[i], { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.45 }, i - 0.45)
          .addLabel("s" + i, i);
      }
      tl.to({}, { duration: 0.5 }).addLabel("end");
      show(0);

      // Keyboard: a button in a step that is not on stage brings its step onto the stage.
      const onFocus = (e) => {
        const k = steps.indexOf(e.target.closest(".journey__step"));
        const st = tl.scrollTrigger;
        if (k < 0 || k === current || !st) return;
        window.scrollTo({ top: st.start + (st.end - st.start) * (tl.labels["s" + k] / tl.duration()), behavior: "instant" });
      };
      journey.addEventListener("focusin", onFocus);
      undo.push(() => {
        journey.removeEventListener("focusin", onFocus);
        player(current)?.dispatchEvent(new Event("vk:hide"));
        journey.classList.remove("is-sequenced");
        steps.forEach((s) => s.classList.remove("is-current"));
        stops.forEach((s) => s.classList.remove("is-reached"));
      });
    }

    // ---------- Reveals: each section's heading once; the cards and the lines as their grid arrives ----------
    const heads = gsap.utils.toArray("[data-reveal]");
    heads.forEach((el) => ScrollTrigger.create({ trigger: el, start: "top 85%", once: true, onEnter: () => el.classList.add("is-in") }));
    undo.push(() => heads.forEach((el) => el.classList.remove("is-in")));
    const items = gsap.utils.toArray(".family__grid > li, .lines__list > li");
    gsap.set(items, { opacity: 0, y: 16 });                     // DesignKaro's batch recipe: hidden before they arrive
    ScrollTrigger.batch(items, {
      start: "top 90%", once: true,
      onEnter: (batch) => {
        gsap.to(batch, { opacity: 1, y: 0, duration: 0.6, stagger: 0.06, overwrite: true, ease: "expo.out" });
        const mascots = batch.map((c) => c.querySelector(".card__mascot")).filter(Boolean);
        if (mascots.length) gsap.fromTo(mascots, { scale: 0.96 }, { scale: 1, duration: 0.6, stagger: 0.06, delay: 0.1, ease: "expo.out" });
      },
    });

    return () => { root.classList.remove("motion"); undo.forEach((f) => f()); };
  });

  if (!root.classList.contains("motion")) release();      // reduced motion: nothing to wait for
  document.fonts.ready.then(() => ScrollTrigger.refresh());
})();
