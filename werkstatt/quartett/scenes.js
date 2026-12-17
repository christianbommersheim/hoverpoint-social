// Flache Landschafts-Illustrationen für das Hoverpoint-Quartett (SVG 900×420).
(function () {
  const W = 900, H = 420;
  let seed = 1;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const grad = (id, a, b, v = true) => `<linearGradient id="${id}" x1="0" y1="0" x2="${v ? 0 : 1}" y2="${v ? 1 : 0}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
  const sky = (a, b) => `<defs>${grad('sky', a, b)}</defs><rect width="${W}" height="${H}" fill="url(#sky)"/>`;
  const sun = (x, y, r, c = '#FFE7A3', glow = .35) => `<circle cx="${x}" cy="${y}" r="${r * 1.9}" fill="${c}" opacity="${glow * .5}"/><circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
  const cloud = (x, y, s = 1, c = '#fff', o = .85) => `<g opacity="${o}" fill="${c}" transform="translate(${x} ${y}) scale(${s})"><ellipse cx="0" cy="0" rx="46" ry="18"/><ellipse cx="-28" cy="4" rx="30" ry="14"/><ellipse cx="30" cy="5" rx="34" ry="13"/><ellipse cx="6" cy="-12" rx="26" ry="16"/></g>`;
  function ridge(y, amp, col, n = 9, jag = true, snow = null, xs = 0, xe = W) {
    let pts = [[xs, H]], top = [];
    for (let i = 0; i <= n; i++) {
      const x = xs + (xe - xs) * i / n, yy = y - (i % 2 === (jag ? 1 : 0) ? amp * (0.55 + rnd() * .45) : amp * rnd() * .3);
      pts.push([x, yy]); top.push([x, yy]);
    }
    pts.push([xe, H]);
    let s = `<polygon points="${pts.map(p => p.join(',')).join(' ')}" fill="${col}"/>`;
    if (snow) for (let i = 1; i < top.length - 1; i++) {
      const [x, yy] = top[i]; if (yy < y - amp * .55) {
        const [x0, y0] = top[i - 1], [x1, y1] = top[i + 1], f = .28;
        s += `<polygon points="${x},${yy} ${x + (x0 - x) * f},${yy + (y0 - yy) * f} ${x - (x - x0) * f * .3},${yy + (y0 - yy) * f * .75} ${x + (x1 - x) * f * .4},${yy + (y1 - yy) * f * .8} ${x + (x1 - x) * f},${yy + (y1 - yy) * f}" fill="${snow}"/>`;
      }
    }
    return s;
  }
  function hills(y, amp, col, waves = 3, ph = 0) {
    let d = `M0 ${H} L0 ${y}`;
    for (let x = 0; x <= W; x += 20) d += ` L${x} ${(y - amp * (0.5 + 0.5 * Math.sin(x / W * Math.PI * waves + ph))).toFixed(1)}`;
    return `<path d="${d} L${W} ${H} Z" fill="${col}"/>`;
  }
  const rectG = (y, col, h = H) => `<rect x="0" y="${y}" width="${W}" height="${h - y}" fill="${col}"/>`;
  function waves(y0, y1, col, n = 14) {
    let s = ''; for (let i = 0; i < n; i++) { const y = y0 + (y1 - y0) * rnd(), x = rnd() * W, w = 30 + rnd() * 60; s += `<path d="M${x} ${y} q${w / 4} -5 ${w / 2} 0 t${w / 2} 0" stroke="${col}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>`; }
    return s;
  }
  function pines(n, y0, y1, col, x0 = 0, x1 = W, s0 = 26) {
    let arr = []; for (let i = 0; i < n; i++) arr.push([x0 + (x1 - x0) * rnd(), y0 + (y1 - y0) * rnd()]);
    arr.sort((a, b) => a[1] - b[1]);
    return arr.map(([x, y]) => { const s = s0 * (0.7 + (y - y0) / (y1 - y0 + 1) * .6); return `<polygon points="${x},${y - s * 2.4} ${x - s * .7},${y} ${x + s * .7},${y}" fill="${col}"/>`; }).join('');
  }
  function trees(n, y0, y1, col, x0 = 0, x1 = W) {
    let s = ''; for (let i = 0; i < n; i++) { const x = x0 + (x1 - x0) * rnd(), y = y0 + (y1 - y0) * rnd(), r = 12 + rnd() * 10; s += `<rect x="${x - 2}" y="${y - 4}" width="4" height="14" fill="#5b4636"/><circle cx="${x}" cy="${y - r * .6}" r="${r}" fill="${col}"/>`; }
    return s;
  }
  function castle(x, y, s, c = '#E9E2D3', roof = '#7A4A3A') {
    const t = (dx, w, h) => `<rect x="${x + dx * s}" y="${y - h * s}" width="${w * s}" height="${h * s}" fill="${c}"/>` + Array.from({ length: Math.floor(w / 8) }, (_, i) => `<rect x="${x + (dx + i * 8 + 1) * s}" y="${y - (h + 5) * s}" width="${5 * s}" height="${5 * s}" fill="${c}"/>`).join('');
    return t(0, 90, 40) + t(-14, 26, 72) + t(70, 30, 62) + `<polygon points="${x - 18 * s},${y - 72 * s} ${x - 1 * s},${y - 100 * s} ${x + 16 * s},${y - 72 * s}" fill="${roof}"/>` +
      `<polygon points="${x + 66 * s},${y - 62 * s} ${x + 85 * s},${y - 92 * s} ${x + 104 * s},${y - 62 * s}" fill="${roof}"/>` +
      `<rect x="${x + 36 * s}" y="${y - 20 * s}" width="${14 * s}" height="${20 * s}" rx="${7 * s}" fill="#3b3330"/>` +
      [10, 56].map(dx => `<rect x="${x + dx * s}" y="${y - 30 * s}" width="${6 * s}" height="${10 * s}" fill="#3b3330"/>`).join('');
  }
  function windmill(x, y, s, c = '#4b3b34', sail = '#F6F1E6') {
    let r = `<polygon points="${x - 14 * s},${y} ${x - 8 * s},${y - 70 * s} ${x + 8 * s},${y - 70 * s} ${x + 14 * s},${y}" fill="${c}"/><polygon points="${x - 11 * s},${y - 70 * s} ${x},${y - 84 * s} ${x + 11 * s},${y - 70 * s}" fill="${c}"/>`;
    for (let k = 0; k < 4; k++) { const a = k * 90 + 20; r += `<rect x="${x - 4 * s}" y="${y - 135 * s}" width="${12 * s}" height="${58 * s}" fill="${sail}" stroke="${c}" stroke-width="${1.5 * s}" transform="rotate(${a} ${x} ${y - 76 * s})"/>`; }
    return r + `<circle cx="${x}" cy="${y - 76 * s}" r="${4 * s}" fill="${c}"/>`;
  }
  function lighthouse(x, y, s) {
    let r = `<polygon points="${x - 18 * s},${y} ${x - 11 * s},${y - 120 * s} ${x + 11 * s},${y - 120 * s} ${x + 18 * s},${y}" fill="#fff"/>`;
    for (let k = 0; k < 3; k++) r += `<polygon points="${x - (17 - k * 2.3) * s},${y - (18 + k * 36) * s} ${x - (16 - k * 2.3) * s},${y - (34 + k * 36) * s} ${x + (16 - k * 2.3) * s},${y - (34 + k * 36) * s} ${x + (17 - k * 2.3) * s},${y - (18 + k * 36) * s}" fill="#D9463B"/>`;
    return r + `<rect x="${x - 13 * s}" y="${y - 140 * s}" width="${26 * s}" height="${20 * s}" fill="#2D3640"/><rect x="${x - 9 * s}" y="${y - 137 * s}" width="${18 * s}" height="${12 * s}" fill="#FFE08A"/><polygon points="${x - 15 * s},${y - 140 * s} ${x},${y - 156 * s} ${x + 15 * s},${y - 140 * s}" fill="#D9463B"/>`;
  }
  function cabin(x, y, s, c = '#B23A2E') {
    return `<rect x="${x}" y="${y - 34 * s}" width="${56 * s}" height="${34 * s}" fill="${c}"/><polygon points="${x - 6 * s},${y - 34 * s} ${x + 28 * s},${y - 58 * s} ${x + 62 * s},${y - 34 * s}" fill="#3a2f2c"/><rect x="${x + 8 * s}" y="${y - 24 * s}" width="${12 * s}" height="${10 * s}" fill="#fff"/><rect x="${x + 34 * s}" y="${y - 22 * s}" width="${12 * s}" height="${22 * s}" fill="#fff"/>`;
  }
  function rows(y0, y1, cols, n = 9, vx = 450) {
    let s = ''; for (let i = 0; i < n; i++) {
      const a = -0.2 + 1.4 * i / n, b = -0.2 + 1.4 * (i + .55) / n;
      s += `<polygon points="${vx + (a * W - vx) * 0.05},${y0} ${vx + (b * W - vx) * 0.05},${y0} ${b * W * 1.6 - W * .3},${y1} ${a * W * 1.6 - W * .3},${y1}" fill="${cols[i % cols.length]}"/>`;
    }
    return s;
  }
  function drone(x, y, s = 1, c = '#12151A') {
    return `<g transform="translate(${x} ${y}) scale(${s})" fill="${c}"><rect x="-16" y="-7" width="32" height="14" rx="6"/><rect x="-44" y="-3" width="88" height="5" rx="2.5"/><ellipse cx="-44" cy="-8" rx="20" ry="3.2" opacity=".75"/><ellipse cx="44" cy="-8" rx="20" ry="3.2" opacity=".75"/><rect x="-46" y="-9" width="4" height="8"/><rect x="42" y="-9" width="4" height="8"/><circle cx="0" cy="9" r="5"/></g>`;
  }
  function aurora() {
    let s = `<defs><linearGradient id="au" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6EF2C2" stop-opacity="0"/><stop offset=".5" stop-color="#6EF2C2" stop-opacity=".55"/><stop offset="1" stop-color="#3BB3FF" stop-opacity="0"/></linearGradient></defs>`;
    for (let k = 0; k < 3; k++) s += `<path d="M-50 ${120 + k * 30} C 200 ${20 + k * 40}, 420 ${200 - k * 20}, 950 ${70 + k * 35} L 950 ${170 + k * 35} C 420 ${300 - k * 20}, 200 ${120 + k * 40}, -50 ${220 + k * 30} Z" fill="url(#au)" opacity="${.8 - k * .2}"/>`;
    for (let i = 0; i < 40; i++) s += `<circle cx="${rnd() * W}" cy="${rnd() * 200}" r="${rnd() * 1.8 + .5}" fill="#fff" opacity=".8"/>`;
    return s;
  }
  function towers(x, y, s) {
    let r = '';
    [[0, 40, 120, '#E7DCC8', '#2F5D50'], [48, 30, 90, '#D8CBB4', '#B4532A'], [90, 44, 150, '#EFE6D4', '#2F5D50'], [146, 34, 100, '#DCCFB8', '#B4532A']].forEach(([dx, w, h, c, rf]) => {
      r += `<rect x="${x + dx * s}" y="${y - h * s}" width="${w * s}" height="${h * s}" fill="${c}"/><polygon points="${x + dx * s - 3 * s},${y - h * s} ${x + (dx + w / 2) * s},${y - (h + w * 1.5) * s} ${x + (dx + w) * s + 3 * s},${y - h * s}" fill="${rf}"/>`;
      for (let k = 0; k < 3; k++) r += `<rect x="${x + (dx + w / 2 - 4) * s}" y="${y - (h - 20 - k * 28) * s}" width="${8 * s}" height="${12 * s}" fill="#3b3330" opacity=".7"/>`;
    });
    return r;
  }
  const S = {
    rhein: () => sky('#9ED9F0', '#E8F6FB') + sun(740, 90, 40) + cloud(200, 80) + hills(250, 70, '#7FB77E', 2.2) + `<path d="M0 360 C 200 300, 380 330, 520 300 S 800 260, 900 280 L900 420 L0 420Z" fill="#4E9BC2"/>` + waves(300, 400, '#fff', 8) + hills(330, 40, '#5E9C5A', 1.5, 2) + rows(330, 420, ['#6FA24F', '#86B85E'], 10, 700) + castle(560, 250, 1.05),
    alpsee: () => sky('#7FC7EE', '#DFF2FB') + cloud(650, 70, 1.1) + ridge(240, 170, '#7C8BA6', 8, true, '#fff') + ridge(270, 90, '#5F7590', 7, true, null) + rectG(300, '#2E8FB0') + waves(310, 400, '#BDE9F5', 14) + hills(330, 26, '#4F8C4D', 3) + pines(18, 330, 420, '#2F5D3A', 0, 280, 22) + pines(14, 330, 420, '#2F5D3A', 650, 900, 22),
    peak: () => sky('#6FB8EA', '#E3F3FC') + sun(150, 90, 34) + `<polygon points="420,40 520,230 610,300 250,300 330,200" fill="#8C97AE"/><polygon points="420,40 455,110 430,105 405,130 385,110" fill="#fff"/>` + ridge(300, 110, '#6E7E98', 8, true, '#fff') + hills(330, 40, '#6BAA5C', 2) + rectG(360, '#2E95B8') + waves(365, 415, '#CFF0F8', 9) + cabin(150, 340, .9, '#A0442E'),
    burgberg: () => sky('#8FD0F0', '#E9F7FC') + ridge(220, 150, '#8796B0', 7, true, '#fff') + hills(310, 110, '#6FA963', 1, 1.2) + castle(380, 205, .9, '#EEE7D8', '#6E3E2F') + hills(380, 30, '#4F8A49', 2) + trees(10, 360, 420, '#3F7A3C'),
    ardennen: () => sky('#A9D7EE', '#EDF8FC') + cloud(220, 90, 1.2) + hills(230, 80, '#5D9A62', 2, 1) + hills(290, 70, '#447F4D', 2.5, 2.5) + `<path d="M0 420 C 250 360, 300 380, 450 340 S 700 330, 900 360 L900 420Z" fill="#5AA0C9"/>` + pines(26, 250, 340, '#2D5B39', 0, 900, 18) + trees(8, 360, 410, '#3E7A3E'),
    tulpen: () => sky('#9CD4F1', '#F1F9FD') + cloud(170, 80, 1) + cloud(740, 110, .8) + rectG(270, '#86B65E') + windmill(640, 285, 1.3) + windmill(220, 278, .8) + rows(285, 420, ['#E8423C', '#F6C33B', '#EB6FA3', '#F7F2E8', '#E8423C', '#9B59D0'], 11),
    burgtal: () => sky('#A3D5EF', '#EEF8FC') + hills(220, 90, '#6FA567', 1.5, .5) + `<polygon points="560,330 600,190 660,170 720,200 760,330" fill="#B9A68B"/>` + castle(590, 175, .9) + hills(320, 50, '#4E8C4B', 2.2, 3) + `<path d="M0 400 C 300 350, 500 380, 900 340 L900 420 L0 420Z" fill="#4E9BC2"/>` + trees(12, 330, 380, '#3A733A', 0, 520),
    lavendel: () => sky('#F8C98E', '#FCEBD5') + sun(700, 120, 46, '#FFF1C4') + hills(240, 50, '#C9B27C', 1.6) + trees(5, 240, 260, '#5D7F3D', 80, 520) + rows(260, 420, ['#7E5CC2', '#A5D06A'], 14),
    kueste: () => sky('#5DB8EE', '#DDF1FB') + sun(160, 80, 38) + rectG(250, '#1F8FC4') + waves(260, 400, '#BFEAFA', 18) + `<polygon points="560,240 620,170 700,150 780,170 900,140 900,420 640,420 600,330" fill="#C98E5B"/><polygon points="600,330 640,420 560,420" fill="#A86E43"/>` + `<path d="M0 420 L0 360 C 200 380, 350 400, 600 420Z" fill="#F2D9A2"/>`,
    bogen: () => sky('#78C8F2', '#E6F6FD') + cloud(720, 70, 1) + rectG(240, '#1A86BE') + waves(250, 410, '#BDE6F8', 18) + `<path d="M300 420 L330 250 C 340 180, 420 160, 470 180 C 520 160, 600 170, 620 260 L640 420 L560 420 L545 330 C 530 280, 460 270, 430 300 C 410 320, 405 380, 400 420Z" fill="#D9A26A"/><path d="M640 420 L660 300 C 700 270, 760 280, 800 320 L 820 420Z" fill="#C88B54"/>` + `<path d="M0 420 L0 380 C 120 370, 220 400, 300 420Z" fill="#F3DEAE"/>`,
    klippen: () => sky('#A8CBE0', '#E6F0F6') + cloud(260, 90, 1.3, '#fff', .9) + cloud(680, 60, 1) + rectG(250, '#3D7FA6') + waves(260, 410, '#CFE6F2', 16) + `<polygon points="420,420 470,200 900,170 900,420" fill="#5D4A3E"/><path d="M470 200 C 600 185, 760 175, 900 170 L900 200 C 760 210, 600 215, 470 215Z" fill="#5FA54E"/>` + `<polygon points="470,215 520,420 420,420" fill="#4A3A31"/>`,
    highlands: () => sky('#9DB9CF', '#E4EDF3') + cloud(620, 80, 1.4, '#fff', .9) + ridge(230, 120, '#7D8B6B', 6, false) + ridge(270, 80, '#61704F', 7, false) + rectG(300, '#4F7E98') + waves(305, 360, '#C8DDE8', 8) + hills(370, 40, '#7C8F4A', 2) + `<rect x="0" y="390" width="900" height="30" fill="#9A7A5C"/>` + castle(140, 330, .6, '#B9B0A0', '#5B5650'),
    duenen: () => sky('#8DCFEF', '#EAF7FD') + sun(150, 90, 34) + rectG(260, '#2B8DBC') + waves(265, 330, '#C8ECF9', 10) + `<path d="M0 420 L0 330 C 150 290, 260 320, 380 300 S 650 280, 900 320 L900 420Z" fill="#EBCB8B"/><path d="M0 420 L0 370 C 200 340, 300 370, 500 350 S 800 340, 900 370 L900 420Z" fill="#DDB872"/>` + Array.from({ length: 30 }, () => `<path d="M${rnd() * 900} ${350 + rnd() * 60} l4 -16 l4 16" stroke="#8BA55A" stroke-width="2" fill="none"/>`).join('') + lighthouse(650, 320, 1.15),
    schweden: () => sky('#F3B48C', '#FCE3CF') + sun(660, 210, 46, '#FFE3B0') + rectG(240, '#3F7DA5') + waves(250, 330, '#F7C9A6', 10) + hills(330, 30, '#3E6E48', 3) + pines(30, 280, 420, '#24463A', 0, 360, 24) + pines(20, 300, 420, '#24463A', 620, 900, 24) + cabin(430, 360, 1.1),
    fjord: () => sky('#8FC3E6', '#E4F2FA') + cloud(450, 70, 1.1) + `<polygon points="0,420 0,90 120,60 220,140 330,420" fill="#5E7187"/><polygon points="900,420 900,70 780,50 690,120 590,420" fill="#4F6378"/><polygon points="0,90 120,60 150,85 90,100 40,120" fill="#fff"/><polygon points="900,70 780,50 760,75 830,90" fill="#fff"/>` + `<polygon points="330,420 410,250 500,250 590,420" fill="#2A7AA8"/>` + waves(300, 410, '#CFE9F7', 6) + `<path d="M210 140 C 215 200, 225 260, 240 300" stroke="#DFF3FB" stroke-width="7" fill="none"/>` + `<polygon points="440,330 470,330 478,342 432,342" fill="#C0392B"/>`,
    vulkan: () => sky('#5E6E86', '#C9D3DE') + `<path d="M520 60 C 560 10, 620 40, 600 0" stroke="#D7DDE4" stroke-width="30" opacity=".5" fill="none" stroke-linecap="round"/>` + `<polygon points="300,300 480,90 560,90 760,300" fill="#3A3F48"/><polygon points="480,90 560,90 590,130 450,130" fill="#E86A3A"/>` + ridge(300, 60, '#4B5361', 8, false, null) + rectG(310, '#2E3138') + `<polygon points="0,180 170,170 190,340 0,350" fill="#4E5866"/><path d="M0 180 L170 170 L172 178 L0 190Z" fill="#6D8C5E"/><rect x="110" y="176" width="34" height="170" fill="#E4F4FB"/><ellipse cx="127" cy="345" rx="48" ry="12" fill="#E4F4FB" opacity=".8"/>` + `<path d="M0 420 L0 350 C 300 330, 600 360, 900 340 L900 420Z" fill="#1C1F24"/>` + waves(370, 410, '#7B8796', 6),
    aurora: () => sky('#0D1B33', '#1E3B5C') + aurora() + rectG(300, '#22405F') + waves(305, 345, '#6EF2C2', 8) + `<path d="M0 420 L0 340 C 300 330, 600 350, 900 335 L900 420Z" fill="#E8F0F7"/>` + pines(28, 330, 420, '#0F2A2A', 0, 900, 24),
    altstadt: () => sky('#9DCDEB', '#EEF7FC') + cloud(600, 70, 1) + rectG(300, '#3F85AE') + waves(305, 345, '#CFE7F4', 8) + towers(230, 330, 1.25) + `<rect x="0" y="330" width="900" height="90" fill="#7E9F6A"/>` + trees(10, 360, 410, '#3E6E3E'),
    strand: () => sky('#A5D5EE', '#F1F9FD') + sun(720, 100, 34) + rectG(250, '#3E8DB8') + waves(255, 320, '#D4EEF9', 10) + `<path d="M0 420 L0 320 C 300 300, 600 320, 900 300 L900 420Z" fill="#F1DDAA"/>` + pines(24, 330, 420, '#2E5B3B', 0, 900, 26),
    felsen: () => sky('#B4D9EE', '#F1F8FC') + hills(260, 50, '#6E9C5E', 2) + `<path d="M120 420 L140 200 C 150 170, 190 170, 200 200 L210 420Z M230 420 L250 160 C 262 130, 300 130, 310 160 L320 420Z M340 420 L355 220 C 365 195, 395 195, 400 220 L410 420Z" fill="#C49B6B"/>` + castle(560, 270, .95) + hills(330, 40, '#4D8448', 2.5, 1) + `<path d="M0 420 C 300 360, 600 400, 900 360 L900 420Z" fill="#4F97BE"/>` + pines(14, 330, 380, '#2C5A35', 420, 900, 18),
    tatra: () => sky('#7DBDEA', '#E2F1FB') + ridge(250, 190, '#7D879A', 9, true, '#fff') + ridge(300, 90, '#5E6B80', 8, true) + hills(340, 40, '#4E8A50', 2.2) + pines(30, 330, 420, '#2B5534', 0, 900, 20) + castle(620, 330, .55, '#CFC6B5', '#6B4A3C'),
    smaragd: () => sky('#8CCDF0', '#E8F6FD') + ridge(220, 150, '#8996AA', 8, true, '#fff') + hills(290, 80, '#4E8C4E', 2, 2) + `<path d="M380 420 C 420 360, 360 330, 430 290 C 480 260, 460 250, 520 240 L560 240 C 520 260, 540 280, 500 300 C 450 330, 520 370, 520 420Z" fill="#20B8A0"/>` + waves(300, 410, '#BFF5EA', 5) + pines(22, 320, 420, '#285833', 0, 360, 22) + pines(18, 320, 420, '#285833', 560, 900, 22),
    schwarzmeer: () => sky('#77C2EC', '#E4F4FC') + sun(180, 80, 36) + ridge(220, 110, '#7E8EA0', 7, true, '#fff', 450, 900) + rectG(260, '#1E6FA6') + waves(265, 400, '#C2E4F5', 16) + `<polygon points="560,260 640,230 900,220 900,420 700,420" fill="#B78C61"/><path d="M640 230 C 750 220, 840 215, 900 220 L900 240 C 820 240, 740 245, 650 250Z" fill="#6FA55A"/>` + `<path d="M0 420 L0 370 C 200 360, 400 390, 520 420Z" fill="#EFD8A4"/>`,
  karpaten: () => sky('#7FC3EC', '#E6F4FC') + sun(770, 80, 34) + cloud(250, 70, 1) + ridge(230, 170, '#7F8CA4', 9, true, '#fff') + ridge(275, 90, '#5F7390', 8, true) + hills(320, 70, '#5E9A55', 1.3, .4) +
      `<path d="M640 420 C 560 400, 720 380, 640 365 S 560 350, 650 338 S 720 325, 620 315 S 560 306, 640 298" stroke="#3E3A3A" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M640 420 C 560 400, 720 380, 640 365 S 560 350, 650 338 S 720 325, 620 315 S 560 306, 640 298" stroke="#F3EBDD" stroke-width="2" stroke-dasharray="8 8" fill="none"/>` +
      `<path d="M80 420 L110 300 C 130 270, 200 262, 230 290 L260 420Z" fill="#8E8170"/>` + castle(118, 285, .78, '#F1EBDF', '#B4532A') +
      pines(16, 340, 420, '#2B5534', 260, 560, 20) + pines(14, 330, 420, '#2B5534', 740, 900, 20),
  };
  const DRONE = { rhein: [300, 120], alpsee: [460, 150], peak: [690, 160], burgberg: [640, 110], ardennen: [600, 140], tulpen: [430, 140], burgtal: [300, 120],
    lavendel: [340, 130], kueste: [420, 130], bogen: [230, 120], klippen: [300, 150], highlands: [330, 130], duenen: [430, 120], schweden: [250, 120],
    fjord: [450, 180], vulkan: [740, 150], aurora: [450, 230], altstadt: [700, 160], strand: [360, 140], felsen: [760, 140], tatra: [450, 130], smaragd: [700, 120], schwarzmeer: [430, 120], karpaten: [430, 150] };
  window.scene = function (name, k = 7) {
    seed = k * 7919 + 17;
    const [dx, dy] = DRONE[name] || [450, 120];
    const dark = name === 'aurora' || name === 'vulkan';
    return `<svg viewBox="0 0 ${W} ${H}" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">${S[name]()}${drone(dx, dy, 1.1, dark ? '#E8EEF3' : '#12151A')}</svg>`;
  };
})();
