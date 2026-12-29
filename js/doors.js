// We Work With (homepage): the two drawings (source/build_doors.py) draw themselves in from left to right the first
// time the section is on screen, then keep moving gently: css/mix.css has the lines of the tracks; the globe
// is turned, and the symbols go round, here. It
// only runs while the section is on screen. A button, seen only when a keyboard reaches it, pauses it. With reduced
// motion the drawings are complete and still.
(() => {
  const sec = document.querySelector('.mx-doors'), button = sec?.querySelector('.mx-doors__pause');
  if (!sec || !button || !('IntersectionObserver' in window)) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search)) return;

  // --- The globe: the coastlines (longitude, latitude, ...) seen from (TILT, lon0), and cut off at its edge.
  // The numbers are the same as in source/build_doors.py, which writes LAND.
  const LAND = [[173,-41,174,-42,169,-47,167,-45],[175,-36,179,-38,176,-41,174,-40],[50,-14,50,-16,47,-25,44,-25,43,-22,44,-20,44,-16,48,-15,49,-12],[144,-14,145,-15,146,-19,149,-20,150,-22,153,-25,154,-28,153,-32,150,-37,146,-39,141,-38,140,-36,136,-35,134,-33,131,-31,126,-32,124,-34,120,-34,118,-35,115,-34,116,-32,113,-24,114,-22,121,-20,123,-16,127,-14,128,-15,132,-11,137,-12,135,-15,139,-17,141,-17,143,-11],[109,-7,111,-6,116,-8,115,-9,105,-7],[134,-1,135,-3,138,-2,145,-4,149,-9,148,-10,145,-8,143,-9,139,-7,138,-5,134,-4,131,-1],[125,1,124,0,120,0,123,-5,120,-3,120,-6,119,-3,121,1],[106,-6,103,-4,99,2,95,5,97,5,101,2,104,0,106,-3],[118,2,116,-4,110,-3,109,0,110,2,111,2,117,7,119,5,117,3],[81,6,80,6,80,10,82,8],[121,19,123,17,122,14,120,15],[-80,23,-74,20,-77,20,-82,22],[141,37,140,35,131,34,131,31,129,33,133,35,136,36,139,38,140,41,142,39],[144,51,144,47,142,46,143,54],[-7,52,-10,52,-10,54,-6,55],[-3,59,0,53,1,51,-6,50,-4,55,-6,57],[-15,66,-14,65,-19,63,-24,66],[-180,69,-170,66,-174,64,-180,65,179,63,170,60,164,60,162,55,157,51,155,55,164,61,157,61,151,59,142,59,135,55,141,53,140,48,135,43,132,43,128,40,129,37,129,35,126,34,126,38,124,40,121,39,122,41,118,39,121,37,119,35,122,32,122,30,119,25,116,23,111,21,109,22,106,19,109,15,109,12,105,9,105,10,100,13,99,10,100,7,103,5,104,1,101,3,100,7,98,8,99,11,97,17,94,16,94,18,91,23,87,21,86,20,80,16,80,10,78,8,77,9,74,16,73,21,70,21,66,25,61,25,55,26,52,28,50,30,48,30,49,28,52,24,56,25,60,22,58,19,55,17,49,14,43,13,43,17,39,21,39,23,35,28,33,29,37,22,37,19,39,16,43,12,44,10,51,12,49,7,47,3,40,-3,39,-6,40,-11,41,-15,39,-17,35,-20,35,-24,33,-25,32,-28,28,-33,26,-34,20,-35,18,-32,15,-27,14,-22,12,-17,14,-12,12,-5,9,-1,10,3,9,5,6,4,4,6,-2,5,-4,5,-8,4,-13,8,-17,12,-18,15,-16,16,-17,21,-14,26,-10,30,-9,33,-6,36,-2,35,1,37,10,37,11,33,19,30,21,33,29,31,34,31,36,36,28,37,26,39,29,41,35,42,38,41,41,43,37,45,39,47,36,47,34,44,31,47,28,43,29,41,23,40,24,38,22,37,20,42,13,46,13,44,18,40,16,38,15,40,9,44,3,43,-1,38,-5,36,-9,37,-9,43,-8,44,-2,43,-1,46,-5,49,-2,49,9,54,9,57,11,54,14,54,21,55,23,59,21,63,25,65,22,66,17,61,19,60,16,56,13,55,10,59,6,59,5,62,11,64,19,70,28,71,40,68,38,66,34,67,35,64,46,67,61,70,69,68,67,71,70,73,73,71,97,76,105,77,114,75,109,74,129,73,131,71,140,71,140,73,161,69,170,70],[-91,69,-87,67,-86,70,-81,67,-93,62,-95,59,-85,55,-82,55,-81,52,-79,53,-80,55,-77,57,-79,59,-78,62,-70,61,-68,58,-65,60,-62,56,-57,55,-56,52,-60,50,-66,50,-64,46,-60,46,-65,44,-70,44,-70,42,-73,41,-76,38,-76,36,-81,31,-80,27,-81,25,-84,30,-90,30,-89,29,-95,29,-97,27,-98,22,-96,19,-94,18,-91,19,-90,21,-87,22,-89,16,-84,16,-83,15,-84,11,-81,9,-80,10,-77,9,-75,11,-72,12,-71,11,-68,11,-62,11,-62,10,-57,6,-53,5,-51,4,-49,0,-43,-2,-40,-3,-35,-5,-35,-9,-39,-14,-40,-20,-42,-23,-46,-24,-48,-26,-49,-29,-55,-35,-58,-34,-57,-37,-59,-39,-62,-39,-62,-41,-65,-41,-63,-43,-68,-46,-66,-47,-69,-51,-68,-52,-71,-54,-75,-52,-76,-47,-74,-44,-73,-37,-71,-32,-70,-21,-70,-18,-76,-15,-80,-7,-81,-5,-80,1,-77,4,-77,7,-79,9,-80,8,-83,8,-86,10,-88,13,-91,14,-95,16,-97,16,-103,18,-106,20,-106,23,-112,29,-113,31,-115,30,-109,23,-112,25,-114,27,-117,33,-120,34,-124,39,-125,43,-125,48,-123,49,-127,51,-134,58,-147,61,-158,56,-158,58,-164,60,-166,61,-161,65,-168,66,-162,66,-167,68,-157,71,-137,69,-128,70,-114,68,-104,68,-95,68,-95,72],[-114,73,-105,73,-102,69,-113,69,-119,72],[-87,73,-82,74,-62,67,-67,66,-66,62,-78,65,-73,67,-79,70,-89,70],[-120,71,-126,72,-125,74,-116,73],[58,71,51,72,56,75,68,77,55,72],[-68,83,-62,82,-81,76,-89,76,-85,79,-92,82],[-27,84,-23,81,-12,81,-20,79,-19,74,-24,73,-22,70,-34,67,-40,65,-43,60,-48,61,-52,64,-54,67,-55,73,-59,76,-69,76,-73,78,-57,82]]; // written by source/build_doors.py
  const CX = 600, CY = 330, R = 212, TILT = -20, START = 18, SPEED = 5, RAD = Math.PI / 180, TURN = Math.PI * 2;
  const land = sec.querySelector('.globe__land'), lines = sec.querySelector('.globe__lines');
  const s0 = Math.sin(TILT * RAD), c0 = Math.cos(TILT * RAD);
  const rings = LAND.map(ring => { const out = []; for (let i = 0; i < ring.length; i += 2) out.push([ring[i] * RAD, Math.sin(ring[i + 1] * RAD), Math.cos(ring[i + 1] * RAD)]); return out; });
  const at = q => `${(CX + q[0] * R).toFixed(1)} ${(CY + q[1] * R).toFixed(1)}`;
  const see = ([lon, sin, cos], lon0) => { const c = cos * Math.cos(lon - lon0); return [cos * Math.sin(lon - lon0), s0 * c - c0 * sin, s0 * sin + c0 * c]; };
  const edge = (a, b) => { const t = a[2] / (a[2] - b[2]), x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t, k = Math.hypot(x, y); return [x / k, y / k, 0]; };
  const half = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const soft = run => { // the rest of a coastline as one soft curve
    const n = run.length;
    if (n < 3) return `L${at(run[n - 1])}`;
    let d = '';
    for (let i = 1; i < n - 1; i++) d += `Q${at(run[i])} ${at(i < n - 2 ? half(run[i], run[i + 1]) : run[i + 1])}`;
    return d;
  };
  const coast = lon0 => {
    let d = '';
    for (const ring of rings) {
      const pts = ring.map(q => see(q, lon0)), n = pts.length;
      if (pts.every(q => q[2] > 0)) { const mid = half(pts[n - 1], pts[0]); d += `M${at(mid)}${soft([mid, ...pts, mid])}z`; continue; }
      const first = pts.findIndex((q, i) => q[2] > 0 && pts[(i + n - 1) % n][2] <= 0);
      if (first < 0) continue;
      const runs = [];
      for (let i = 0; i < n; i++) {
        const a = pts[(first + i + n - 1) % n], b = pts[(first + i) % n];
        if (a[2] <= 0 && b[2] > 0) runs.push([edge(a, b)]);
        if (b[2] > 0) runs[runs.length - 1].push(b); else if (a[2] > 0) runs[runs.length - 1].push(edge(a, b));
      }
      // Land that leaves at the edge comes back along the edge, clockwise, to where it next enters.
      const left = new Set(runs.keys());
      while (left.size) {
        const start = left.values().next().value;
        let i = start;
        d += `M${at(runs[i][0])}`;
        do {
          left.delete(i);
          const run = runs[i], last = run[run.length - 1], end = Math.atan2(last[1], last[0]);
          d += soft(run);
          let next = start, best = Infinity;
          for (const j of [...left, start]) { const gap = (Math.atan2(runs[j][0][1], runs[j][0][0]) - end + TURN * 2) % TURN; if (gap < best) { best = gap; next = j; } }
          d += `A${R} ${R} 0 ${best > Math.PI ? 1 : 0} 1 ${at(runs[next][0])}`;
          i = next;
        } while (i !== start);
        d += 'z';
      }
    }
    return d;
  };
  const grid = lon0 => {
    let d = '';
    for (let m = 0; m < 360; m += 30) for (let lat = -60, pen = false; lat <= 90; lat += 10) {
      const q = see([m * RAD, Math.sin(lat * RAD), Math.cos(lat * RAD)], lon0);
      if (q[2] > 0) d += (pen ? 'L' : 'M') + at(q);
      pen = q[2] > 0;
    }
    return d;
  };
  // --- The symbols go round, upright, each with its line to the middle: on a circle, or on a square with round corners.
  // Where one is after s along the track, clockwise from the top: x, y and the angle of its line.
  const ORBIT = 268, CORNER = 90, HALF = ORBIT - CORNER, QUARTER = 2 * HALF + Math.PI * CORNER / 2, PACE = 28;
  const circle = s => { const a = s / ORBIT; return [CX + ORBIT * Math.sin(a), CY - ORBIT * Math.cos(a), a / RAD]; };
  const square = s => {
    const u = (s + HALF) % (4 * QUARTER), k = Math.floor(u / QUARTER), v = u - k * QUARTER, f = Math.max(0, (v - 2 * HALF) / CORNER);
    let x = f ? HALF + CORNER * Math.sin(f) : v - HALF, y = f ? -(HALF + CORNER * Math.cos(f)) : -ORBIT;
    for (let i = 0; i < k; i++) [x, y] = [-y, x];
    return [CX + x, CY + y, f / RAD + 90 * k];
  };
  const tracks = [...sec.querySelectorAll('.orbs')].map(el => {
    const onSquare = el.classList.contains('orbs--square'), length = onSquare ? 4 * QUARTER : TURN * ORBIT, orbs = [...el.children];
    return { where: onSquare ? square : circle, length, orbs: orbs.map((orb, i) => ({ orb, line: orb.firstElementChild, s: length * i / orbs.length, shown: true })) };
  });
  const hand = sec.querySelector('.hand');
  let time = 0, last = 0, drew = 0, turning = false;
  const move = now => {
    if (!sec.classList.contains('is-moving')) { turning = false; return; }
    requestAnimationFrame(move);
    // It picks up speed softly.
    time += Math.min(0.05, (now - last) / 1000) * Math.min(1, 0.15 + time); last = now;
    for (const t of tracks) for (const o of t.orbs) {
      const [x, y, a] = t.where((o.s + time * PACE) % t.length), shown = y < 380; // the rest is under the card
      if (shown !== o.shown) { o.shown = shown; o.orb.style.display = shown ? '' : 'none'; }
      if (!shown) continue;
      o.orb.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)})`);
      o.line.setAttribute('transform', `rotate(${a.toFixed(2)})`);
    }
    if (now - drew < 30) return; // the globe turns slowly: half the frames are enough
    drew = now;
    const lon = (START - SPEED * time) * RAD;
    land.setAttribute('d', coast(lon)); lines.setAttribute('d', grid(lon));
    hand.setAttribute('transform', `rotate(${(time * 12 % 360).toFixed(1)} ${CX} 181)`);
  };

  const DRAW = 2300; // all the lines are in by then (css/mix.css)
  let seen = false, paused = false, drawn = false;
  const set = () => {
    const on = drawn && seen && !paused && !document.hidden;
    sec.classList.toggle('is-moving', on);
    if (on && !turning) { turning = true; last = performance.now(); requestAnimationFrame(move); }
  };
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
