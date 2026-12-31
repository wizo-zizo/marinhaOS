"use strict";
// Abre como respingo, fecha como bolha. Baseado na estrutura dos efeitos de janela do KWin.
const FORA = ["ksmserver ksmserver", "ksmserver-logout-greeter ksmserver-logout-greeter", "ksplashqml ksplashqml", "spectacle org.kde.spectacle"];

class Respingo {
    constructor() {
        this.abre = effect.addFragmentShader(Effect.MapTexture, "splat.frag");
        this.fecha = effect.addFragmentShader(Effect.MapTexture, "splat.frag");
        effect.setUniform(this.abre, "bolha", 0);
        effect.setUniform(this.fecha, "bolha", 1);
        effect.configChanged.connect(this.ler.bind(this));
        effects.windowAdded.connect(this.entrou.bind(this));
        effects.windowClosed.connect(this.saiu.bind(this));
        effects.windowDataChanged.connect(this.cedeu.bind(this));
        this.ler();
    }
    ler() {
        const c = String(effect.readConfig("Tinta", "62,198,214")).split(",").map(v => Number(v) / 255);
        if (c.length >= 3 && !c.some(isNaN)) {
            effect.setUniform(this.abre, "tinta", [c[0], c[1], c[2], 1]);
            effect.setUniform(this.fecha, "tinta", [c[0], c[1], c[2], 1]);
        }
        this.entrada = animationTime(320);
        this.saida = animationTime(210);
    }
    vale(j) {
        if (FORA.includes(j.windowClass) || !j.visible || effects.hasActiveFullScreenEffect) return false;
        if (j.windowClass.startsWith("plasmashell")) return j.hasDecoration;
        if (j.hasDecoration) return true;
        return !j.popupWindow && !j.lockScreen && !j.outline && j.managed && (j.normalWindow || j.dialog);
    }
    entrou(j) {
        if (!this.vale(j) || effect.isGrabbed(j, Effect.WindowAddedGrabRole)) return;
        j.respingo = animate({ window: j, duration: this.entrada, curve: QEasingCurve.OutQuad, animations: [
            { type: Effect.Shader, fragmentShader: this.abre, from: 0.06, to: 1 },
            { type: Effect.Scale, from: 0.88, to: 1, curve: QEasingCurve.OutBack }] });
    }
    saiu(j) {
        if (!this.vale(j) || j.skipsCloseAnimation || effect.isGrabbed(j, Effect.WindowClosedGrabRole)) return;
        if (j.respingo) { cancel(j.respingo); delete j.respingo; }
        j.bolha = animate({ window: j, duration: this.saida, curve: QEasingCurve.InQuad, animations: [
            { type: Effect.Shader, fragmentShader: this.fecha, from: 1, to: 0 },
            { type: Effect.Scale, to: 0.8 }] });
    }
    cedeu(j, papel) {
        const nome = papel === Effect.WindowAddedGrabRole ? "respingo" : papel === Effect.WindowClosedGrabRole ? "bolha" : "";
        if (nome && j[nome] && effect.isGrabbed(j, papel)) { cancel(j[nome]); delete j[nome]; }
    }
}
new Respingo();
