// Line illustrations for How We Work (homepage) and What We Stand For (About): one per step, above its paragraph.
// Drawn in the site's icon style: sharp outline, one thin weight, flat line ends, mitred corners,
// square geometry (after the brand's square dot). Each one draws itself in fast when its step arrives.
// Used by js/mix.js (homepage) and js/page.js (About, #what-we-stand-for): window.SolerticSketches.attach(sectionEl, noteEl)
// returns { show(i) }.
(() => {
  const NS = 'http://www.w3.org/2000/svg';

  // Paths on a 240 x 160 board, in the order they draw. One array per step. A path written
  // 'fill:…' is a small solid mark in the line colour (no white); it fades in instead of drawing.
  const ART = [
    // 1. Pick a fixed scope: three packages side by side; the middle one is picked and lifted. It lists
    //    what is included (ticked) and what is not (crossed), its price and its timeline.
    [
      'M18 44 H80 V136 H18 Z', 'M28 58 H62', 'M28 76 H68', 'M28 88 H60', 'M28 100 H64', 'M28 120 H50',
      'M160 44 H222 V136 H160 Z', 'M170 58 H204', 'M170 76 H210', 'M170 88 H202', 'M170 100 H206', 'M170 120 H192',
      'M90 20 H150 V146 H90 Z', 'M100 34 H134',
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
      'M24 54 H132 V76 H24 Z', 'M34 62 H80',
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
      'M196 14 H214 V32 H196 Z', 'M201 19 H209 V27 H201 Z',
      'M214 23 H236', 'M226 23 V31', 'M232 23 V29',
    ],
  ];

  // About, "What We Stand For": one per value.
  const STAND = [
    // 1. One team, start to finish: brand, website, data and AI around one named lead; under them,
    //    the project's line from its start to its end.
    [
      'M108 46 A12 12 0 1 0 132 46 A12 12 0 1 0 108 46', 'M96 92 Q98 66 120 66 Q142 66 144 92 Z', 'fill:M116 78 H124 V86 H116 Z',
      'M68 32 H86 V46 H98', 'M172 32 H154 V46 H142', 'M68 98 H86 V84 H94', 'M172 98 H154 V84 H146',
      'M16 12 H68 V52 H16 Z', 'M28 42 L46 20 L56 28 L38 42 Z', 'M41 26 L51 34',
      'M172 12 H224 V52 H172 Z', 'M172 22 H224', 'M178 17 H182', 'M186 17 H190', 'M180 32 H204', 'M180 42 H214',
      'M16 78 H68 V118 H16 Z', 'M26 110 V98 H34 V110', 'M38 110 V90 H46 V110', 'fill:M50 86 H58 V110 H50 Z', 'M24 110 H60',
      'M172 78 H224 V118 H172 Z', 'M186 88 H210 V108 H186 Z', 'M194 94 L202 98 L194 102 Z', 'M192 82 V88', 'M204 82 V88', 'M192 108 V114', 'M204 108 V114',
      'M16 136 H28 V148 H16 Z', 'M28 142 H212', 'M88 136 V148', 'M150 136 V148', 'fill:M212 136 H224 V148 H212 Z',
    ],
    // 2. Clear scope, fixed price: what is included (ticked) and what is not (crossed), the price on
    //    its tag, and the lock that keeps it there.
    [
      'M20 14 H122 V146 H20 Z', 'M34 30 H82', 'fill:M100 26 H108 V34 H100 Z',
      'M34 52 L39 57 L48 46', 'M58 52 H106', 'M34 70 L39 75 L48 64', 'M58 70 H98', 'M34 88 L39 93 L48 82', 'M58 88 H104',
      'M34 104 H108', 'M35 117 L46 128', 'M46 117 L35 128', 'M58 122 H92',
      'M142 44 L162 22 H226 V66 H162 Z', 'M155 40 H163 V48 H155 Z',
      'M206 34 H188 V44 H206 V54 H188', 'M197 28 V34', 'M197 54 V60',
      'M160 102 H214 V146 H160 Z', 'M171 102 V92 A16 16 0 0 1 203 92 V102', 'fill:M182 116 H192 V126 H182 Z', 'M187 126 V136',
    ],
    // 3. Proven, not promised: the dated test report, its result line by line, the seal of the second
    //    specialist who checked it, and a page weighed.
    [
      'M18 12 H106 L126 32 V148 H18 Z', 'M106 12 V32 H126', 'M32 28 H78', 'M32 38 H60',
      'M32 56 L37 61 L46 50', 'M56 56 H112', 'M32 76 L37 81 L46 70', 'M56 76 H102', 'M32 96 L37 101 L46 90', 'M56 96 H108',
      'M32 134 V122 H42 V134', 'M50 134 V116 H60 V134', 'M68 134 V126 H78 V134', 'fill:M86 112 H96 V134 H86 Z', 'M28 134 H112',
      'M154 44 A30 30 0 1 0 214 44 A30 30 0 1 0 154 44', 'M162 44 A22 22 0 1 0 206 44 A22 22 0 1 0 162 44',
      'M174 44 L182 52 L196 36', 'M168 70 V100 L184 90 L200 100 V70',
      'M144 124 H224 V138 H144 Z', 'fill:M144 124 H172 V138 H144 Z', 'M184 118 V144', 'M204 118 V144',
    ],
    // 4. Ready on day one, yours for good: your site running in your own account, day one on the
    //    calendar, and the key, which stays with you.
    [
      'M26 26 H142 V104 H26 Z', 'M12 104 H156 L146 120 H22 Z', 'M70 104 V110 H98 V104',
      'M38 38 H130 V50 H38 Z', 'M44 44 H62', 'fill:M118 41 H124 V47 H118 Z',
      'M47 66 A8 8 0 1 0 63 66 A8 8 0 1 0 47 66', 'M40 92 Q42 78 55 78 Q68 78 70 92 Z',
      'M82 66 H128', 'M82 76 H116', 'M82 88 L87 93 L96 82',
      'M172 18 H226 V74 H172 Z', 'M172 32 H226', 'M186 12 V24', 'M212 12 V24', 'M192 46 L200 40 V66', 'M192 66 H208',
      'M166 112 H194 V140 H166 Z', 'fill:M175 121 H185 V131 H175 Z', 'M194 126 H232', 'M214 126 V138', 'M226 126 V136',
    ],
  ];
  const SETS = { process: ART, 'what-we-stand-for': STAND };

  const attach = (section, note) => {
    const art = SETS[section.id] || ART;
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
      // A solid mark fades in as the lines draw.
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
