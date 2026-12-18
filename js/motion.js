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

  let intro = root.classList.contains("motion-wait");   // false when the 2 s hold already showed the opening

  const mm = gsap.matchMedia();
  mm.add({ motion: "(prefers-reduced-motion: no-preference)", wide: "(min-width: 40rem)" }, (ctx) => {
    const { motion } = ctx.conditions;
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
      gsap.from("[data-hero-after]", { autoAlpha: 0, y: 12, duration: 0.6, stagger: 0.08, delay: 0.6, ease: "expo.out" });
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

    return () => root.classList.remove("motion");
  });

  if (!root.classList.contains("motion")) release();      // reduced motion: nothing to wait for
  document.fonts.ready.then(() => ScrollTrigger.refresh());
})();
