/*
 * Ilustrasi komoditi (SVG) untuk rujukan pembanci.
 * Semua gambar dilukis dalam kod, jadi tidak memerlukan internet.
 *
 *   window.gambarKomoditi(nama, kumpulan) -> rentetan <svg>
 *
 * Padanan dibuat ikut kata kunci dalam nama jenis komoditi (lihat PETA di
 * bawah). Komoditi baru yang tiada padanan akan mendapat gambar umum
 * mengikut kumpulan (buah / sayur daun / lain-lain).
 */
(function () {
  'use strict';
  let uid = 0;
  const P = () => 'kg' + (++uid) + '_';
  const f = n => (Math.round(n * 10) / 10).toString();
  const rad = d => d * Math.PI / 180;
  const pol = (cx, cy, r, deg) => [cx + r * Math.cos(rad(deg)), cy + r * Math.sin(rad(deg))];

  const rg = (id, a, b, cx = '35%', cy = '30%') =>
    `<radialGradient id="${id}" cx="${cx}" cy="${cy}" r="75%"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient>`;
  const lg = (id, a, b, x2 = 0, y2 = 1) =>
    `<linearGradient id="${id}" x1="0" y1="0" x2="${x2}" y2="${y2}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
  const leafPath = (L, w) =>
    `M0 0 C${f(L * .3)} ${f(-w)} ${f(L * .75)} ${f(-w)} ${f(L)} 0 C${f(L * .75)} ${f(w)} ${f(L * .3)} ${f(w)} 0 0Z`;
  const leaf = (x, y, rot, L, w, fill, vein = 'rgba(255,255,255,.45)') =>
    `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(rot)})"><path d="${leafPath(L, w)}" fill="${fill}"/>` +
    `<path d="M2 0 L${f(L * .92)} 0" stroke="${vein}" stroke-width="1.5" fill="none"/></g>`;
  const shine = (cx, cy, rx, ry, rot = -30) =>
    `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" transform="rotate(${rot} ${cx} ${cy})" fill="#fff" opacity=".3"/>`;
  const svg = (defs, body) =>
    `<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs>${defs}</defs>${body}</svg>`;

  // ---------------- Buah-buahan ----------------
  function betik() {
    const p = P();
    let seeds = '';
    for (let i = 0; i < 10; i++) seeds += `<circle cx="${138 + (i % 2 ? 5 : -5)}" cy="${f(96 + i * 5.2)}" r="3.3" fill="#212121"/>`;
    return svg(rg(p + 's', '#e6ee9c', '#689f38') + rg(p + 'f', '#ffb74d', '#e64a19'),
      `<g transform="rotate(-18 75 100)"><ellipse cx="75" cy="105" rx="38" ry="68" fill="url(#${p}s)"/>` +
      `<rect x="70" y="30" width="10" height="12" rx="3" fill="#6d4c41"/>${shine(62, 80, 8, 22, 0)}</g>` +
      `<g transform="rotate(15 138 118)"><ellipse cx="138" cy="118" rx="36" ry="62" fill="#7cb342"/>` +
      `<ellipse cx="138" cy="118" rx="30" ry="56" fill="url(#${p}f)"/>` +
      `<ellipse cx="138" cy="122" rx="13" ry="32" fill="#ffcc80" opacity=".85"/>${seeds}</g>`);
  }

  function ciku() {
    const p = P();
    let seeds = '';
    for (let k = 0; k < 4; k++) {
      const a = k * 90 + 45, [x, y] = pol(140, 135, 15, a);
      seeds += `<ellipse cx="${f(x)}" cy="${f(y)}" rx="4" ry="9" transform="rotate(${a + 90} ${f(x)} ${f(y)})" fill="#212121"/>`;
    }
    return svg(rg(p + 's', '#bcaaa4', '#5d4037') + rg(p + 'f', '#e8b984', '#a86b32'),
      `<circle cx="80" cy="100" r="52" fill="url(#${p}s)"/><path d="M80 48 Q78 38 84 32" stroke="#4e342e" stroke-width="4" fill="none"/>` +
      shine(62, 78, 12, 20) +
      `<circle cx="140" cy="135" r="40" fill="#5d4037"/><circle cx="140" cy="135" r="35" fill="url(#${p}f)"/>${seeds}` +
      `<circle cx="140" cy="135" r="4" fill="#f3d2a2"/>`);
  }

  function durian() {
    const p = P(), cx = 100, cy = 112, rx = 62, ry = 70;
    const on = (d, s) => [cx + rx * s * Math.cos(rad(d)), cy + ry * s * Math.sin(rad(d))];
    let spikes = '', bumps = '';
    for (let d = 0; d < 360; d += 18) {
      const [x1, y1] = on(d - 7, 1), [x2, y2] = on(d + 7, 1), [tx, ty] = on(d, 1.2);
      spikes += `<polygon points="${f(x1)},${f(y1)} ${f(tx)},${f(ty)} ${f(x2)},${f(y2)}" fill="#7cb342" stroke="#33691e" stroke-width="1"/>`;
    }
    for (let y = 52, row = 0; y <= 176; y += 14, row++) {
      for (let x = 44 + (row % 2) * 7; x <= 156; x += 14) {
        if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 0.8) continue;
        bumps += `<polygon points="${x},${y - 6} ${x - 5},${y + 4} ${x + 5},${y + 4}" fill="#8bc34a" stroke="#33691e" stroke-width=".8"/>`;
      }
    }
    return svg(rg(p + 's', '#d4e157', '#558b2f'),
      `<path d="M100 42 L100 22" stroke="#5d4037" stroke-width="9" stroke-linecap="round"/>${spikes}` +
      `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="url(#${p}s)"/>${bumps}${shine(78, 80, 12, 24)}`);
  }

  function mangga() {
    const p = P();
    return svg(lg(p + 's', '#c0ca33', '#ff8f00', 1, 1),
      `<path d="M100 44 C150 40 172 92 162 132 C152 172 110 184 84 168 C54 150 38 112 52 82 C62 58 78 46 100 44Z" fill="url(#${p}s)"/>` +
      `<path d="M100 44 Q96 34 92 28" stroke="#5d4037" stroke-width="4" fill="none"/>` +
      leaf(96, 34, -30, 62, 13, '#388e3c') + shine(78, 86, 10, 26, -25));
  }

  function manggis() {
    const p = P();
    let calyx = '', seg = '';
    for (const r of [-165, -120, -60, -15]) calyx += leaf(100, 62, r, 30, 11, '#7cb342', 'rgba(0,0,0,.2)');
    for (let k = 0; k < 6; k++) {
      const [x, y] = pol(152, 152, 21, k * 60);
      seg += `<line x1="152" y1="152" x2="${f(x)}" y2="${f(y)}" stroke="#d6d6d6" stroke-width="1.5"/>`;
    }
    return svg(rg(p + 's', '#a3508f', '#3a0b2c'),
      `<rect x="96" y="40" width="8" height="20" rx="3" fill="#6d4c41"/>` +
      `<circle cx="100" cy="118" r="60" fill="url(#${p}s)"/>${calyx}${shine(78, 98, 12, 22)}` +
      `<circle cx="152" cy="152" r="28" fill="#4a1238"/><circle cx="152" cy="152" r="21" fill="#fafafa"/>${seg}`);
  }

  function nanas() {
    const p = P();
    let grid = '', dots = '', crown = '';
    for (let k = -7; k <= 7; k++) {
      grid += `<line x1="${40 + k * 14}" y1="70" x2="${160 + k * 14}" y2="195"/><line x1="${160 + k * 14}" y1="70" x2="${40 + k * 14}" y2="195"/>`;
    }
    for (let y = 84, row = 0; y <= 184; y += 14, row++)
      for (let x = 58 + (row % 2) * 7; x <= 146; x += 14) dots += `<circle cx="${x}" cy="${y}" r="2.2"/>`;
    const rots = [-150, -132, -112, -90, -68, -48, -30], lens = [44, 56, 66, 74, 66, 56, 44];
    rots.forEach((r, i) => { crown += leaf(100, 82, r, lens[i], 7, i % 2 ? '#2e7d32' : '#43a047'); });
    return svg(rg(p + 's', '#ffd54f', '#ef6c00') + `<clipPath id="${p}c"><ellipse cx="100" cy="132" rx="44" ry="56"/></clipPath>`,
      `<ellipse cx="100" cy="132" rx="44" ry="56" fill="url(#${p}s)"/>` +
      `<g clip-path="url(#${p}c)" stroke="#a65a00" stroke-width="2" opacity=".55">${grid}</g>` +
      `<g clip-path="url(#${p}c)" fill="#fff3b0" opacity=".75">${dots}</g>${crown}${shine(84, 112, 8, 20)}`);
  }

  function nangka(cempedak) {
    const p = P(), rx = cempedak ? 40 : 55, ry = cempedak ? 80 : 76;
    let bumps = '';
    for (let y = 30, row = 0; y <= 190; y += 9, row++)
      for (let x = 40 + (row % 2) * 4.5; x <= 160; x += 9) bumps += `<circle cx="${f(x)}" cy="${y}" r="2.6"/>`;
    return svg(rg(p + 's', cempedak ? '#d9c766' : '#cddc39', cempedak ? '#8d6e2f' : '#689f38') +
      `<clipPath id="${p}c"><ellipse cx="100" cy="110" rx="${rx}" ry="${ry}"/></clipPath>`,
      `<rect x="95" y="16" width="10" height="22" rx="4" fill="#5d4037"/>` +
      `<ellipse cx="100" cy="110" rx="${rx}" ry="${ry}" fill="url(#${p}s)"/>` +
      `<g clip-path="url(#${p}c)" fill="#33691e" opacity=".35">${bumps}</g>${shine(80, 80, 10, 26, -15)}`);
  }

  function pisang() {
    const p = P();
    const B = 'M0 0 Q18 88 100 108 Q112 110 110 100 Q34 80 14 -2 Z';
    let b = '';
    for (const r of [16, 2, -12]) {
      b += `<g transform="translate(62 42) rotate(${r})"><path d="${B}" fill="url(#${p}s)" stroke="#e0a800" stroke-width="1"/>` +
        `<path d="M8 6 Q26 76 96 98" stroke="#fffde7" stroke-width="3" opacity=".6" fill="none"/>` +
        `<circle cx="109" cy="104" r="3.5" fill="#5d4037"/></g>`;
    }
    return svg(lg(p + 's', '#fff59d', '#f9a825', 1, 0),
      `<path d="M62 44 L50 20" stroke="#558b2f" stroke-width="11" stroke-linecap="round"/>${b}`);
  }

  function rambutan() {
    const p = P();
    let hairs = '';
    for (let d = 0; d < 360; d += 10) {
      const [x1, y1] = pol(92, 105, 46, d), [cx, cy] = pol(92, 105, 60, d - 8), [x2, y2] = pol(92, 105, 66, d + 6);
      hairs += `<path d="M${f(x1)} ${f(y1)} Q${f(cx)} ${f(cy)} ${f(x2)} ${f(y2)}" stroke="#e53935" stroke-width="2.6" stroke-linecap="round" fill="none"/>` +
        `<circle cx="${f(x2)}" cy="${f(y2)}" r="1.8" fill="#cddc39"/>`;
    }
    return svg(rg(p + 's', '#ff6e6e', '#b71c1c') + rg(p + 'w', '#ffffff', '#e4e1cc'),
      `${hairs}<circle cx="92" cy="105" r="50" fill="url(#${p}s)"/>${shine(74, 84, 12, 20)}` +
      `<path d="M124 162 A28 28 0 0 0 180 162 Z" fill="#c62828"/>` +
      `<ellipse cx="152" cy="150" rx="20" ry="24" fill="url(#${p}w)" opacity=".95"/>${shine(146, 140, 5, 9)}`);
  }

  function tembikai() {
    const p = P();
    const seeds = [[70, 140], [90, 152], [110, 152], [130, 140], [80, 165], [100, 172], [120, 165], [100, 145]];
    return svg(rg(p + 'w', '#66bb6a', '#1b5e20') + rg(p + 'r', '#ff8a80', '#e53935', '50%', '5%'),
      `<ellipse cx="122" cy="80" rx="60" ry="46" fill="url(#${p}w)"/>` +
      `<g stroke="#1b5e20" stroke-width="5" fill="none" opacity=".6"><path d="M80 50 Q120 80 90 116"/><path d="M110 36 Q140 80 118 125"/><path d="M142 38 Q168 80 150 120"/></g>` +
      `<path d="M20 125 A80 80 0 0 0 180 125 Z" fill="#2e7d32"/><path d="M28 125 A72 72 0 0 0 172 125 Z" fill="#f1f8e9"/>` +
      `<path d="M34 125 A66 66 0 0 0 166 125 Z" fill="url(#${p}r)"/>` +
      seeds.map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="2.6" ry="4.6" fill="#212121"/>`).join(''));
  }

  function buahUmum() {
    const p = P();
    return svg(rg(p + 's', '#ffcc80', '#ef6c00'),
      `<circle cx="100" cy="112" r="60" fill="url(#${p}s)"/><path d="M100 54 Q98 40 104 32" stroke="#5d4037" stroke-width="5" fill="none"/>` +
      leaf(102, 40, -25, 48, 12, '#43a047') + shine(80, 92, 12, 22));
  }

  // ---------------- Sayur-sayuran ----------------
  function leafy(o) {
    const c = Object.assign({ leaf: '#2e7d32', leaf2: '#43a047', stem: '#c5e1a5', w: .45, L: 62, n: 7, spread: 110,
      stemW: 6, stemLen: 70, bunga: false }, o);
    const items = [];
    for (let i = 0; i < c.n; i++) {
      const mid = (c.n - 1) / 2, ang = -90 + (i - mid) * (c.spread / Math.max(1, c.n - 1));
      const S = c.stemLen + (i % 2) * 10 - Math.abs(i - mid) * 5;
      const [ex, ey] = pol(100, 186, S, ang);
      items.push({ d: Math.abs(i - mid), s: `<line x1="100" y1="186" x2="${f(ex)}" y2="${f(ey)}" stroke="${c.stem}" stroke-width="${c.stemW}" stroke-linecap="round"/>` +
        leaf(ex, ey, ang, c.L, c.L * c.w, i % 2 ? c.leaf : c.leaf2) +
        (c.bunga && i % 2 === 0 ? `<g fill="#fdd835">${[0, 1, 2].map(k => { const [bx, by] = pol(ex, ey, c.L + 6, ang + (k - 1) * 10); return `<circle cx="${f(bx)}" cy="${f(by)}" r="4"/>`; }).join('')}</g>` : '') });
    }
    items.sort((a, b) => b.d - a.d);
    // Dikecilkan sedikit supaya hujung daun tidak terpotong di tepi
    return svg('', `<g transform="translate(100 120) scale(.84) translate(-100 -120)">` +
      items.map(x => x.s).join('') + `<rect x="88" y="172" width="24" height="10" rx="3" fill="#8d6e63"/></g>`);
  }

  function kubis() {
    const p = P();
    let veins = '', outer = '';
    for (const d of [-172, -125, -55, -8]) outer += leaf(100, 152, d, 72, 40, '#7cb342');
    for (const k of [-2, -1, 0, 1, 2]) veins += `<path d="M100 168 Q${100 + k * 26} 112 ${100 + k * 40} 58"/>`;
    return svg(rg(p + 's', '#e6ee9c', '#689f38'),
      `${outer}<circle cx="100" cy="112" r="58" fill="url(#${p}s)"/>` +
      `<g stroke="#f1f8e9" stroke-width="2.5" fill="none" opacity=".6">${veins}</g>` +
      `<path d="M46 104 Q100 70 154 104" stroke="#9ccc65" stroke-width="4" fill="none"/>${shine(80, 90, 12, 18)}`);
  }

  function florets(colA, colB, stroke, leaves, trunk) {
    const p = P();
    let fl = '';
    const pts = [[100, 62], [76, 72], [124, 72], [60, 92], [88, 88], [112, 88], [140, 92], [70, 112], [100, 108], [130, 112], [86, 126], [114, 126]];
    pts.forEach(([x, y]) => { fl += `<circle cx="${x}" cy="${y}" r="17" fill="url(#${p}f)" stroke="${stroke}" stroke-width="1"/>`; });
    let lv = '';
    if (leaves) for (const d of [-178, -140, -40, -2]) lv += leaf(100, 140, d, 78, 32, '#388e3c');
    const tr = trunk ? `<path d="M86 192 L92 120 L108 120 L114 192 Z" fill="#9ccc65"/><path d="M100 150 L76 112 M100 150 L124 112 M100 140 L100 100" stroke="#9ccc65" stroke-width="8" stroke-linecap="round"/>` : '';
    const front = leaves ? leaf(58, 176, -55, 62, 24, '#43a047') + leaf(142, 176, -125, 62, 24, '#43a047') : '';
    return svg(rg(p + 'f', colA, colB), lv + tr + fl + front);
  }

  function bendi() {
    const p = P();
    const pod = `<path d="M0 0 C12 10 14 60 4 110 L0 120 L-4 110 C-14 60 -12 10 0 0Z" fill="url(#${p}s)"/>` +
      `<g stroke="#33691e" stroke-width="1.3" fill="none" opacity=".55"><path d="M0 6 L0 112"/><path d="M-6 20 Q-8 60 -2 108"/><path d="M6 20 Q8 60 2 108"/></g>` +
      `<path d="M-10 2 Q0 -14 10 2 Z" fill="#33691e"/>`;
    return svg(lg(p + 's', '#aed581', '#558b2f', 1, 0),
      [[70, 46, -16], [130, 46, 16], [100, 38, 0]].map(([x, y, r]) => `<g transform="translate(${x} ${y}) rotate(${r})">${pod}</g>`).join(''));
  }

  function cili() {
    const p = P();
    const C = 'M0 0 C30 10 40 60 30 110 C26 128 18 140 10 146 C18 120 18 70 -6 20 Z';
    const one = (fill, x, y, r) => `<g transform="translate(${x} ${y}) rotate(${r})"><path d="${C}" fill="${fill}"/>` +
      `<path d="M8 14 C22 30 26 70 20 110" stroke="#fff" stroke-width="3" opacity=".35" fill="none"/>` +
      `<path d="M0 2 Q-6 -12 4 -22" stroke="#2e7d32" stroke-width="5" fill="none" stroke-linecap="round"/><ellipse cx="0" cy="2" rx="9" ry="5" fill="#388e3c"/></g>`;
    return svg(rg(p + 'r', '#ff6e6e', '#c62828') + rg(p + 'g', '#9ccc65', '#33691e'),
      one(`url(#${p}g)`, 118, 46, 14) + one(`url(#${p}r)`, 70, 38, -10));
  }

  function jagung(bijian) {
    const p = P();
    const husk = bijian ? '#d7ccc8' : '#7cb342', husk2 = bijian ? '#bcaaa4' : '#9ccc65';
    let k = '';
    for (let y = 38, row = 0; y <= 176; y += 8, row++)
      for (let x = 72 + (row % 2) * 4; x <= 128; x += 8) k += `<rect x="${f(x - 3.3)}" y="${f(y - 3.3)}" width="6.6" height="6.6" rx="2.6"/>`;
    return svg(rg(p + 'k', bijian ? '#ffd54f' : '#fff59d', bijian ? '#e65100' : '#f9a825') +
      `<clipPath id="${p}c"><ellipse cx="100" cy="105" rx="28" ry="72"/></clipPath>`,
      `<path d="M100 190 C40 150 50 80 78 30 C70 90 80 150 100 190Z" fill="${husk}"/>` +
      `<path d="M100 190 C160 150 150 80 122 30 C130 90 120 150 100 190Z" fill="${husk}"/>` +
      `<ellipse cx="100" cy="105" rx="28" ry="72" fill="${bijian ? '#ef8f00' : '#fbc02d'}"/>` +
      `<g clip-path="url(#${p}c)" fill="url(#${p}k)">${k}</g>` +
      `<g stroke="#8d6e63" stroke-width="1.5" fill="none"><path d="M100 36 Q92 20 96 6"/><path d="M100 36 Q104 18 112 8"/><path d="M100 36 Q96 22 86 12"/></g>` +
      `<path d="M100 192 C64 170 62 130 70 100 C76 140 86 170 100 192Z" fill="${husk2}"/>` +
      `<path d="M100 192 C136 170 138 130 130 100 C124 140 114 170 100 192Z" fill="${husk2}"/>`);
  }

  function buncis() {
    const p = P();
    const pod = `<path d="M0 0 C10 30 10 100 3 140 C1 146 -2 146 -3 140 C-10 100 -10 30 0 0Z" fill="url(#${p}s)"/>` +
      [30, 60, 90, 118].map(y => `<ellipse cx="0" cy="${y}" rx="4" ry="9" fill="#c5e1a5" opacity=".5"/>`).join('');
    return svg(lg(p + 's', '#9ccc65', '#558b2f', 1, 0),
      [[58, 34, -14], [84, 28, -5], [112, 28, 5], [140, 34, 14]].map(([x, y, r]) => `<g transform="translate(${x} ${y}) rotate(${r})">${pod}</g>`).join(''));
  }

  function kacangPanjang() {
    const paths = ['M30 40 C120 50 30 120 120 175', 'M40 30 C140 60 40 130 140 180', 'M55 28 C150 70 60 140 160 172',
      'M28 55 C100 70 40 150 110 186', 'M65 26 C160 80 80 150 170 160'];
    return svg('', `<g fill="none" stroke-linecap="round">${paths.map((d, i) =>
      `<path d="${d}" stroke="${i % 2 ? '#7cb342' : '#558b2f'}" stroke-width="7"/>`).join('')}</g>` +
      `<ellipse cx="92" cy="104" rx="20" ry="8" transform="rotate(35 92 104)" fill="none" stroke="#c62828" stroke-width="5"/>`);
  }

  function soya() {
    const pod = `<path d="M0 0 C14 -2 18 12 16 20 C22 26 22 40 16 46 C22 52 22 66 14 72 C6 80 -6 78 -10 70 C-16 62 -14 50 -8 46 C-14 40 -14 26 -8 20 C-12 10 -10 0 0 0Z" fill="#8bc34a" stroke="#c5e1a5" stroke-width="3" stroke-dasharray="1 3"/>` +
      `<path d="M0 0 Q-2 -10 4 -16" stroke="#558b2f" stroke-width="3" fill="none"/>`;
    return svg('', [[48, 52, -28], [100, 36, 0], [152, 52, 28]].map(([x, y, r]) =>
      `<g transform="translate(${x} ${y}) rotate(${r}) scale(1.15)">${pod}</g>`).join('') +
      [[70, 172], [92, 178], [114, 172], [136, 178]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="8" fill="#9ccc65" stroke="#689f38"/>`).join(''));
  }

  function labu() {
    const p = P();
    const ribs = [[60, 125, 32, 48], [140, 125, 32, 48], [80, 122, 30, 52], [120, 122, 30, 52], [100, 120, 30, 55]];
    return svg(rg(p + 's', '#ffb74d', '#e65100'),
      ribs.map(([x, y, rx, ry]) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="url(#${p}s)" stroke="#bf360c" stroke-width="1.5" stroke-opacity=".6"/>`).join('') +
      `<path d="M96 72 C94 56 100 44 112 40 L116 48 C106 52 104 60 106 72Z" fill="#6d4c41"/>` +
      `<path d="M112 44 Q130 30 140 44 Q150 58 136 60" stroke="#558b2f" stroke-width="3" fill="none"/>${shine(84, 100, 8, 20)}`);
  }

  function peria() {
    const p = P();
    let w = '';
    for (let y = 30, row = 0; y <= 180; y += 10, row++)
      for (let x = 72 + (row % 2) * 5; x <= 128; x += 10) w += `<ellipse cx="${x}" cy="${y}" rx="3" ry="5"/>`;
    return svg(lg(p + 's', '#c5e1a5', '#558b2f', 1, 0) +
      `<clipPath id="${p}c"><path d="M100 20 C132 50 136 140 104 186 C102 189 98 189 96 186 C64 140 68 50 100 20Z"/></clipPath>`,
      `<g transform="rotate(20 100 100)"><path d="M100 20 C132 50 136 140 104 186 C102 189 98 189 96 186 C64 140 68 50 100 20Z" fill="url(#${p}s)"/>` +
      `<g clip-path="url(#${p}c)" fill="#f1f8e9" opacity=".55">${w}</g>` +
      `<path d="M100 22 L100 8" stroke="#558b2f" stroke-width="5" stroke-linecap="round"/></g>`);
  }

  function petola() {
    const p = P();
    const body = 'M70 22 C90 18 96 40 98 80 C100 130 128 150 124 178 C120 194 92 196 86 180 C80 160 84 130 74 90 C66 60 56 24 70 22Z';
    return svg(lg(p + 's', '#7cb342', '#2e5d1b', 1, 0),
      `<g transform="translate(6 0)"><path d="${body}" fill="url(#${p}s)"/>` +
      `<g stroke="#1b3d10" stroke-width="2" fill="none" opacity=".55"><path d="M72 26 C82 60 88 120 104 186"/><path d="M80 24 C90 70 96 130 114 184"/><path d="M66 32 C74 80 80 140 94 188"/></g>` +
      `<path d="M70 22 L64 8" stroke="#558b2f" stroke-width="5" stroke-linecap="round"/></g>`);
  }

  function terung() {
    const p = P();
    return svg(rg(p + 's', '#b45ac6', '#4a148c'),
      `<path d="M60 50 C90 40 120 70 150 130 C168 166 140 186 118 170 C92 150 70 110 58 80 C52 64 52 54 60 50Z" fill="url(#${p}s)"/>` +
      `<path d="M74 70 C96 80 118 110 134 150" stroke="#fff" stroke-width="5" opacity=".25" fill="none" stroke-linecap="round"/>` +
      `<path d="M58 50 L40 30" stroke="#558b2f" stroke-width="6" stroke-linecap="round"/>` +
      leaf(60, 52, -150, 28, 9, '#558b2f') + leaf(60, 52, 70, 30, 9, '#558b2f') + leaf(60, 52, 15, 30, 9, '#689f38'));
  }

  function timun() {
    const p = P();
    let seeds = '';
    for (let k = 0; k < 8; k++) {
      const a = k * 45, [x, y] = pol(70, 152, 11, a);
      seeds += `<ellipse cx="${f(x)}" cy="${f(y)}" rx="2" ry="4" transform="rotate(${a} ${f(x)} ${f(y)})" fill="#f1f8e9" stroke="#aed581"/>`;
    }
    return svg(lg(p + 's', '#8bc34a', '#2e5d1b', 0, 1),
      `<g transform="rotate(-25 110 92)"><rect x="34" y="66" width="152" height="52" rx="26" fill="url(#${p}s)"/>` +
      `<g stroke="#c5e1a5" stroke-width="2.5" stroke-dasharray="14 10" opacity=".7"><line x1="50" y1="80" x2="172" y2="80"/><line x1="48" y1="94" x2="176" y2="94"/></g></g>` +
      `<circle cx="70" cy="152" r="30" fill="#558b2f"/><circle cx="70" cy="152" r="26" fill="#dcedc8"/>${seeds}`);
  }

  function tomato() {
    const p = P();
    let calyx = '';
    for (const r of [-170, -125, -90, -55, -10]) calyx += leaf(100, 64, r, 28, 7, '#43a047');
    return svg(rg(p + 's', '#ff8a65', '#c62828'),
      `<ellipse cx="100" cy="116" rx="66" ry="58" fill="url(#${p}s)"/>` +
      `<path d="M70 70 Q100 90 130 70" stroke="#b71c1c" stroke-width="2" fill="none" opacity=".4"/>` +
      `<rect x="96" y="48" width="8" height="18" rx="3" fill="#33691e"/>${calyx}${shine(76, 96, 14, 22)}` +
      `<circle cx="160" cy="166" r="20" fill="url(#${p}s)"/>${leaf(160, 146, -60, 12, 4, '#43a047')}${leaf(160, 146, -120, 12, 4, '#43a047')}`);
  }

  function halia() {
    const p = P();
    const knobs = [[70, 132, 34, 22, -20], [110, 124, 30, 24, 10], [146, 138, 26, 18, 30], [94, 98, 18, 26, -10], [130, 98, 14, 22, 20], [58, 108, 14, 20, -35]];
    return svg(rg(p + 's', '#f6e3b4', '#c49a5a'),
      `<path d="M130 84 C132 60 136 44 140 24" stroke="#558b2f" stroke-width="5" fill="none"/>${leaf(140, 30, -60, 40, 9, '#43a047')}` +
      knobs.map(([x, y, rx, ry, r]) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" transform="rotate(${r} ${x} ${y})" fill="url(#${p}s)" stroke="#a1784a" stroke-width="1.5"/>` +
        `<path d="M${f(x - rx * .6)} ${y} Q${x} ${y - 4} ${f(x + rx * .6)} ${y}" stroke="#a1784a" stroke-width="1.2" fill="none" opacity=".6"/>`).join(''));
  }

  function kantan() {
    const p = P();
    let outer = '', inner = '';
    for (let d = 0; d < 360; d += 30) outer += `<ellipse cx="100" cy="60" rx="13" ry="30" transform="rotate(${d} 100 92)" fill="url(#${p}o)"/>`;
    for (let d = 15; d < 360; d += 30) inner += `<ellipse cx="100" cy="72" rx="9" ry="19" transform="rotate(${d} 100 92)" fill="#ec407a"/>`;
    return svg(rg(p + 'o', '#ffa3c9', '#d81b60') + rg(p + 'c', '#f48fb1', '#880e4f'),
      `<path d="M100 196 L100 118" stroke="#558b2f" stroke-width="8" stroke-linecap="round"/>` +
      leaf(100, 176, -150, 50, 12, '#43a047') + leaf(100, 170, -30, 50, 12, '#388e3c') +
      outer + inner + `<ellipse cx="100" cy="92" rx="18" ry="24" fill="url(#${p}c)"/>` +
      `<g fill="none" stroke="#fff" stroke-width="1.5" opacity=".7"><path d="M88 86 Q100 78 112 86"/><path d="M86 98 Q100 90 114 98"/></g>`);
  }

  function kelapa() {
    const p = P();
    let fib = '';
    for (let k = 0; k < 40; k++) {
      const a = k * 9, r = 20 + (k % 5) * 7, [x1, y1] = pol(85, 100, r, a), [x2, y2] = pol(85, 100, r + 10, a + 5);
      fib += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}"/>`;
    }
    return svg(rg(p + 's', '#a1887f', '#4e342e'),
      `<circle cx="85" cy="100" r="58" fill="url(#${p}s)"/><g stroke="#3e2723" stroke-width="1.5" opacity=".4">${fib}</g>` +
      `<g fill="#2b1a14"><circle cx="76" cy="62" r="5"/><circle cx="94" cy="62" r="5"/><circle cx="85" cy="76" r="5"/></g>` +
      `<circle cx="148" cy="148" r="38" fill="#5d4037"/><circle cx="148" cy="148" r="32" fill="#fafafa"/><circle cx="148" cy="148" r="20" fill="#ece6d4"/>`);
  }

  function keledek() {
    const p = P();
    return svg(rg(p + 's', '#d97a98', '#7b1f45') + rg(p + 'f', '#ffcc80', '#fb8c00'),
      `<path d="M30 104 C50 64 140 56 172 90 C182 102 176 116 160 122 C120 140 56 144 30 104Z" fill="url(#${p}s)"/>` +
      `<g stroke="#7b1f45" stroke-width="2" fill="none"><path d="M30 104 L14 110"/><path d="M172 92 L188 84"/></g>` +
      `<g fill="#5a1533" opacity=".5"><circle cx="70" cy="92" r="2"/><circle cx="110" cy="84" r="2"/><circle cx="140" cy="100" r="2"/></g>` +
      shine(90, 82, 6, 26, 80) +
      `<ellipse cx="78" cy="158" rx="32" ry="23" fill="#8e2a52"/><ellipse cx="78" cy="158" rx="27" ry="19" fill="url(#${p}f)"/>`);
  }

  function sengkuang() {
    const p = P();
    return svg(rg(p + 's', '#fbe9c8', '#c69c5d'),
      leaf(100, 62, -115, 44, 15, '#558b2f') + leaf(100, 62, -65, 44, 15, '#689f38') +
      `<path d="M100 60 C150 60 170 100 158 130 C146 158 118 170 104 186 C102 190 98 190 96 186 C82 170 54 158 42 130 C30 100 50 60 100 60Z" fill="url(#${p}s)"/>` +
      `<g stroke="#a67c45" stroke-width="1.5" fill="none" opacity=".45"><path d="M70 80 Q60 120 92 176"/><path d="M130 80 Q140 120 108 176"/><path d="M100 66 L100 180"/></g>` +
      `<path d="M100 186 Q104 194 100 199" stroke="#a67c45" stroke-width="2" fill="none"/>${shine(76, 96, 10, 20)}`);
  }

  function tunas() {
    return svg('', `<ellipse cx="100" cy="176" rx="70" ry="16" fill="#8d6e63"/>` +
      `<path d="M100 172 C100 140 98 120 100 96" stroke="#558b2f" stroke-width="6" fill="none" stroke-linecap="round"/>` +
      leaf(100, 100, -150, 58, 22, '#43a047') + leaf(100, 96, -30, 62, 24, '#66bb6a'));
  }

  // Padanan kata kunci (disemak mengikut susunan; yang lebih khusus dahulu)
  const PETA = [
    ['manggis', manggis], ['mangga', mangga], ['betik', betik], ['ciku', ciku], ['durian', durian],
    ['nanas', nanas], ['cempedak', () => nangka(true)], ['nangka', () => nangka(false)], ['pisang', pisang],
    ['rambutan', rambutan], ['tembikai', tembikai], ['halia', halia], ['kantan', kantan],
    ['brokoli', () => florets('#8bc34a', '#33691e', '#2e5d1b', false, true)],
    ['frokoli', () => florets('#c5e1a5', '#558b2f', '#33691e', false, true)],
    ['kubis bunga', () => florets('#fffde7', '#e0d6a8', '#d1c79a', true, false)],
    ['kubis', kubis],
    ['sawi putih', () => leafy({ leaf: '#e6ee9c', leaf2: '#f0f4c3', stem: '#fffde7', w: .35, L: 92, n: 5, spread: 34, stemW: 18, stemLen: 30 })],
    ['sawi jepun', () => leafy({ leaf: '#2e7d32', leaf2: '#388e3c', stem: '#f1f8e9', w: .6, L: 52, n: 7, spread: 80, stemW: 12, stemLen: 52 })],
    ['sawi pahit', () => leafy({ leaf: '#1b5e20', leaf2: '#33691e', stem: '#dcedc8', w: .5, L: 62 })],
    ['sawi', n => leafy({ leaf: '#388e3c', leaf2: '#4caf50', stem: '#e8f5e9', w: .55, L: 62, stemW: 10, bunga: n.includes('bunga') })],
    ['bayam', () => leafy({ leaf: '#1b5e20', leaf2: '#2e7d32', stem: '#e57373', w: .5, L: 55 })],
    ['kangkung', () => leafy({ leaf: '#43a047', leaf2: '#66bb6a', stem: '#9ccc65', w: .22, L: 60, n: 8, spread: 120, stemLen: 82, stemW: 5 })],
    ['bendi', bendi], ['cili', cili],
    ['jagung bijian', () => jagung(true)], ['jagung', () => jagung(false)],
    ['kacang panjang', kacangPanjang], ['buncis', buncis], ['soya', soya],
    ['labu', labu], ['peria', peria], ['petola', petola], ['terung', terung], ['timun', timun],
    ['tomato', tomato], ['kelapa', kelapa], ['keledek', keledek], ['sengkuang', sengkuang],
  ];

  window.gambarKomoditi = function (nama, kumpulan) {
    const n = String(nama || '').toLowerCase(), g = String(kumpulan || '').toLowerCase();
    for (const [kunci, fn] of PETA) if (n.includes(kunci)) return fn(n);
    if (g.includes('buah')) return buahUmum();
    if (g.includes('daun')) return leafy({});
    return tunas();
  };
  window.gambarKomoditi.senaraiKataKunci = PETA.map(x => x[0]);
})();
