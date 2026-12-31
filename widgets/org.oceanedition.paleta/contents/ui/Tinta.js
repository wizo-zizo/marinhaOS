.pragma library
// Formas de tinta: o mesmo desenho dos geradores em Python, para usar nos widgets.
function sorte(s) { return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }
function n(v) { return Math.round(v * 100) / 100; }

// Borda de baixo pingando, da direita para a esquerda. lista: [centro, meia largura, comprimento]
function gotas(y, lista) {
    let d = "";
    lista.slice().sort((a, b) => b[0] - a[0]).forEach(([c, h, l]) => {
        if (l < 1) return;
        const r = Math.min(h * .78, l * .62), p = r * .74, g = h * 1.5, q = l - r;
        d += `L${n(c + g)} ${n(y)}C${n(c + h * .85)} ${n(y)} ${n(c + p)} ${n(y + l * .12)} ${n(c + p)} ${n(y + q * .5)}`
           + `C${n(c + p)} ${n(y + q * .75)} ${n(c + r)} ${n(y + q * .8)} ${n(c + r)} ${n(y + q)}`
           + `A${n(r)} ${n(r)} 0 0 1 ${n(c - r)} ${n(y + q)}`
           + `C${n(c - r)} ${n(y + q * .8)} ${n(c - p)} ${n(y + q * .75)} ${n(c - p)} ${n(y + q * .5)}`
           + `C${n(c - p)} ${n(y + l * .12)} ${n(c - h * .85)} ${n(y)} ${n(c - g)} ${n(y)}`;
    });
    return d;
}

function circulo(x, y, r) {
    return `M${n(x - r)} ${n(y)}A${n(r)} ${n(r)} 0 1 1 ${n(x + r)} ${n(y)}A${n(r)} ${n(r)} 0 1 1 ${n(x - r)} ${n(y)}Z`;
}

// Poça com quatro cantos diferentes e gotas embaixo. escorre: 0 (nada) a 1 (tudo)
function poca(x, y, w, h, semente, escorre, solta) {
    const s = sorte(semente * 97 + 13), R = Math.min(h / 2, 26);
    const r = [R, R * .55, R * .9, R * .62].map(v => v * (.85 + s() * .25));
    if (s() < .5) r.reverse();
    const quantas = Math.max(2, Math.round(w / 95)), l = [];
    for (let i = 0; i < quantas; i++) {
        const c = x + r[3] + 14 + (i + .15 + s() * .7) * (w - r[2] - r[3] - 28) / quantas;
        l.push([c, 5 + s() * 4.5, (7 + s() * 17) * escorre]);
        if (s() < .5) l.push([c + 17 + s() * 5, 3.5 + s() * 1.5, (4 + s() * 8) * escorre]);
    }
    let d = `M${n(x)} ${n(y + r[0])}A${n(r[0])} ${n(r[0])} 0 0 1 ${n(x + r[0])} ${n(y)}H${n(x + w - r[1])}`
        + `A${n(r[1])} ${n(r[1])} 0 0 1 ${n(x + w)} ${n(y + r[1])}V${n(y + h - r[2])}`
        + `A${n(r[2])} ${n(r[2])} 0 0 1 ${n(x + w - r[2])} ${n(y + h)}`
        + gotas(y + h, l.filter(g => g[0] < x + w - r[2] - g[1] * 1.6 && g[0] > x + r[3] + g[1] * 1.6))
        + `H${n(x + r[3])}A${n(r[3])} ${n(r[3])} 0 0 1 ${n(x)} ${n(y + h - r[3])}Z`;
    if (solta) {    // braços curtos dos lados, como tinta que bateu e espalhou
        const by = y + h * (.35 + s() * .3), b2 = y + h * (.3 + s() * .3), a = 7 + s() * 4, e = 6 + s() * 3;
        d += circulo(x - a * .35, by, a * .75) + circulo(x - a * 1.7, by - 5 + s() * 14, 2.4)
           + circulo(x + w + e * .3, b2, e * .75) + circulo(x + w + e * 1.6, b2 + 4 - s() * 14, 2.8);
    }
    return d;
}

// Círculo torto
function bolha(cx, cy, r, semente) {
    const s = sorte(semente * 31 + 7), g = s() * 6.28, p = [], m = 7;
    for (let i = 0; i < m; i++) {
        const k = r * (.93 + s() * .11), t = g + i * 2 * Math.PI / m;
        p.push([cx + Math.cos(t) * k, cy + Math.sin(t) * k]);
    }
    let d = `M${n(p[0][0])} ${n(p[0][1])}`;
    for (let i = 0; i < m; i++) {
        const a = p[(i + m - 1) % m], b = p[i], c = p[(i + 1) % m], e = p[(i + 2) % m];
        d += `C${n(b[0] + (c[0] - a[0]) / 6)} ${n(b[1] + (c[1] - a[1]) / 6)} ${n(c[0] - (e[0] - b[0]) / 6)} ${n(c[1] - (e[1] - b[1]) / 6)} ${n(c[0])} ${n(c[1])}`;
    }
    return d + "Z";
}

// Mancha com braços de ponta redonda e gotas soltas
function respingo(cx, cy, raio, bracos, semente, alcance) {
    const s = sorte(semente * 53 + 3), giro = s() * 6.28;
    let d = bolha(cx, cy, raio, semente + 5);
    for (let i = 0; i < bracos; i++) {
        const t = giro + (i + (s() - .5) * .48) * 2 * Math.PI / bracos;
        const l = raio * [1.18, 1.28, 1.42, alcance * .92, alcance][Math.floor(s() * 5)];
        const q = raio * (.1 + s() * .07) * (l > raio * 1.3 ? 1 : 1.25), f = q * (.5 + s() * .2), b = q * (2.1 + s() * .6);
        const P = (u, v) => `${n(cx + Math.cos(t) * u - Math.sin(t) * v)} ${n(cy + Math.sin(t) * u + Math.cos(t) * v)}`;
        const m = (raio + l) / 2, e = l - q - Math.sqrt(q * q - f * f);
        d += `M${P(raio * .9, -b)}C${P(raio * 1.03, -b * .55)} ${P(m, -f * 1.2)} ${P(e, -f)}A${n(q)} ${n(q)} 0 1 1 ${P(e, f)}`
           + `C${P(m, f * 1.2)} ${P(raio * 1.03, b * .55)} ${P(raio * .9, b)}Z`;
        if (s() < .55) {
            const u = l + raio * (.16 + s() * .22);
            d += circulo(cx + Math.cos(t) * u, cy + Math.sin(t) * u, raio * (.045 + s() * .05));
        }
    }
    return d;
}

// Faixa de papel rasgada nas pontas, para títulos
function faixa(w, h, semente) {
    const s = sorte(semente * 71 + 5), k = 5;
    let d = `M${n(6 * s())} 0`;
    d += `L${n(w - 6 * s())} ${n(2 * s())}`;
    for (let i = 1; i < k; i++) d += `L${n(w - (i % 2 ? 5 + 5 * s() : 2 * s()))} ${n(i * h / k)}`;
    d += `L${n(w - 6 * s())} ${n(h - 2 * s())}L${n(6 * s())} ${n(h)}`;
    for (let i = k - 1; i > 0; i--) d += `L${n(i % 2 ? 5 + 5 * s() : 2 * s())} ${n(i * h / k)}`;
    return d + "Z";
}
