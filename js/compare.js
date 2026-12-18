// Before and after dividers (DesignKaro's Draggable recipe). The range input is the control: keyboard, screen
// readers, and it works even if GSAP never loads; dragging the grip is the visitor's own movement, so it is set
// up whatever the motion setting.
(() => {
  document.querySelectorAll(".compare").forEach((compare) => {
    const range = compare.querySelector(".compare__range");
    const handle = compare.querySelector(".compare__handle");
    const side = compare.querySelector(".compare__side--before");
    const { gsap, Draggable } = window;
    let dragger = null;
    const width = () => side.offsetWidth;
    const still = matchMedia("(prefers-reduced-motion: reduce)");
    let cur = 50, glide = null;
    const place = (pct) => {
      cur = pct;
      compare.style.setProperty("--pos", pct + "%");
      const x = (pct / 100) * width();
      if (gsap) gsap.set(handle, { x }); else handle.style.transform = `translateX(${x}px)`;
    };
    // Big keyboard jumps (Page Up/Down, Home, End) glide there; arrow steps, drags and reduced motion move at once.
    const show = (pct) => {
      glide?.kill();
      if (gsap && !still.matches && Math.abs(pct - cur) > 5) {
        const p = { v: cur };
        glide = gsap.to(p, { v: pct, duration: 0.3, ease: "power2.out", onUpdate: () => place(p.v), onComplete: () => dragger?.update() });
      } else {
        place(pct);
        dragger?.update();
      }
    };
    compare.classList.add("is-compare");
    range.hidden = handle.hidden = false;
    range.addEventListener("input", () => show(Number(range.value)));
    if (gsap && Draggable) {
      gsap.registerPlugin(Draggable);
      [dragger] = Draggable.create(handle, {
        type: "x", bounds: { minX: 0, maxX: width() },
        onPress() { glide?.kill(); this.applyBounds({ minX: 0, maxX: width() }); },
        onDrag() {
          const pct = (this.x / width()) * 100;
          cur = pct;
          range.value = String(Math.round(pct));
          compare.style.setProperty("--pos", pct + "%");
        },
        onRelease() { range.focus({ preventScroll: true }); },   // the keyboard can carry on from here
      });
    }
    show(Number(range.value) || 50);
    addEventListener("resize", () => show(Number(range.value)));
  });
})();
