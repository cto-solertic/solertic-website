// We Work With (homepage): the two drawings (source/build_doors.py) draw themselves in from left to right the first
// time the section is on screen, then a few things in them keep moving: css/mix.css has the motion. It only runs while
// the section is on screen. A button, seen only when a keyboard reaches it, pauses it. With reduced motion the drawings are complete and still.
(() => {
  const sec = document.querySelector('.mx-doors'), button = sec?.querySelector('.mx-doors__pause');
  if (!sec || !button || !('IntersectionObserver' in window)) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search)) return;
  const DRAW = 2300; // all the lines are in by then (css/mix.css)
  let seen = false, paused = false, drawn = false;
  const set = () => sec.classList.toggle('is-moving', drawn && seen && !paused && !document.hidden);
  sec.classList.add('has-motion', 'to-draw');
  new IntersectionObserver(([e]) => {
    seen = e.isIntersecting;
    if (seen && sec.classList.contains('to-draw')) {
      sec.classList.replace('to-draw', 'is-drawing');
      setTimeout(() => { sec.classList.remove('is-drawing'); drawn = true; set(); }, DRAW);
    }
    set();
  }, { threshold: 0.3 }).observe(sec);
  document.addEventListener('visibilitychange', set);
  button.addEventListener('click', () => {
    paused = !paused;
    button.setAttribute('aria-pressed', String(paused));
    button.setAttribute('aria-label', paused ? 'Play the drawings' : 'Pause the drawings');
    set();
  });
})();
