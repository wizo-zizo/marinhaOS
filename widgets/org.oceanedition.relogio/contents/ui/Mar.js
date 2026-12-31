.pragma library
// Feriados nacionais, fase da lua e maré. Tudo calculado aqui, sem internet.
function pascoa(ano) {      // calendário gregoriano, algoritmo de Meeus
    const a = ano % 19, b = Math.floor(ano / 100), c = ano % 100, d = b >> 2, e = b % 4, f = Math.floor((b + 8) / 25),
          g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30, i = c >> 2, k = c % 4,
          l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451),
          mes = Math.floor((h + l - 7 * m + 114) / 31), dia = (h + l - 7 * m + 114) % 31 + 1;
    return new Date(ano, mes - 1, dia, 12);
}
function mais(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n, 12); }
function chave(d) { return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); }

function feriados(ano, pais) {
    const f = {}, p = pascoa(ano);
    const fixo = (dia, mes, nome) => f[ano * 10000 + mes * 100 + dia] = { nome: nome, folga: true };
    const movel = (n, nome, folga) => f[chave(mais(p, n))] = { nome: nome, folga: folga };
    if (pais === "br") {
        movel(-48, "Carnaval", false); movel(-47, "Carnaval", false); movel(-46, "Quarta-feira de Cinzas", false);
        movel(-2, "Sexta-feira Santa", true); movel(0, "Páscoa", false); movel(60, "Corpus Christi", false);
        fixo(1, 1, "Ano-Novo"); fixo(21, 4, "Tiradentes"); fixo(1, 5, "Dia do Trabalho"); fixo(7, 9, "Independência do Brasil");
        fixo(12, 10, "Nossa Senhora Aparecida"); fixo(2, 11, "Finados"); fixo(15, 11, "Proclamação da República");
        if (ano >= 2024) fixo(20, 11, "Dia da Consciência Negra");
        fixo(25, 12, "Natal");
    } else if (pais === "pt") {
        movel(-47, "Carnaval", false); movel(-2, "Sexta-feira Santa", true); movel(0, "Páscoa", true); movel(60, "Corpo de Deus", true);
        fixo(1, 1, "Ano Novo"); fixo(25, 4, "Dia da Liberdade"); fixo(1, 5, "Dia do Trabalhador"); fixo(10, 6, "Dia de Portugal");
        fixo(15, 8, "Assunção de Nossa Senhora"); fixo(5, 10, "Implantação da República"); fixo(1, 11, "Todos os Santos");
        fixo(1, 12, "Restauração da Independência"); fixo(8, 12, "Imaculada Conceição"); fixo(25, 12, "Natal");
    }
    return f;
}

// 0 = lua nova, 0.5 = cheia. Conta média a partir da lua nova de 6/1/2000; erra por algumas horas.
function lua(d) {
    const t = (d.getTime() - Date.UTC(2000, 0, 6, 18, 14)) / 86400000 / 29.530588853;
    return t - Math.floor(t);
}
function nomeLua(f) {
    return ["Lua nova", "Lua crescente", "Quarto crescente", "Crescente gibosa", "Lua cheia", "Minguante gibosa", "Quarto minguante", "Lua minguante"][Math.round(f * 8) % 8];
}
function forca(f) { return Math.cos(4 * Math.PI * f); }     // 1 = maré viva, -1 = maré morta
function nomeMare(f) { const k = forca(f); return k > .45 ? "maré viva" : k < -.45 ? "maré morta" : "maré moderada"; }
// Parte iluminada, vista do hemisfério sul (sul = true) ou norte
function desenhoLua(f, r, sul) {
    const cheia = f > .25 && f < .75, k = Math.abs(Math.cos(2 * Math.PI * f)) * r;
    let direita = f < .5; if (sul) direita = !direita;
    return `M${r} 0A${r} ${r} 0 0 ${direita ? 1 : 0} ${r} ${2 * r}A${k} ${r} 0 0 ${cheia === direita ? 1 : 0} ${r} 0Z`;
}
function onda(w, h, topo, amp, comp, fase) {
    let d = `M0 ${h}V${topo}`;
    for (let x = 0; x <= w + 8; x += 8) d += `L${x} ${(topo + Math.sin((x / comp + fase) * 6.2832) * amp).toFixed(1)}`;
    return d + `V${h}Z`;
}
