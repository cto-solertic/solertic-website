// Hand-drawn sketches for "How a project runs": one per step, drawn above the step's paragraph.
// Each sketch draws itself in fast when its step arrives (strokes one after another), then the
// lines "boil" a little (the wobble of hand-drawn animation) while the section is on screen.
// Used by js/mix.js: window.SolerticSketches.attach(sectionEl, noteEl) returns { show(i) }.
(() => {
  const NS = 'http://www.w3.org/2000/svg';

  // Line art on a 240 x 160 board, slightly uneven on purpose. One array of paths per step.
  const ART = [
    // 1. Plan it in writing: a sheet with lines, a signature, a tick, and a pen.
    [
      'M62 22 L174 17 L181 141 L67 145 Z',
      'M80 44 Q112 39 160 43',
      'M80 61 Q116 57 158 60',
      'M80 78 Q104 75 142 78',
      'M84 120 c7 -15 13 5 19 -5 s10 -13 14 1 s12 -7 22 -2',
      'M146 104 l9 11 l19 -24',
      'M198 30 L152 104', 'M206 36 L160 110', 'M198 30 Q204 28 206 36', 'M152 104 L153 117 L160 110',
    ],
    // 2. Four environments: four windows climbing a step at a time, with arrows between.
    [
      'M14 102 L58 100 L59 134 L15 135 Z', 'M15 110 L58 109',
      'M70 82 L114 80 L115 114 L71 115 Z', 'M71 90 L114 89',
      'M126 62 L170 60 L171 94 L127 95 Z', 'M127 70 L170 69',
      'M182 40 L226 38 L227 72 L183 73 Z', 'M183 48 L226 47',
      'M50 96 Q58 84 68 86', 'M62 82 L68 86 L63 92',
      'M106 76 Q114 64 124 66', 'M118 62 L124 66 L119 72',
      'M162 56 Q170 44 180 46', 'M174 42 L180 46 L175 52',
    ],
    // 3. QA on staging: a clipboard checklist, all ticked, and a magnifying glass.
    [
      'M40 22 L150 20 L149 146 L42 147 Z', 'M76 15 L114 14 L115 29 L77 30 Z',
      'M56 50 L68 49 L69 61 L57 62 Z', 'M58 55 l5 5 l9 -12', 'M80 56 Q104 53 132 55',
      'M56 80 L68 79 L69 91 L57 92 Z', 'M58 85 l5 5 l9 -12', 'M80 86 Q102 83 128 85',
      'M56 110 L68 109 L69 121 L57 122 Z', 'M58 115 l5 5 l9 -12', 'M80 116 Q100 113 122 115',
      'M156 106 a26 25 0 1 0 52 1 a26 25 0 1 0 -52 -1', 'M200 126 L222 148',
    ],
    // 4. Hand it over: an open box, and the key leaving it for its new owner.
    [
      'M42 82 L120 68 L198 82 L120 97 Z',
      'M42 82 L44 131 L120 146 L196 131 L198 82', 'M120 97 L120 146',
      'M42 82 L28 64', 'M198 82 L212 64',
      'M108 38 a12 12 0 1 0 24 0 a12 12 0 1 0 -24 0', 'M132 38 L176 36', 'M164 37 l1 10', 'M174 36 l1 8',
      'M150 62 Q178 30 214 34', 'M206 28 L214 34 L207 41',
    ],
  ];

  let uid = 0;
  const attach = (section, note) => {
    const id = `sketch-wobble-${++uid}`;
    const side = document.createElement('div');
    side.className = 'mx-roll__side';
    note.replaceWith(side);
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('class', 'mx-roll__art');
    svg.setAttribute('viewBox', '0 0 240 160');
    svg.setAttribute('aria-hidden', 'true');
    // The boil: a little turbulence pushes the lines around; changing its seed makes them wobble.
    svg.innerHTML = `<defs><filter id="${id}" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="1"/>
      <feDisplacementMap in="SourceGraphic" scale="2.6" xChannelSelector="R" yChannelSelector="G"/></filter></defs>`;
    const turb = svg.querySelector('feTurbulence');
    const groups = ART.map(paths => {
      const g = document.createElementNS(NS, 'g');
      g.setAttribute('filter', `url(#${id})`);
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

    let current = -1, seed = 1, boil = null;
    const startBoil = () => { if (!boil) boil = setInterval(() => turb.setAttribute('seed', (seed = seed % 6 + 1)), 130); };
    const stopBoil = () => { clearInterval(boil); boil = null; };
    new IntersectionObserver(([e]) => (e.isIntersecting ? startBoil() : stopBoil())).observe(section);

    const show = i => {
      if (i === current) return;
      current = i;
      groups.forEach((g, j) => g.classList.toggle('is-on', j === i));
      // Fast: each stroke draws in 320ms, the next one starting 55ms later (about 0.8s for a sketch).
      [...groups[i].children].forEach((p, k) => {
        p.getAnimations().forEach(a => a.cancel());
        p.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }],
          { duration: 320, delay: k * 55, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'backwards' });
      });
    };
    return { show };
  };

  window.SolerticSketches = { attach };
})();
