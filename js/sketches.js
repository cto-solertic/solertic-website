// Line illustrations for "How it works": one per step, above the step's paragraph.
// Drawn in the site's icon style: sharp outline, one thin weight, flat line ends, mitred corners,
// square geometry (after the brand's square dot). Each one draws itself in fast when its step arrives.
// Used by js/mix.js (homepage) and js/page.js (About, #how-we-work): window.SolerticSketches.attach(sectionEl, noteEl)
// returns { show(i) }.
(() => {
  const NS = 'http://www.w3.org/2000/svg';

  // Paths on a 240 x 160 board, in the order they draw. One array per step. A path written
  // 'fill:…' is a white shape (the accent on the orange); it fades in instead of drawing.
  const ART = [
    // 1. Pick a fixed scope: three packages side by side; the middle one is picked and lifted. It lists
    //    what is included (ticked) and what is not (crossed), its price and its timeline.
    [
      'M18 44 H80 V136 H18 Z', 'M28 58 H62', 'M28 76 H68', 'M28 88 H60', 'M28 100 H64', 'M28 120 H50',
      'M160 44 H222 V136 H160 Z', 'M170 58 H204', 'M170 76 H210', 'M170 88 H202', 'M170 100 H206', 'M170 120 H192',
      'fill:M90 20 H150 V146 H90 Z', 'M90 20 H150 V146 H90 Z', 'M100 34 H134',
      'M100 46 H126 V58 H100 Z',
      'M100 76 L104 80 L111 72', 'M118 76 H142',
      'M100 90 L104 94 L111 86', 'M118 90 H142',
      'M101 101 L109 109', 'M109 101 L101 109', 'M118 105 H136',
      'M100 128 H142', 'M100 124 V132', 'M114 124 V132', 'M128 124 V132', 'M142 124 V132',
      'M148 156 V132 L166 146 L158 147 L163 157',
    ],
    // 2. Get a written quote: the quote, line by line, its total and the signature; the start date
    //    marked on a calendar; the pen.
    [
      'M50 12 H142 L162 32 V150 H50 Z', 'M142 12 V32 H162',
      'M64 28 H110', 'fill:M64 40 H72 V48 H64 Z',
      'M64 62 H116', 'M128 62 H148', 'M64 74 H110', 'M128 74 H148', 'M64 86 H120', 'M128 86 H148',
      'M64 98 H148',
      'M64 112 H94', 'fill:M112 105 H148 V119 H112 Z', 'M112 105 H148 V119 H112 Z',
      'M64 138 L70 130 L76 138 L82 130 L88 138 L94 134', 'M64 144 H124',
      'M176 34 H228 V90 H176 Z', 'M176 48 H228', 'M188 28 V40', 'M216 28 V40',
      'M184 56 H192 V64 H184 Z', 'M198 56 H206 V64 H198 Z', 'M212 56 H220 V64 H212 Z',
      'M184 72 H192 V80 H184 Z', 'fill:M198 72 H206 V80 H198 Z', 'M198 72 H206 V80 H198 Z', 'M212 72 H220 V80 H212 Z',
      'M206 106 L218 118 L184 152 L172 140 Z', 'M172 140 L166 158 L184 152',
    ],
    // 3. We build and check: the site being built in one window; a second specialist's magnifier over
    //    it, with the tick; the two of them above (one builds, one checks).
    [
      'M14 32 H142 V126 H14 Z', 'M14 44 H142', 'M20 38 H24', 'M28 38 H32', 'M36 38 H40',
      'fill:M24 54 H132 V76 H24 Z', 'M24 54 H132 V76 H24 Z', 'M34 62 H80',
      'M24 84 H72 V116 H24 Z', 'M42 94 L36 100 L42 106', 'M54 94 L60 100 L54 106',
      'M84 84 H132 V116 H84 Z', 'M92 94 H124', 'M92 102 H118', 'M92 110 H122',
      'M152 100 A24 24 0 1 0 200 100 A24 24 0 1 0 152 100', 'M193 117 L218 142', 'M197 113 L222 138',
      'M164 100 L172 108 L188 91',
      'M168 22 A7 7 0 1 0 182 22 A7 7 0 1 0 168 22', 'M162 46 Q175 32 188 46',
      'M202 22 A7 7 0 1 0 216 22 A7 7 0 1 0 202 22', 'M196 46 Q209 32 222 46', 'fill:M218 30 H226 V38 H218 Z',
    ],
    // 4. Run it from day one: the handover, opened. The files, a short guide and the training session
    //    rise out of it; the key (square-headed, like the brand's dot) is yours to keep.
    [
      'M40 98 L120 86 L200 98 L120 110 Z',
      'M40 98 V138 L120 152 L200 138 V98', 'M120 110 V152', 'M40 98 L26 82', 'M200 98 L214 82',
      'M52 54 H70 L76 60 H98 V92 H52 Z', 'M52 66 H98',
      'M106 30 H136 V80 H106 Z', 'M112 30 V80', 'M118 44 H130', 'M118 52 H130', 'M118 60 H126',
      'M144 50 H188 V80 H144 Z', 'fill:M160 57 L173 65 L160 73 Z', 'M166 80 V88', 'M156 88 H176',
      'fill:M196 14 H214 V32 H196 Z', 'M196 14 H214 V32 H196 Z', 'M201 19 H209 V27 H201 Z',
      'M214 23 H236', 'M226 23 V31', 'M232 23 V29',
    ],
  ];

  // About, "How we work": five steps. Choosing, the written quote and the handover share the homepage's
  // drawings; the review and the care plan have their own.
  const REVIEW = [
    // We build, you review: the site in a browser window, your comments pinned on it, and your approval.
    'M14 32 H150 V128 H14 Z', 'M14 44 H150', 'M20 38 H24', 'M28 38 H32', 'M36 38 H40',
    'fill:M24 54 H140 V74 H24 Z', 'M24 54 H140 V74 H24 Z', 'M34 62 H84',
    'M24 84 H78 V118 H24 Z', 'M32 96 H66', 'M32 104 H60',
    'M88 84 H140 V118 H88 Z', 'M96 96 H130', 'M96 104 H122',
    'M58 70 H80 V84 H68 L63 89 V84 H58 Z', 'M63 77 H75',
    'M118 106 H140 V120 H128 L123 125 V120 H118 Z', 'M123 113 H135',
    'M186 46 A9 9 0 1 0 204 46 A9 9 0 1 0 186 46', 'M174 78 Q195 58 216 78',
    'M166 96 H224 V124 H192 L184 134 V124 H166 Z', 'M183 110 L190 117 L206 101',
  ];
  const CARE = [
    // Care, if you want it: the site watched and kept up month by month: uptime, security updates,
    // fixes, and a regular check-in.
    'M18 24 H144 V108 H18 Z', 'M81 108 V120', 'M61 120 H101',
    'fill:M28 34 H36 V42 H28 Z', 'M44 38 H92',
    'M28 72 H56 L64 54 L74 90 L84 62 L90 72 H134',
    'M194 26 L222 36 V62 Q222 84 194 96 Q166 84 166 62 V36 Z', 'M182 60 L191 69 L208 52',
    'M214 130 A16 16 0 1 1 198 114', 'M192 108 L198 114 L192 120',
    'M24 134 H36 V146 H24 Z', 'M42 134 H54 V146 H42 Z', 'M60 134 H72 V146 H60 Z', 'fill:M78 134 H90 V146 H78 Z', 'M78 134 H90 V146 H78 Z', 'M96 134 H108 V146 H96 Z',
  ];
  const SETS = { home: ART, about: [ART[0], ART[1], REVIEW, ART[3], CARE] };

  const attach = (section, note) => {
    const art = SETS[section.id === 'how-we-work' ? 'about' : 'home'];
    const side = document.createElement('div');
    side.className = 'mx-roll__side';
    note.replaceWith(side);
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'mx-roll__art');
    svg.setAttribute('viewBox', '0 0 240 160');
    svg.setAttribute('aria-hidden', 'true');
    const groups = art.map(paths => {
      const g = document.createElementNS(NS, 'g');
      for (const spec of paths) {
        const p = document.createElementNS(NS, 'path');
        const fill = spec.startsWith('fill:');
        p.setAttribute('d', fill ? spec.slice(5) : spec);
        if (fill) p.setAttribute('class', 'fill');
        else p.setAttribute('pathLength', '1');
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
      // Fast: each line draws in 300ms, the next one starting 40ms later (about a second in all).
      // A white shape fades in as its outline draws.
      [...groups[i].children].forEach((p, k) => {
        p.getAnimations().forEach(a => a.cancel());
        const kf = p.classList.contains('fill') ? [{ opacity: 0 }, { opacity: 1 }] : [{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }];
        p.animate(kf, { duration: 300, delay: Math.min(k * 40, 900), easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'backwards' });
      });
    };
    return { show };
  };

  window.SolerticSketches = { attach };
})();
