// Popular Starting Points (homepage): the drawings wait until the section can be seen, then draw themselves in once.
(() => {
  const sec = document.querySelector('.mx-start');
  if (!sec) return;
  const seen = () => sec.classList.add('is-seen');
  if (!('IntersectionObserver' in window)) return seen();
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { seen(); io.disconnect(); } }, { threshold: 0.4 });
  io.observe(sec);
})();
