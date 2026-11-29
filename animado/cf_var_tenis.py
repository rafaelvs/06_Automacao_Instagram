# -*- coding: utf-8 -*-
"""CHAMA O VAR — "TÊNIS DA CRIANÇA: PODE OU NÃO PODE?" (4 lances, série "Chama o VAR").

Maquinaria da série (monitor, selo VAR + chip, telestrador, carimbo, rebobinar, TV desligando, legenda karaokê,
sons e mixagem, vãos de CHECANDO) e o desenho da criança (perna/pé de perfil, bermuda amarela, tênis de lona,
cenários da entrada de casa e da sala) IMPORTADOS do cf_var_pe_chato (o brief do lote permite importar de outra
cena). Aqui ficam: o motor genérico de N lances (`jogo_*`, reaproveitado pelo cf_var_correr_fratura), o desenho
próprio de cada lance e a encenação presa às palavras do roteiro (ANCORAS).

Lances (o VAR julga o LANCE, nunca a pessoa):
  1. número maior pra durar mais -> ANULADO. O tênis CRESCE no pé em "maior" (calcanhar no lugar, a ponta vai
     longe), o calendário vira em "durar". No ANULADO: "sobra" = contorno pontilhado do pé dentro do tênis e a
     sobra âmbar na ponta, com círculo âmbar; "tropeçar" = o passo começa e a ponta comprida ENGANCHA no chão
     (estrelinha âmbar de impacto); "passo" = o passo sai alto e torto, com a trajetória âmbar tracejada.
  2. tênis leve, que dobra na frente -> VALIDADO. Tênis de lona no tamanho certo; "leve" = o pé sobe solto com
     traços de leveza; "dobra"/"frente" = a sola DOBRA na bola do pé numa curva contínua (a ponta fica no chão) com círculo ciano
     na dobra; no VALIDADO, "mexer" = a sola dobra de novo, duas vezes, com o círculo VERDE e o visto.
  3. descalço em casa, no chão seguro -> VALIDADO. Sala com passadeira; a criança anda descalça; "casa" = a
     câmera abre; "chão" = varredura ciano rente ao piso; "seguro" = o bloquinho de brinquedo que estava no
     caminho desliza para fora e as bordas da passadeira ficam verdes; "fortalece" = equilíbrio num pé só, sola
     de apoio verde; "pé" = visto verde.
  4. bota ortopédica para pé chato flexível, sem dor -> ANULADO. A botinha corretiva de couro (cano alto, cadarço,
     contraforte, salto de Thomas; NÃO é bota imobilizadora) entra deslizando; o pé paira acima dela; "chato" = a linha da sola acende inteira;
     "flexível" = os dedinhos mexem; "dor" = zigue-zague âmbar que se apaga riscado (sem dor); "molda" = seta
     pontilhada da boca da bota (posição atual) ao meio do arco e o X âmbar NA SETA, no vão entre
     bota e pé (nunca na bota nem no pé); seta e X somem antes de o pé pousar; "arco" = a bota
     desliza para o lado e o pé pousa descalço.
  Apito final e a TV desliga no respiro antes de "Manda"; selo CHAMA O VAR; CTA.
Guardrails: pele OPACA de desenho; nenhum osso, exame, pegada, régua ou número; nenhum rosto; nenhuma marca,
logo ou loja; âmbar só em X, círculos, sobra, impacto, zigue-zague e carimbo; ciano = só grafismo do VAR;
verde = VALIDADO. Todo texto desenhado está em ep["tela"].
"""
import math
import os

import numpy as np
import skia

from . import som, voz as _voz
from . import cf_var_pe_chato as PC
from .base import codificar, previas as _previas
from .cf_alongamento import (CX, F_BLACK, H, W, clamp, e_back, e_inout, e_out, lerp, lerpc, paint, prog, texto)
from .cf_fratura_cola import alinhar, comprimir
from .cf_var_pe_chato import (AMBAR, CARTAO, CIANO, ESC, JAN, JAN_R, JCX, JCY, JX0, JX1, JY0, JY1, SHOE_DY, TEAL,
                              VERDE, X_PE, Y_CHAO, Y_PAIRA, Y_SOLA, Pe, _c, _mapa, _mat, _transf, aplica, busto,
                              calendario, capa, carimbo_cor, circulo_tele, corpo_baixo, entrada, fundo, icone_pausa,
                              icone_rebobina, interface_var, janela, lerp3, luz_sola, marca_ok, marca_x,
                              montar_blocos_var, moldura, na_tela, oval_path, perna, poli, ponta, rr_path, ruido_vhs,
                              sala, selo_serie, selo_var, seta_moldar, short_perna, sola_y, sombra_pe, tenis_frente,
                              tenis_fundo, uniao, vinheta, ziguezague)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    # lance 1 — número maior
    "chama": ("chama", 1, False), "var": ("var", 1, False), "comprar": ("comprar", 1, False),
    "maior": ("maior", 1, False), "durar": ("durar", 1, False), "pode1": ("pode", 1, False),
    "anulado1": ("anulado", 1, False), "sobra": ("sobra", 1, False), "tropecar": ("tropeçar", 1, False),
    "passo": ("passo", 1, False),
    # lance 2 — tênis que dobra
    "tenis1": ("tênis", 1, False), "leve": ("leve", 1, False), "dobra": ("dobra", 1, False),
    "frente": ("frente", 1, False), "pode2": ("pode", 2, False), "validado1": ("validado", 1, False),
    "pe2": ("pé", 2, False), "mexer": ("mexer", 1, False),
    # lance 3 — descalço
    "descalco": ("descalço", 1, False), "casa": ("casa", 1, False), "chao": ("chão", 1, False),
    "seguro": ("seguro", 1, False), "pode3": ("pode", 3, False), "validado2": ("validado", 2, False),
    "fortalece": ("fortalece", 1, False), "pe3": ("pé", 3, False),
    # lance 4 — bota
    "bota": ("bota", 1, False), "ortopedica": ("ortopédica", 1, False), "chato": ("chato", 1, False),
    "flexivel": ("flexível", 1, False), "dor": ("dor", 1, False), "pode4": ("pode", 4, False),
    "anulado2": ("anulado", 2, False), "molda": ("molda", 1, False), "arco": ("arco", 1, False),
    "manda": ("manda", 1, False),
}
FIM_DE = ("pode1", "pode2", "pode3", "pode4", "passo", "mexer", "pe3", "arco", "frente", "durar")
DESTAQUE = {"var", "maior", "sobra", "tropeçar", "leve", "dobra", "mexer", "descalço", "seguro", "fortalece",
            "bota", "molda", "arco"}

T_VAR = "VAR"
T_LANCE = ("LANCE 1", "LANCE 2", "LANCE 3", "LANCE 4")
T_CHEC = "CHECANDO"
T_ANUL = "ANULADO"
T_VALID = "VALIDADO"

# paleta própria (a bota)
BOTA, BOTA_CL, BOTA_ESC, BOTA_LINHA = "#B9875A", "#D5A877", "#8E6440", "#5E3F26"     # couro
TIRA = "#F3ECDF"                                                                     # cadarço
SOLA_B, SOLA_B_ESC = "#5B5048", "#3F3731"
BLOCO = ("#E86F5A", "#F2C14E", "#5FB7D9")          # bloquinho de brinquedo (cores de brinquedo; não é alerta)


# ================================================================== MOTOR GENÉRICO DE N LANCES (reaproveitado)
class Jogo:
    """Configuração dos lances: [(chave do 'pode?', chave do veredito, rótulo, cor)], quando cada lance começa
    (chave do corte, None = início), duração e posição de cada carimbo."""

    def __init__(self, lances, cortes, dur, pos, rotulos, t_cap="pode1"):
        self.lances, self.cortes, self.dur, self.pos, self.rotulos, self.t_cap = lances, cortes, dur, pos, rotulos, t_cap


def tempo_cena(t, T, jogo):
    """Relógio da cena: antes de "VAR" o lance 1 está CONGELADO no 'pode?'; em "VAR" rebobina 0,5 s; em cada
    'pode?' congela até o veredito."""
    V0 = T["var"]
    p1 = T[jogo.lances[0][0]]
    if t < V0:
        return p1
    if t < V0 + 0.5:
        return lerp(p1, V0 + 0.5, e_inout(prog(t, V0, V0 + 0.5)))
    for pd, vd, _, _ in jogo.lances:
        if T[pd] <= t < T[vd]:
            return T[pd]
    return t


def lance_de(t, T, jogo):
    k = 0
    for i, c in enumerate(jogo.cortes):
        if c is not None and t >= T[c]:
            k = i
    return k


def congelado(t, T, jogo):
    return t < T["var"] or any(T[pd] + 0.02 <= t < T[vd] for pd, vd, _, _ in jogo.lances)


def chip_estado(t, T, jogo):
    """(texto, alfa, pontos, cor, flash): LANCE n -> CHECANDO -> (carimbo) -> veredito."""
    k = lance_de(t, T, jogo)
    pd, vd, s, cor = jogo.lances[k]
    ini = 0.0 if jogo.cortes[k] is None else T[jogo.cortes[k]]
    if t < T[pd + "_fim"] + 0.04:
        a = 1.0 if k == 0 else prog(t, ini + 0.02, ini + 0.14)
        flash = 0.0 if k == 0 else 1 - prog(t, ini + 0.06, ini + 0.3)
        return jogo.rotulos[k], a, -1, "#FFFFFF", flash
    if t < T[vd] - 0.04:
        t0 = T[pd + "_fim"] + 0.04
        return T_CHEC, 1.0, prog(t, t0, T[vd] - 0.12), "#FFFFFF", 0.0
    if t < T[vd] + jogo.dur[k] - 0.05:
        return None, 0.0, -1, "#FFFFFF", 0.0
    return s, prog(t, T[vd] + jogo.dur[k] - 0.1, T[vd] + jogo.dur[k] + 0.1), -1, cor, 0.0


def rotulo_lance(cv, s, t, t0):
    """Rótulo grande do corte de lance (LANCE n), no canto de cima da janela."""
    k = t - t0
    if not -0.02 <= k < 0.6:
        return
    a = prog(k, 0.0, 0.08) * (1 - prog(k, 0.42, 0.6))
    esc = lerp(1.25, 1.0, e_out(prog(k, 0.0, 0.16)))
    cv.save(); cv.translate(JX0 + 210, JY0 + 112); cv.scale(esc, esc)
    f = skia.Font(F_BLACK, 70); lw = f.measureText(s)
    rr = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 34, -70, lw / 2 + 34, 26), 16, 16)
    cv.drawRRect(rr, paint(CARTAO, int(225 * a))); cv.drawRRect(rr, paint(CIANO, int(255 * a), "stroke", 4))
    texto(cv, s, 0, 0, F_BLACK, 70, "#FFFFFF", int(255 * a))
    cv.restore()


def jogo_quadro(cv, t, T, blocos, ep, jogo, cena_fn, hud_fn, fecho_fn, destaque, selo_serie_a):
    """O quadro da série: monitor com a cena, TV desligando em T['off'], HUD, carimbos, selo + chip, fecho,
    gancho e a interface (legenda, rodapé CFM, CTA)."""
    fundo(cv, t)
    t_off = T["off"]
    k_v = prog(t, t_off, t_off + 0.14) ** 1.5; k_h = e_inout(prog(t, t_off + 0.13, t_off + 0.3))
    tela_ligada = t < t_off + 0.38
    jan_rr = skia.RRect.MakeRectXY(JAN, JAN_R, JAN_R)
    a_tv = 1 - prog(t, t_off + 0.6, t_off + 0.95)
    if a_tv > 0:
        cv.drawRRect(jan_rr, paint("#0E151D", int(255 * a_tv)))
    info = {}
    if tela_ligada:
        cv.save()
        if t >= t_off:
            sy = max(0.006, 1 - clamp(k_v)); sx = max(0.01, 1 - k_h)
            cv.translate(JCX, JCY); cv.scale(sx, sy); cv.translate(-JCX, -JCY)
        cv.clipRRect(jan_rr, skia.ClipOp.kIntersect, True)
        rebob = janela(t, T["var"], T["var"] + 0.5, 0.03, 0.06)
        if rebob > 0:
            cv.translate(6 * math.sin(t * 97) * rebob, 0)
        info = cena_fn(cv, t, T)
        vinheta(cv)
        if t >= t_off:
            cv.drawRect(JAN, paint("#FFFFFF", int(235 * clamp(k_v * 2.6))))
        cv.restore()
        ruido_vhs(cv, t, rebob)
    if t_off <= t < t_off + 0.62:                       # a linha e o ponto de luz
        k = prog(t, t_off + 0.16, t_off + 0.62)
        a_lin = clamp((0.3 - (1 - k_v)) / 0.25)
        if t < t_off + 0.36 and a_lin > 0:
            w = (JX1 - JX0) / 2 * max(0.02, 1 - k_h)
            cv.drawLine(JCX - w, JCY, JCX + w, JCY, paint("#FFFFFF", int(240 * a_lin), "stroke", 6, blur=3))
            cv.drawLine(JCX - w, JCY, JCX + w, JCY, paint("#DFF6FF", int(255 * a_lin), "stroke", 3))
        r = lerp(10, 2, k)
        a_pt = prog(t, t_off + 0.18, t_off + 0.26) * (1 - k)
        cv.drawCircle(JCX, JCY, r * 3, paint(CIANO, int(120 * a_pt), blur=10))
        cv.drawCircle(JCX, JCY, r, paint("#FFFFFF", int(255 * a_pt)))
    a_hud = 1 - prog(t, t_off + 0.2, t_off + 0.45)
    if tela_ligada and a_hud > 0:
        cv.save(); cv.clipRRect(jan_rr, skia.ClipOp.kIntersect, True)
        if t < t_off:
            hud_fn(cv, t, T, info)
        flashes = [(T[pd], 150) for pd, _, _, _ in jogo.lances] + [(T[c], 190) for c in jogo.cortes if c]
        for t0, forca in flashes:
            k = t - t0
            if 0 <= k < 0.16:
                cv.drawRect(JAN, paint("#FFFFFF", int(forca * (1 - k / 0.16))))
        cv.restore()
        varre = 0.0
        for pd, vd, _, _ in jogo.lances:
            if T[pd + "_fim"] < t < T[vd]:
                varre = prog(t, T[pd + "_fim"], T[vd] - 0.05)
        moldura(cv, t, a_hud, varre)
        icone_pausa(cv, JX1 - 70, JY1 - 74, a_hud * (1.0 if congelado(t, T, jogo) else 0.0))
        icone_rebobina(cv, JX1 - 76, JY1 - 74, a_hud * janela(t, T["var"], T["var"] + 0.5, 0.03, 0.08))
        for (pd, vd, s_, cor), dur, (px, py) in zip(jogo.lances, jogo.dur, jogo.pos):
            carimbo_cor(cv, s_, px, py, -5, T[vd] - 0.02, t, dur, cor)
        for k, c in enumerate(jogo.cortes):
            if c:
                rotulo_lance(cv, jogo.rotulos[k], t, T[c])
    t_capa = T[jogo.t_cap + "_fim"] + 0.06
    sobe = e_inout(prog(t, t_capa + 0.45, t_capa + 0.85))
    chip, a_chip, pontos, cor_chip, flash = chip_estado(t, T, jogo)
    k_s = prog(t, T["var"] - 0.04, T["var"] + 0.14)
    esc_s = lerp(0.92, 1.08, sobe) * (1 + 0.25 * (1 - e_back(k_s))) if k_s < 1 else lerp(0.92, 1.08, sobe)
    selo_var(cv, t, lerp(56, 64, sobe), lerp(JY0 + 24, 146, sobe), esc_s, a_hud * clamp(k_s * 1.5), chip, a_chip,
             pontos, cor_chip, flash)
    if fecho_fn is not None:
        fecho_fn(cv, t, T)
    capa(cv, t, t_capa, ep["gancho"][0], ep["gancho"][1])
    interface_var(cv, t, T, blocos, destaque)
    selo_serie(cv, selo_serie_a(t, T))              # por cima do escurecido da CTA: o nome da série fica nítido


def jogo_sons_base(T, jogo):
    """Apito do quadro 0, rebobinar, obturador + bipes do CHECANDO + baque do veredito, cortes de lance, apito
    final e TV desligando."""
    ev = [(0.0, "apito", 0.85), (T["chama"] + 0.02, "pop", 0.25), (T["var"] - 0.02, "rebobinar", 0.7)]
    for pd, vd, s, _ in jogo.lances:
        ev.append((T[pd] - 0.01, "obturador", 0.85))
        t0 = T[pd + "_fim"] + 0.07
        ev += [(t0, "bipe", 0.75), (t0 + 0.22, "bipe", 0.75), (t0 + 0.44, "bipe_alto", 0.8)]
        ev.append((T[vd] - 0.02, "thump", 0.9))
        if s == T_VALID:
            ev.append((T[vd] - 0.26, "apito", 0.45))
    for c in jogo.cortes:
        if c:
            ev += [(T[c] - 0.03, "tick", 0.55), (T[c] + 0.02, "whoosh", 0.45)]
    ev += [(T["apito_f"], "apito_final", 0.6), (T["off"] + 0.02, "tv_desliga", 0.75)]
    return ev


def contar_vaos(audio, pal, vaos):
    for palavra, n, vao in vaos:
        audio, pal = PC.garantir_vao(audio, pal, palavra, n, vao)
    return audio, pal


def jogo_T(pal, mapa, fim_de):
    T = {}
    for chave, (palavra, n, prefixo) in mapa.items():
        c = 0
        for p in pal:
            w = p["w"].lower()
            if w == palavra or (prefixo and w.startswith(palavra)):
                c += 1
                if c == n:
                    T[chave] = p["t"]
                    if chave in fim_de:
                        T[chave + "_fim"] = p["t"] + p["d"]
                    break
        else:
            raise KeyError(f"palavra-âncora não achada no roteiro: {palavra} #{n}")
    T["fim_fala"] = pal[-1]["t"] + pal[-1]["d"]
    T["total"] = T["fim_fala"] + 2.2
    return T


def fazer_render_jogo(quadro_fn, mapa, fim_de, vaos, extra_T, sons_fn, tempos_fn, respiro_cta=0.8, pre_apito=0.25):
    """render(ep, mp4, tmp, previa) da série: voz -> comprimir -> alinhar -> vãos de CHECANDO e de corte ->
    apito do quadro 0 -> tempos (âncoras + extra_T) -> quadros + mixagem."""
    def render(ep, mp4, tmp, previa=False):
        roteiro = "\n".join(ep["roteiro"])
        voz_bruta, palavras = _voz.narrar(roteiro, _voz.RITMO_COMO_FUNCIONA, os.path.join(tmp, "voz"))
        voz_c, pal, tirado = comprimir(voz_bruta, palavras, respiro_cta=respiro_cta)
        pal = alinhar(pal, roteiro)
        voz_c, pal, ins = PC.pausa_checando(voz_c, pal)
        voz_c, pal = contar_vaos(voz_c, pal, vaos)
        voz_c = np.concatenate([np.zeros(int(pre_apito * PC.SR), dtype=voz_c.dtype), voz_c])
        pal = [dict(p, t=p["t"] + pre_apito) for p in pal]
        T = jogo_T(pal, mapa, fim_de)
        extra_T(T)
        print(f"{ep['id']}: silêncio cortado {tirado:.2f}s | CHECANDO {[round(x[1], 2) for x in ins]} | "
              f"duração final {T['total']:.2f}s")
        blocos = montar_blocos_var(pal)

        def quadro_t(cv, t):
            quadro_fn(cv, t, T, blocos, ep)

        if previa:
            return _previas(quadro_t, tempos_fn(T), tmp, ep["id"]), T["total"]
        wav = os.path.join(tmp, f"{ep['id']}_mix.wav")
        som.gravar_wav(wav, PC.mixar(voz_c, T["total"], sons_fn(T)))
        codificar(quadro_t, T["total"], wav, mp4)
        return mp4, T["total"]
    return render


def estrela_impacto(cv, x, y, k, a, cor=AMBAR, r=34.0):
    """Estrelinha de impacto (traços saindo de um ponto), sem texto."""
    if a <= 0 or k <= 0:
        return
    for i in range(7):
        ang = -math.pi + i * math.pi / 6
        r0 = r * 0.35 + r * 0.4 * k; r1 = r0 + r * 0.55 * (1 - 0.4 * k)
        p0 = (x + r0 * math.cos(ang), y + r0 * math.sin(ang)); p1 = (x + r1 * math.cos(ang), y + r1 * math.sin(ang))
        cv.drawLine(*p0, *p1, paint(CARTAO, int(170 * a), "stroke", 10))
        pt = paint(cor, int(255 * a), "stroke", 5.5); pt.setStrokeCap(skia.Paint.kRound_Cap)
        cv.drawLine(*p0, *p1, pt)


def tracejado(cv, pts, k, cor, a, larg=6.0, seg=18.0, vao=12.0):
    """Linha tracejada pelos pontos, até a fração k, com ponta de seta."""
    if a <= 0 or k <= 0:
        return
    p = poli(pts, fechar=False)
    pt = paint(cor, int(255 * a), "stroke", larg); pt.setStrokeCap(skia.Paint.kRound_Cap)
    pt.setPathEffect(skia.DashPathEffect.Make([seg, vao], 0.0))
    fundo_ = paint(CARTAO, int(150 * a), "stroke", larg + 5)
    fundo_.setPathEffect(skia.DashPathEffect.Make([seg, vao], 0.0))
    me = skia.PathMeasure(p, False); L = me.getLength()
    q = skia.Path(); me.getSegment(0, L * clamp(k), q, True)
    cv.drawPath(q, fundo_); cv.drawPath(q, pt)
    pos, tan = me.getPosTan(L * clamp(k))
    ang = math.atan2(tan.y(), tan.x())
    ponta(cv, pos.x(), pos.y(), ang, 22, cor, a)


# ================================================================== desenho próprio deste episódio
def shoe_m(pe, G):
    """Matriz do tênis calçado no pé `pe`, `G` vezes maior que o certo, com o CALCANHAR no lugar (a sobra vai
    toda para a frente) e a sola no chão do pé."""
    m = pe.m()
    m.preTranslate(46.0 * (G - 1), 38.0 * (1 - G)); m.preScale(G, G)
    return m


def contorno_pe_tracejado(cv, pe, a):
    """O pé dentro do tênis, em contorno pontilhado branco (só o contorno: não é exame)."""
    if a <= 0:
        return
    pc, _ = PC.pe_paths(pe)
    pt = paint("#FFFFFF", int(240 * a), "stroke", 4.2)
    pt.setPathEffect(skia.DashPathEffect.Make([12.0, 9.0], 0.0))
    cv.drawPath(pc, paint(CARTAO, int(140 * a), "stroke", 8))
    cv.drawPath(pc, pt)


def sobra_ponta(cv, pe, G, a, t):
    """A sobra de tênis na frente do pé: preenchimento âmbar listrado, recortado no cabedal."""
    if a <= 0:
        return
    m = shoe_m(pe, G)
    sapato = _transf(_transf(uniao(PC.CABEDAL, PC._solado("simples")), _translada(0, SHOE_DY)), m)
    x_dedo = pe.ponto(112, 30)[0]
    x_ponta = _mapa(m, 136, 40 + SHOE_DY)[0]
    cv.save(); cv.clipPath(sapato, skia.ClipOp.kIntersect, True)
    r = skia.Rect(x_dedo, pe.ay - 200, x_ponta + 20, pe.ay + 200)
    cv.clipRect(r, skia.ClipOp.kIntersect, True)
    cv.drawRect(r, paint(AMBAR, int(120 * a)))
    off = (t * 40) % 22
    x = x_dedo - 200 + off
    while x < x_ponta + 40:
        cv.drawLine(x, pe.ay + 160, x + 160, pe.ay - 160, paint(AMBAR, int(230 * a), "stroke", 6))
        x += 22
    cv.restore()
    cv.drawLine(x_dedo, pe.ay - 10, x_dedo, pe.ay + 70, paint(AMBAR, int(255 * a), "stroke", 5))


def _translada(x, y):
    m = skia.Matrix(); m.setTranslate(x, y)
    return m


# ---------- a botinha ortopédica corretiva (de perfil, referencial do pé como o tênis)
def _bota_cano():
    p = skia.Path()
    p.moveTo(-50, 56)
    p.lineTo(-50, 30)
    p.cubicTo(-54, -20, -48, -70, -42, -112)      # a parte de trás do cano (cano alto, de couro)
    p.cubicTo(-30, -118, 20, -118, 32, -112)
    p.cubicTo(34, -80, 32, -50, 36, -30)          # a frente do cano, junto da canela
    p.cubicTo(52, -16, 74, 2, 92, 14)
    p.cubicTo(110, 20, 128, 30, 128, 44)
    p.lineTo(126, 56)
    p.close()
    return p


BOTA_CANO = _bota_cano()
BOTA_SOLA = rr_path(-54, 50, 132, 64, 7)
# salto de Thomas: o salto se prolonga para a frente, por baixo do meio do pé
BOTA_SALTO = poli([(-54, 58), (-54, 78), (34, 78), (46, 64), (46, 58)])


def bota(cv, m, a=1.0, vazia=True):
    """Botinha ortopédica corretiva de couro, cano alto: cadarço com ilhoses, contraforte reforçado e salto
    prolongado (de Thomas). Sem casco plástico, sem velcro (não é bota imobilizadora), sem marca, sem texto."""
    if a <= 0:
        return
    aa = int(255 * a)
    cv.save(); cv.concat(m); cv.translate(0, SHOE_DY - 12)
    cv.drawOval(skia.Rect(-70, 70, 150, 88), paint("#000000", int(80 * a), blur=10))
    cv.drawPath(BOTA_SALTO, paint(SOLA_B_ESC, aa))
    cv.drawPath(BOTA_SOLA, paint(SOLA_B, aa))
    sh = skia.GradientShader.MakeLinear([skia.Point(-50, 0), skia.Point(130, 0)],
                                        [_c(BOTA_ESC), _c(BOTA), _c(BOTA_CL), _c(BOTA)], [0.0, 0.3, 0.6, 1.0])
    cv.drawPath(BOTA_CANO, paint(BOTA, aa, shader=sh))
    cv.save(); cv.clipPath(BOTA_CANO, skia.ClipOp.kIntersect, True)
    cf = skia.Path(); cf.moveTo(-60, 60); cf.cubicTo(-60, 0, -42, -36, -12, -40); cf.lineTo(-6, 60); cf.close()
    cv.drawPath(cf, paint(BOTA_ESC, aa))                                   # contraforte (couro duplo)
    cv.drawLine(-50, -104, 32, -104, paint(BOTA_ESC, aa, "stroke", 7))       # debrum do cano
    cv.drawPath(oval_path(84, 8, 160, 92), paint(BOTA_ESC, int(200 * a)))
    cv.restore()
    pp = skia.Path(); pp.moveTo(-50, 22); pp.cubicTo(-48, -8, -34, -30, -14, -34); pp.lineTo(-10, 46)
    pt = paint(BOTA_LINHA, int(180 * a), "stroke", 2); pt.setPathEffect(skia.DashPathEffect.Make([6.0, 5.0], 0.0))
    cv.drawPath(pp, pt)                                                     # pesponto do contraforte
    furos = [(30, -100), (30, -80), (31, -60), (33, -40), (44, -24), (58, -12)]
    for (x, y) in furos:                                                    # ilhoses e cadarço
        cv.drawCircle(x - 4, y, 4.2, paint(BOTA_LINHA, aa))
    for (x0, y0), (x1, y1) in zip(furos, furos[1:]):
        cv.drawLine(x0 - 4, y0, x1 + 4, y1 + 4, paint(TIRA, aa, "stroke", 4))
    cv.drawLine(furos[0][0] - 4, furos[0][1], furos[0][0] + 10, furos[0][1] - 18, paint(TIRA, aa, "stroke", 4))
    cv.drawPath(BOTA_CANO, paint(BOTA_LINHA, aa, "stroke", 2.8))
    if vazia:
        cv.drawOval(skia.Rect(-44, -122, 32, -104), paint("#4A3A2E", aa))
        cv.drawOval(skia.Rect(-44, -122, 32, -104), paint(BOTA_LINHA, aa, "stroke", 2.6))
    cv.drawPath(BOTA_SOLA, paint(SOLA_B_ESC, aa, "stroke", 2.4))
    cv.drawPath(BOTA_SALTO, paint("#2E2722", aa, "stroke", 2.4))
    cv.restore()


def bloco_brinquedo(cv, x, y, s, a, rot=0.0):
    """Bloquinho de brinquedo (cubo de 3/4), sem letra nem número."""
    if a <= 0:
        return
    aa = int(255 * a)
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawOval(skia.Rect(-44, -6, 54, 12), paint("#000000", int(60 * a), blur=6))
    frente = rr_path(-36, -62, 24, 0, 6)
    topo = poli([(-36, -62), (-20, -76), (40, -76), (24, -62)])
    lado = poli([(24, -62), (40, -76), (40, -14), (24, 0)])
    cv.drawPath(lado, paint(lerpc(BLOCO[0], "#000000", 0.25), aa))
    cv.drawPath(topo, paint(BLOCO[1], aa))
    cv.drawPath(frente, paint(BLOCO[0], aa))
    cv.drawCircle(-6, -31, 12, paint(BLOCO[2], aa))
    for pth in (frente, topo, lado):
        cv.drawPath(pth, paint("#7A3A2E", int(200 * a), "stroke", 2.4))
    cv.restore()


# ================================================================== estados e cenas
def hip_de(pe):
    return PC.quadril_entrada(pe)


G_MAIOR = 1.45


def pose_l1(t, T, G):
    """O pé no tênis grande: parado; em "tropeçar" o passo começa e a ponta comprida engancha no chão (o pé
    tomba para a frente); em "passo" sai um passo alto e torto."""
    k1 = prog(t, T["tropecar"] - 0.05, T["tropecar"] + 0.55)
    k2 = prog(t, T["passo"] - 0.25, T["passo"] + 0.45)
    x = X_PE - 60
    base_y = Y_CHAO - 14 * ESC * G - 38 * ESC
    inc = 0.0; lift = 0.0; dx = 0.0
    if k1 > 0:
        if k1 < 0.45:
            u = k1 / 0.45
            dx = 70 * e_inout(u); lift = 26 * math.sin(math.pi * u * 0.9); inc = -6 * math.sin(math.pi * u)
        else:
            u = (k1 - 0.45) / 0.55
            dx = 70 + 20 * e_out(u); lift = 26 * math.sin(math.pi * 0.9) * (1 - e_out(u))
            inc = 16 * math.sin(math.pi * min(1.0, u * 1.4)) * (1 - u) + 4 * u
    if k2 > 0:
        u = e_inout(k2)
        dx = 90 + 170 * u; lift = 105 * math.sin(math.pi * k2); inc = -14 * math.sin(math.pi * k2) + 4 * (1 - k2)
    return Pe(x + dx, base_y - lift, inc, 0.0, 0.0, ESC), base_y


def ponta_tenis(pe, G):
    return _mapa(shoe_m(pe, G), 134, 46 + SHOE_DY)


def estado_l1(ts, t, T):
    """Lance 1: o tênis cresce, o calendário vira; no ANULADO a sobra, o tropeço e o passo alto."""
    e = {}
    e["G"] = lerp(1.0, G_MAIOR, e_back(prog(ts, T["maior"] - 0.05, T["maior"] + 0.3)))
    e["anel"] = prog(ts, T["maior"] - 0.02, T["maior"] + 0.4)
    e["sobra"] = janela(t, T["sobra"] - 0.05, T["tenis1"] - 0.3, 0.2, 0.2)
    e["pe"], e["y_base"] = pose_l1(t, T, e["G"])
    e["impacto"] = prog(t, T["tropecar"] + 0.2, T["tropecar"] + 0.3) * (1 - prog(t, T["tropecar"] + 0.75, T["tropecar"] + 1.0))
    e["impacto_k"] = prog(t, T["tropecar"] + 0.2, T["tropecar"] + 0.5)
    e["trilha"] = prog(t, T["passo"] - 0.25, T["passo"] + 0.45)
    e["trilha_a"] = janela(t, T["passo"] - 0.25, T["tenis1"] - 0.25, 0.1, 0.2)
    e["trilha_pts"] = [pose_l1(T["passo"] - 0.25 + 0.7 * i / 24, T, G_MAIOR)[0].ponto(150, 20) for i in range(25)]
    return e


def cena_l1(cv, t, T, cam, ts):
    e = estado_l1(ts, t, T)
    cv.save(); aplica(cv, cam)
    entrada(cv)
    PC.caixa(cv, *PC.CAIXA_E, 1.0, None)
    pe = e["pe"]; G = e["G"]
    m = shoe_m(pe, G)
    hip = hip_de(Pe(pe.ax, e["y_base"] - 0.35 * (e["y_base"] - pe.ay), 0, 0, 0, ESC))
    hip = (hip[0] - 30, hip[1])
    tenis_fundo(cv, m, "simples")
    joe, _ = perna(cv, hip, pe)
    tenis_frente(cv, m, "simples", 1.0)
    PC.corpo_entrada(cv, hip, joe, ESC)
    if 0 < e["anel"] < 1:
        tx, ty = ponta_tenis(pe, G)
        cv.drawCircle(tx - 20, ty - 20, 30 + 80 * e["anel"], paint("#FFFFFF", int(220 * (1 - e["anel"])), "stroke", 6))
    sobra_ponta(cv, pe, G, e["sobra"], t)
    contorno_pe_tracejado(cv, pe, e["sobra"])
    if e["impacto"] > 0:
        tip = ponta_tenis(pe, G)
        estrela_impacto(cv, tip[0] + 4, Y_CHAO - 4, e["impacto_k"], e["impacto"], r=44.0)
    if e["trilha_a"] > 0:
        pts = [(x, y - 70) for (x, y) in e["trilha_pts"]]
        tracejado(cv, pts, e["trilha"], AMBAR, e["trilha_a"], larg=7.0)
    cv.restore()
    return {"e": e, "pe": pe, "m": m}


def estado_l2(ts, t, T):
    e = {}
    base = Y_CHAO - sola_y("simples") * ESC
    lv = math.sin(math.pi * prog(ts, T["leve"] - 0.05, T["leve"] + 0.55))
    e["lift"] = 70 * lv
    e["leve"] = lv
    dob = 24 * e_inout(prog(ts, T["dobra"] - 0.04, T["dobra"] + 0.24))
    # no VALIDADO, "mexer": a sola dobra de novo, duas vezes
    km = prog(t, T["mexer"] - 0.1, T["mexer"] + 0.9)
    if t >= T["validado1"]:
        dob = 24 * (1 - e_inout(prog(t, T["validado1"] + 0.05, T["validado1"] + 0.3)))
        if km > 0:
            dob = max(dob, 24 * abs(math.sin(2 * math.pi * km)))
    e["dobra"] = dob
    e["pe"] = Pe(X_PE, base - e["lift"], 0.0, 0.0, 0.0, ESC)
    e["tele"] = janela(ts, T["frente"] - 0.05, 1e9, 0.3, 0.2) * (1 - prog(t, T["validado1"] + 0.2, T["validado1"] + 0.4))
    e["tele_v"] = janela(t, T["pe2"] - 0.05, T["descalco"] - 0.1, 0.3, 0.15)
    e["ok"] = janela(t, T["mexer"] + 0.2, T["descalco"] - 0.05, 0.12, 0.12)
    return e


def cena_l2(cv, t, T, cam, ts):
    e = estado_l2(ts, t, T)
    cv.save(); aplica(cv, cam)
    entrada(cv)
    PC.caixa(cv, *PC.CAIXA_E, 1.0, None)
    pe = e["pe"]
    m = _mat(pe.ax, pe.ay + (sola_y("simples") - Y_SOLA) * ESC - (sola_y("simples") - 52) * ESC, 0.0, ESC)
    m = _mat(X_PE, Y_CHAO - sola_y("simples") * ESC - e["lift"], 0.0, ESC)
    hip = hip_de(pe)
    if e["lift"] > 0.5:
        cv.drawOval(skia.Rect(X_PE - 80, Y_CHAO - 10, X_PE + 190, Y_CHAO + 14), paint("#000000", int(50 * (1 - e["leve"] * 0.6)), blur=10))
    if e["dobra"] > 0.01:
        joe, hip = dobra_continua(cv, hip, pe, m, e["dobra"])
    else:
        tenis_fundo(cv, m, "simples")
        joe, _ = perna(cv, hip, pe)
        tenis_frente(cv, m, "simples", 1.0)
    PC.corpo_entrada(cv, hip, joe, ESC)
    # traços de leveza (subindo) ao lado do tênis
    if e["leve"] > 0.02:
        for i, dx in enumerate((-70, 30, 130)):
            x0, y0 = _mapa(m, dx, 70 + SHOE_DY)
            k = e["leve"]
            arc = skia.Path(); arc.moveTo(x0 - 22, y0 + 26 + 40 * k); arc.quadTo(x0, y0 + 8 + 30 * k, x0 + 22, y0 + 26 + 40 * k)
            pt = paint("#FFFFFF", int(220 * k), "stroke", 6); pt.setStrokeCap(skia.Paint.kRound_Cap)
            cv.drawPath(arc, pt)
    cv.restore()
    return {"e": e, "pe": pe, "m": m}


# ---------- a sola que DOBRA na bola do pé, numa curva contínua (malha deformada, sem separar a ponta)
_DX0, _DX1, _DY0, _DY1, _DS = -80.0, 180.0, -70.0, 80.0, 3.0
_LOCAL = skia.Matrix()


def _camada(desenha):
    sf = skia.Surface(int((_DX1 - _DX0) * _DS), int((_DY1 - _DY0) * _DS))
    c = sf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    c.scale(_DS, _DS); c.translate(-_DX0, -_DY0)
    desenha(c)
    return sf.makeImageSnapshot()


def _dobra_local(x, y, dob, xb, yb, banda=46.0):
    """Gira o ponto em torno da bola do pé (xb, yb) por um ângulo que cresce suave de 0 (na bola) a `dob`
    (no calcanhar): a ponta fica no chão e o resto sobe numa curva única."""
    k = clamp((xb - x) / banda)
    th = math.radians(dob * (3 * k * k - 2 * k ** 3))
    dx, dy = x - xb, y - yb
    return xb + dx * math.cos(th) - dy * math.sin(th), yb + dx * math.sin(th) + dy * math.cos(th)


def _malha(cv, img, m, dob, xb, yb):
    nx, ny = 52, 15
    pos, tex, idx = [], [], []
    for j in range(ny + 1):
        y = lerp(_DY0, _DY1, j / ny)
        for i in range(nx + 1):
            x = lerp(_DX0, _DX1, i / nx)
            bx, by = _dobra_local(x, y, dob, xb, yb)
            wx, wy = _mapa(m, bx, by)
            pos.append(skia.Point(wx, wy)); tex.append(skia.Point((x - _DX0) * _DS, (y - _DY0) * _DS))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; b = a + 1; c = a + nx + 1; d = c + 1
            idx += [a, b, c, b, d, c]
    v = skia.Vertices(skia.Vertices.VertexMode.kTriangles_VertexMode, pos, tex, None, idx)
    pt = skia.Paint(AntiAlias=True)
    pt.setShader(img.makeShader(skia.TileMode.kDecal, skia.TileMode.kDecal, PC.LINEAR))
    cv.drawVertices(v, pt)


def dobra_continua(cv, hip, pe, m, dob):
    """O tênis de lona dobra na bola do pé: calcanhar sobe, ponta apoiada, cabedal e sola numa curva só, sem
    vinco nem vão. A perna acompanha o calcanhar (o quadril sobe junto). Devolve (joelho, quadril)."""
    xb, yb = PC.BOLA_X + 6, sola_y("simples")
    piv = _mapa(m, xb, yb)
    fundo_ = _camada(lambda c: tenis_fundo(c, _LOCAL, "simples"))
    frente = _camada(lambda c: tenis_frente(c, _LOCAL, "simples", 1.0))
    r = skia.Matrix(); r.setRotate(dob, piv[0], piv[1])
    ax, ay = _mapa(r, pe.ax, pe.ay)
    pe_r = Pe(ax, ay, pe.inc + dob, -dob, pe.arco, pe.esc)
    hip_r = (hip[0] + (ax - pe.ax), hip[1] + (ay - pe.ay))
    _malha(cv, fundo_, m, dob, xb, yb)
    joe, _ = perna(cv, hip_r, pe_r)
    _malha(cv, frente, m, dob, xb, yb)
    return joe, hip_r


def _T_sala(T):
    """O relógio da marcha do cf_var_pe_chato (estado_sala) com as chaves deste episódio."""
    return {"descalco": T["descalco"], "pode3": T["pode3"], "validado": T["validado2"], "fortalece": T["fortalece"],
            "custa": 1e9, "off": T["bota"] - 0.05, "casa": T["casa"]}


def cena_l3(cv, t, T, cam_fn):
    T3 = _T_sala(T)
    e = PC.estado_sala(t, T3)
    cam = cam_fn(t, T, e)
    e["seguro_a"] = janela(t, T["seguro"] - 0.02, T["pode3"] - 0.05, 0.2, 0.25)
    cv.save(); aplica(cv, cam)
    sala(cv)
    # o bloquinho que estava no caminho desliza para fora em "seguro"
    kb = e_inout(prog(t, T["seguro"] - 0.1, T["seguro"] + 0.45))
    if kb < 1:
        bloco_brinquedo(cv, lerp(720, 1500, kb), PC.TAP_Y0 + 70, 1.3, 1.0, 30 * kb)
    if e["seguro_a"] > 0:
        a = e["seguro_a"]
        for y in (PC.TAP_Y0 + 2, PC.TAP_Y1 - 2):
            cv.drawLine(-300, y, 1900, y, paint(VERDE, int(120 * a), "stroke", 18, blur=8))
            cv.drawLine(-300, y, 1900, y, paint(VERDE, int(255 * a), "stroke", 5))
    hip = e["hip"]; pes = e["pes"]
    perto, longe = pes[0], pes[1]
    hip_l = (hip[0] + PC.LONGE_DX, hip[1] + PC.LONGE_DY)
    sombra_pe(cv, longe, PC.Y3 + PC.LONGE_DY, 0.9, longe.arco)
    sombra_pe(cv, perto, PC.Y3, 0.9, perto.arco)
    kl, _ = perna(cv, hip_l, longe, longe=True, claro=0.5)
    short_perna(cv, hip_l, kl, PC.ESC3, longe=True)
    kp, _ = perna(cv, hip, perto)
    corpo_baixo(cv, hip, PC.ESC3)
    short_perna(cv, hip, kp, PC.ESC3)
    if e["verde3"] > 0:
        luz_sola(cv, pes[e["apoio"]], VERDE, e["verde3"] * (0.75 + 0.25 * math.sin(t * 9)))
    cv.restore()
    return {"e": e, "cam": cam}


def cam_l3(t, T, e):
    hx = e["hip"][0]
    fx = 520 + 0.72 * (hx - 520)
    perto = (1.36, hx + 70, 1010.0)
    longe = (1.12, fx, 988.0)
    return lerp3(perto, longe, e_inout(prog(t, T["casa"] - 0.05, T["casa"] + 0.5)))


X_BOTA = X_PE
BOTA_M = _mat(X_BOTA, Y_CHAO - 76 * ESC, 0.0, ESC)


def estado_l4(ts, t, T):
    e = {}
    B = T["bota"]
    e["cai"] = prog(ts, B - 0.1, B + 0.35)
    e["fecha"] = [e_out(prog(ts, T["ortopedica"] + 0.12 * i, T["ortopedica"] + 0.12 * i + 0.2)) for i in range(3)]
    e["luz"] = janela(ts, T["chato"] - 0.03, T["flexivel"] - 0.05, 0.12, 0.2)
    kf = ts - T["flexivel"]
    e["dedos"] = 16 * math.sin(kf * 2 * math.pi * 2.2) * janela(ts, T["flexivel"] - 0.02, T["dor"] - 0.05, 0.1, 0.15) if kf > -0.02 else 0.0
    e["dor_a"] = janela(ts, T["dor"] - 0.05, T["pode4"] + 0.1, 0.12, 0.3)
    e["dor_risco"] = prog(ts, T["dor"] + 0.15, T["dor"] + 0.4)
    e["seta"] = e_out(prog(t, T["molda"] - 0.3, T["molda"] + 0.1))
    e["seta_a"] = 1 - prog(t, T["arco"] - 0.12, T["arco"] + 0.05)          # some ANTES de a bota sair e o pé pousar
    e["x_a"] = janela(t, T["molda"] + 0.0, T["arco"] - 0.15, 0.1, 0.15)
    e["sai"] = e_inout(prog(t, T["arco"] - 0.02, T["arco"] + 0.45))
    e["pousa"] = e_inout(prog(t, T["arco"] + 0.1, T["arco"] + 0.5))
    return e


Y_PAIRA4 = Y_PAIRA - 230
ALVO_ARCO = _mapa(_mat(X_PE, Y_PAIRA4, 0.0, ESC), 28, Y_SOLA + 4)       # o meio do arco do pé que paira


def seta_da_bota(m):
    """(origem na boca do cano da bota, na posição ATUAL dela; alvo no meio do arco)."""
    return _mapa(m, -6, -114 + SHOE_DY - 12), ALVO_ARCO


def ponto_x(p0, p1):
    """Onde vai o X: na seta, a 30% do caminho a partir da bota (o vão entre a boca da bota e a sola)."""
    c = ((p0[0] + p1[0]) / 2 - 70, (p0[1] + p1[1]) / 2)
    u = 0.3
    return ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * c[0] + u * u * p1[0],
            (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * c[1] + u * u * p1[1])


def cena_l4(cv, t, T, cam, ts):
    e = estado_l4(ts, t, T)
    cv.save(); aplica(cv, cam)
    entrada(cv)
    PC.caixa(cv, *PC.CAIXA_E, 1.0, None)
    # a bota: entra deslizando pela direita e assenta; em "arco" desliza para a esquerda, para fora do pé
    k = e["cai"]
    y = -26 * math.sin(math.pi * prog(ts, T["bota"] + 0.3, T["bota"] + 0.5))
    x = lerp(720, 0, e_out(k)) - 330 * e["sai"]
    m = _mat(X_BOTA + x, Y_CHAO - 76 * ESC + y, 0.0, ESC)
    if k > 0:
        bota(cv, m, 1.0)
        # as tiras fechando (um brilho em cada uma)
        for i, f in enumerate(e["fecha"]):
            if 0 < f < 1:
                px, py = _mapa(m, 30, -96 + 28 * i + SHOE_DY - 12)
                cv.drawCircle(px, py, 30 * f, paint("#FFFFFF", int(200 * (1 - f)), "stroke", 4))
    # o pé descalço pairando acima (chato: arco 0); em "arco" pousa no chão
    y_chao = Y_CHAO - Y_SOLA * ESC
    pe = Pe(X_PE, lerp(Y_PAIRA4, y_chao, e["pousa"]), 0.0, e["dedos"], 0.0, ESC)
    sombra_pe(cv, pe, Y_CHAO, 1.0, 0.0)
    joe, _ = perna(cv, hip_de(pe), pe)
    PC.corpo_entrada(cv, hip_de(pe), joe, ESC)
    if e["luz"] > 0:
        luz_sola(cv, pe, "#FFFFFF", e["luz"], larg=11.0)
    meio = None
    seta = seta_da_bota(m)
    if e["seta"] > 0 and e["seta_a"] > 0:
        seta_moldar(cv, *seta, e["seta"], e["seta_a"], 1.0)
    meio = ponto_x(*seta)
    cv.restore()
    return {"e": e, "pe": pe, "meio": meio, "m": m}


# ---------- câmeras
CAM_Q0 = (1.42, 470.0, 860.0)
CAM_L1 = (1.42, 470.0, 860.0)
CAM_L1_PASSO = (1.2, 560.0, 830.0)
CAM_L2 = (1.5, 520.0, 880.0)
CAM_L4 = (1.1, 500.0, 735.0)


def cam_l1(t, T):
    cam = CAM_L1
    cam = lerp3(cam, CAM_L1_PASSO, e_inout(prog(t, T["tropecar"] - 0.2, T["tropecar"] + 0.3)))
    cheg = prog(t, T["pode1_fim"], T["anulado1"])
    if t < T["anulado1"]:
        cam = (cam[0] * (1 + 0.05 * e_inout(cheg)),) + tuple(cam[1:])
    return cam


def cam_l2(t, T):
    cheg = prog(t, T["pode2_fim"], T["validado1"])
    s = 1 + (0.05 * e_inout(cheg) if t < T["validado1"] else 0)
    return (CAM_L2[0] * s,) + CAM_L2[1:]


def cam_l4(t, T):
    cheg = prog(t, T["pode4_fim"], T["anulado2"])
    s = 1 + (0.05 * e_inout(cheg) if t < T["anulado2"] else 0)
    return (CAM_L4[0] * s,) + CAM_L4[1:]


VEREDITOS = (("pode1", "anulado1", T_ANUL, AMBAR), ("pode2", "validado1", T_VALID, VERDE),
             ("pode3", "validado2", T_VALID, VERDE), ("pode4", "anulado2", T_ANUL, AMBAR))
JOGO = Jogo(VEREDITOS, (None, "tenis1", "descalco", "bota"), (1.35, 1.35, 1.35, 1.35),
            ((790.0, 450.0), (790.0, 450.0), (800.0, 420.0), (790.0, 450.0)), T_LANCE)


def cena(cv, t, T):
    ts = tempo_cena(t, T, JOGO)
    k = lance_de(t, T, JOGO)
    if k == 0:
        cam = cam_l1(t, T)
        info = cena_l1(cv, t, T, cam, ts)
    elif k == 1:
        cam = cam_l2(t, T)
        info = cena_l2(cv, t, T, cam, ts)
    elif k == 2:
        info = cena_l3(cv, t, T, cam_l3)
        cam = info["cam"]
    else:
        cam = cam_l4(t, T)
        info = cena_l4(cv, t, T, cam, ts)
    info.update(lance=k, cam=cam, ts=ts)
    return info


def hud(cv, t, T, info):
    k = info["lance"]; cam = info["cam"]; s = cam[0]; e = info["e"]; ts = info["ts"]
    if k == 0:
        pe, m = info["pe"], info["m"]
        # círculo no tênis grande (congelado) e, no ANULADO, círculo âmbar na sobra
        cx_, cy_ = na_tela(cam, *_mapa(m, 40, 20))
        k0 = 1.0 if t < T["var"] else 0.0
        k1 = e_out(prog(t, T["pode1"] + 0.12, T["pode1"] + 0.47))
        fora = 1 - prog(t, T["anulado1"] + 0.3, T["anulado1"] + 0.55)
        a_c = max(k0 * (1 - prog(t, T["var"], T["var"] + 0.12)), k1 * fora)
        pul = 0.5 + 0.5 * math.sin(t * 8) if t < T["var"] or T["pode1_fim"] < t < T["anulado1"] else 0.0
        circulo_tele(cv, cx_, cy_, 230 * s, 130 * s, 1.0 if t < T["var"] else k1, a_c, 0.7, pul)
        if e["sobra"] > 0 and t < T["tropecar"]:
            sx, sy = na_tela(cam, *_mapa(m, 150, 30 + SHOE_DY))
            ks = e_out(prog(t, T["sobra"] + 0.05, T["sobra"] + 0.4))
            circulo_tele(cv, sx, sy, 78 * s, 64 * s, ks, e["sobra"], 2.2, 0.0, AMBAR)
        a_cal = janela(t, T["durar"] - 0.15, T["anulado1"] - 0.05, 0.15, 0.2) if t >= T["var"] + 0.5 else (1.0 if t < T["var"] else 0.0)
        viradas = [T["durar"] + 0.05 + 0.22 * i for i in range(3)]
        calendario(cv, JX1 - 150, JY0 + 150, ts, viradas, a_cal, 1.4)
    elif k == 1:
        m = info["m"]
        dx_, dy_ = na_tela(cam, *_mapa(m, PC.BOLA_X + 18, sola_y("simples") - 10))
        kt = e_out(prog(ts, T["frente"] - 0.05, T["frente"] + 0.3))
        circulo_tele(cv, dx_, dy_, 120 * s, 70 * s, kt, e["tele"], 3.3, 0.5 + 0.5 * math.sin(t * 8) if congelado(t, T, JOGO) else 0.0)
        kv = e_out(prog(t, T["pe2"] - 0.05, T["pe2"] + 0.3))
        circulo_tele(cv, dx_, dy_, 120 * s, 70 * s, kv, e["tele_v"], 1.3, 0.0, VERDE)
        if e["ok"] > 0:
            ox, oy = na_tela(cam, *_mapa(m, -110, -10))
            k_ok = e_back(prog(t, T["mexer"] + 0.2, T["mexer"] + 0.45))
            cv.save(); cv.translate(ox, oy); cv.scale(clamp(k_ok, 0, 1.2), clamp(k_ok, 0, 1.2))
            marca_ok(cv, 0, 0, 38, VERDE, e["ok"]); cv.restore()
    elif k == 2:
        pes = e["pes"]
        cx_ = sum(na_tela(cam, *p.ponto(40, 30))[0] for p in pes) / 2
        cy_ = sum(na_tela(cam, *p.ponto(40, 30))[1] for p in pes) / 2
        k1 = e_out(prog(t, T["pode3"] + 0.12, T["pode3"] + 0.47))
        fora = 1 - prog(t, T["validado2"] + 0.3, T["validado2"] + 0.55)
        pul = 0.5 + 0.5 * math.sin(t * 8) if T["pode3_fim"] < t < T["validado2"] else 0.0
        circulo_tele(cv, cx_, cy_ + 10 * s, 210 * s, 120 * s, k1, k1 * fora, 2.1, pul)
        kv = prog(t, T["chao"] - 0.05, T["chao"] + 0.55)
        if 0 < kv < 1:
            y0 = na_tela(cam, 0, PC.TAP_Y0 - 30)[1]; y1 = min(JY1, na_tela(cam, 0, PC.TAP_Y1 + 40)[1])
            x = lerp(JX0 - 60, JX1 + 60, e_inout(kv))
            a_v = 1 - prog(kv, 0.85, 1.0)
            sh = skia.GradientShader.MakeLinear([skia.Point(x - 140, 0), skia.Point(x, 0)], [_c(CIANO, 0), _c(CIANO, int(110 * a_v))])
            cv.drawRect(skia.Rect(x - 140, y0, x, y1), paint(CIANO, shader=sh))
            cv.drawLine(x, y0, x, y1, paint("#FFFFFF", int(230 * a_v), "stroke", 5))
            cv.drawLine(x, y0, x, y1, paint(CIANO, int(140 * a_v), "stroke", 18, blur=8))
        a_ok = janela(t, T["pe3"] - 0.06, T["bota"] - 0.1, 0.12, 0.1)
        if a_ok > 0:
            p = pes[e["apoio"]]
            ox, oy = na_tela(cam, *p.ponto(170, 6))
            k_ok = e_back(prog(t, T["pe3"] - 0.06, T["pe3"] + 0.2))
            cv.save(); cv.translate(ox, oy); cv.scale(clamp(k_ok, 0, 1.2), clamp(k_ok, 0, 1.2))
            marca_ok(cv, 0, 0, 40, VERDE, a_ok); cv.restore()
    else:
        pe = info["pe"]; m = info["m"]
        bx, by = na_tela(cam, *_mapa(BOTA_M, 40, -40))
        px, py = na_tela(cam, *pe.ponto(40, 20))
        k1 = e_out(prog(t, T["pode4"] + 0.12, T["pode4"] + 0.47))
        fora = 1 - prog(t, T["anulado2"] + 0.3, T["anulado2"] + 0.55)
        pul = 0.5 + 0.5 * math.sin(t * 8) if T["pode4_fim"] < t < T["anulado2"] else 0.0
        circulo_tele(cv, (bx + px) / 2 - 10, (by + py) / 2, 230 * s, 250 * s, k1, k1 * fora, 4.3, pul)
        # "sem dor": zigue-zague âmbar que se apaga riscado
        if e["dor_a"] > 0:
            zx, zy = JX1 - 190, JY0 + 260
            kz = clamp(e_back(prog(ts, T["dor"] - 0.05, T["dor"] + 0.2)), 0, 1.2)
            cv.save(); cv.translate(zx, zy); cv.scale(kz, kz)
            cv.drawCircle(0, 0, 86, paint(CARTAO, int(225 * e["dor_a"])))
            cv.drawCircle(0, 0, 86, paint(AMBAR, int(200 * e["dor_a"] * (1 - 0.6 * e["dor_risco"])), "stroke", 5))
            ziguezague(cv, 0, 4, 2.3, e["dor_a"] * (1 - 0.55 * e["dor_risco"]))
            if e["dor_risco"] > 0:
                L = e["dor_risco"]
                cv.drawLine(-58, 58, -58 + 116 * L, 58 - 116 * L, paint(CARTAO, int(220 * e["dor_a"]), "stroke", 16))
                cv.drawLine(-58, 58, -58 + 116 * L, 58 - 116 * L, paint("#FFFFFF", int(255 * e["dor_a"]), "stroke", 8))
            cv.restore()
        if e["x_a"] > 0 and info.get("meio") is not None:
            mx, my = info["meio"]
            k_x = e_back(prog(t, T["molda"] - 0.04, T["molda"] + 0.2))
            cv.save(); cv.translate(*na_tela(cam, mx, my)); cv.scale(clamp(k_x, 0, 1.2), clamp(k_x, 0, 1.2))
            marca_x(cv, 0, 0, 34, AMBAR, e["x_a"]); cv.restore()


def _extra_T(T):
    T["apito_f"] = T["manda"] - 0.8
    T["off"] = T["manda"] - 0.5


def _selo_serie_a(t, T):
    return prog(t, T["off"] + 0.3, T["off"] + 0.6)


def quadro(cv, t, T, blocos, ep):
    jogo_quadro(cv, t, T, blocos, ep, JOGO, cena, hud, None, DESTAQUE, _selo_serie_a)


# ================================================================== som
def sons(T):
    ev = jogo_sons_base(T, JOGO)
    ev += [(T["maior"] + 0.02, "pop", 0.35), (T["durar"] + 0.05, "pagina", 0.35), (T["durar"] + 0.27, "pagina", 0.3),
           (T["durar"] + 0.49, "pagina", 0.3)]
    ev += [(T["sobra"] + 0.05, "ping", 0.28), (T["tropecar"] + 0.22, "thump", 0.5), (T["passo"] - 0.2, "whoosh", 0.3)]
    ev += [(T["leve"], "whoosh", 0.28), (T["dobra"] + 0.02, "click", 0.3), (T["frente"] + 0.05, "ping", 0.25)]
    ev += [(T["mexer"] - 0.05, "click", 0.25), (T["mexer"] + 0.4, "click", 0.22), (T["mexer"] + 0.3, "shimmer", 0.22)]
    ev += [(tp, "passinho", 0.32) for tp in PC.pisadas(_T_sala(T))]
    ev += [(T["chao"] - 0.03, "whoosh", 0.22), (T["seguro"] - 0.05, "whoosh", 0.3), (T["seguro"] + 0.1, "tick", 0.35),
           (T["fortalece"] + 0.2, "shimmer", 0.3), (T["pe3"], "ping", 0.3)]
    ev += [(T["bota"] + 0.33, "tampa", 0.7), (T["ortopedica"] + 0.15, "click", 0.3), (T["ortopedica"] + 0.27, "click", 0.3),
           (T["ortopedica"] + 0.39, "click", 0.3), (T["chato"], "ping", 0.25), (T["flexivel"] + 0.1, "pop", 0.2),
           (T["dor"] + 0.2, "tick", 0.3), (T["molda"] - 0.02, "thump", 0.45), (T["arco"] + 0.02, "whoosh", 0.3)]
    ev += [(T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["var"] + 0.25, T["comprar"] + 0.2, T["maior"] + 0.35, T["durar"] + 0.4, T["pode1"] + 0.6,
            T["anulado1"] + 0.3, T["sobra"] + 0.4, T["tropecar"] + 0.35, T["passo"] + 0.2, T["passo"] + 0.5,
            T["tenis1"] + 0.2, T["leve"] + 0.25, T["dobra"] + 0.3, T["pode2"] + 0.6, T["validado1"] + 0.3,
            T["mexer"] + 0.2, T["mexer"] + 0.6, T["descalco"] + 0.3, T["casa"] + 0.6, T["chao"] + 0.3,
            T["seguro"] + 0.3, T["pode3"] + 0.6, T["validado2"] + 0.3, T["fortalece"] + 0.4, T["pe3"] + 0.2,
            T["bota"] + 0.2, T["bota"] + 0.5, T["ortopedica"] + 0.4, T["chato"] + 0.2, T["flexivel"] + 0.2,
            T["dor"] + 0.3, T["pode4"] + 0.6, T["anulado2"] + 0.3, T["molda"] + 0.2, T["arco"] + 0.4,
            T["off"] + 0.1, T["manda"] + 0.5, T["manda"] + 1.6]


VAOS = (("tênis", 1, 0.45), ("descalço", 1, 0.45), ("bota", 1, 0.45))
render = fazer_render_jogo(quadro, ANCORAS, FIM_DE, VAOS, _extra_T, sons, tempos_previa, respiro_cta=0.8)
