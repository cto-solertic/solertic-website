// Line illustrations for "How a project runs": one per step, above the step's paragraph.
// Drawn in the site's icon style: sharp outline, one thin weight, flat line ends, mitred corners,
// square geometry (after the brand's square dot). Each one draws itself in fast when its step arrives.
// Used by js/mix.js: window.SolerticSketches.attach(sectionEl, noteEl) returns { show(i) }.
(() => {
  const NS = 'http://www.w3.org/2000/svg';

  // Paths on a 240 x 160 board, in the order they draw. One array per step.
  const ART = [
    // 1. Plan it in writing: a sheet with lines, a signature and a tick; the pen beside it.
    [
      'M64 20 H172 V140 H64 Z',
      'M84 44 H152', 'M84 60 H152', 'M84 76 H132',
      'M84 116 L93 104 L100 116 L108 104 L115 116 L124 110',
      'M138 110 L146 118 L162 100',
      'M186 26 L200 40 L164 76 L150 62 Z', 'M150 62 L144 82 L164 76',
    ],
    // 2. Four environments: local, preview, staging, production, each a step up from the last.
    [
      'M16 100 H60 V132 H16 Z', 'M16 108 H60',
      'M38 96 V88 H66', 'M62 84 L66 88 L62 92',
      'M72 80 H116 V112 H72 Z', 'M72 88 H116',
      'M94 76 V68 H122', 'M118 64 L122 68 L118 72',
      'M128 60 H172 V92 H128 Z', 'M128 68 H172',
      'M150 56 V48 H178', 'M174 44 L178 48 L174 52',
      'M184 40 H228 V72 H184 Z', 'M184 48 H228',
    ],
    // 3. QA on staging: a clipboard checklist, every box ticked, and a magnifying glass.
    [
      'M44 22 H148 V146 H44 Z', 'M78 14 H114 V30 H78 Z',
      'M58 48 H70 V60 H58 Z', 'M60 53 L64 57 L74 44', 'M82 54 H130',
      'M58 78 H70 V90 H58 Z', 'M60 83 L64 87 L74 74', 'M82 84 H130',
      'M58 108 H70 V120 H58 Z', 'M60 113 L64 117 L74 104', 'M82 114 H122',
      'M156 106 A26 26 0 1 0 208 106 A26 26 0 1 0 156 106', 'M200 125 L222 147',
    ],
    // 4. Hand it over: an open box, and a square-headed key leaving it for its new owner.
    [
      'M44 82 L120 68 L196 82 L120 96 Z',
      'M44 82 V130 L120 146 L196 130 V82', 'M120 96 V146',
      'M44 82 L30 66', 'M196 82 L210 66',
      'M96 26 H120 V50 H96 Z', 'M104 34 H112 V42 H104 Z', 'M120 38 H168', 'M156 38 V48', 'M166 38 V46',
      'M170 72 L206 36', 'M194 36 H206 V48',
    ],
  ];

  const attach = (section, note) => {
    const side = document.createElement('div');
    side.className = 'mx-roll__side';
    note.replaceWith(side);
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'mx-roll__art');
    svg.setAttribute('viewBox', '0 0 240 160');
    svg.setAttribute('aria-hidden', 'true');
    const groups = ART.map(paths => {
      const g = document.createElementNS(NS, 'g');
      for (const d of paths) {
        const p = document.createElementNS(NS, 'path');
        p.setAttribute('d', d);
        p.setAttribute('pathLength', '1');
        g.append(p);
      }
      svg.append(g);
      return g;
    });
    side.append(svg, note);

    let current = -1;
    const show = i => {
      if (i === current) return;
      current = i;
      groups.forEach((g, j) => g.classList.toggle('is-on', j === i));
      // Fast: each line draws in 300ms, the next one starting 50ms later (well under a second in all).
      [...groups[i].children].forEach((p, k) => {
        p.getAnimations().forEach(a => a.cancel());
        p.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }],
          { duration: 300, delay: k * 50, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'backwards' });
      });
    };
    return { show };
  };

  window.SolerticSketches = { attach };
})();
