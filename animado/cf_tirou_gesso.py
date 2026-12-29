# -*- coding: utf-8 -*-
"""COMO FUNCIONA — "TIROU O GESSO: / CADÊ O MÚSCULO?" (perna fina, dura e descascando depois do gesso).

Mesmo estilo e mesmas peças das cenas aprovadas (fundo, capa, selo, etiqueta com linha-guia, seta, carimbo
ouro, brilhos, legenda karaokê, CTA com aviãozinho: cf_comum, cf_alongamento, cf_gesso_placa). O mundo é a
perna de uma CRIANÇA vista de lado (bermuda azul, pé para a direita), desenho chapado e opaco, sem osso e sem
exame. O que cada palavra-âncora dispara:
  * quadro 0: o gesso já serrado em duas metades, abertas para os lados (a de trás para a esquerda, a da
    frente para a direita), e a perna FINA no meio, com escamas claras na pele; o gancho é o único texto;
  * "Tirou": as metades do gesso saem do quadro; "fina": contorno tracejado da panturrilha de ANTES em volta
    da perna fina + setas para dentro + FINA; "dura": o pé tenta subir, trava e treme (anel no tornozelo) +
    DURA; "descascando": as escamas acendem + DESCASCANDO; "normal?": "?" pulsando;
  * "Costuma": carimbo ouro COSTUMA SER NORMAL; "Músculo"/"afina": MÚSCULO PARADO AFINA (as setas para dentro
    voltam); "semanas": calendário sem números virando folhas + EM POUCAS SEMANAS;
  * "Articulação": anel dourado no tornozelo; "endurece": o pé tenta mexer e trava de novo + ARTICULAÇÃO
    PARADA / ENDURECE;
  * "pele": rótulo A PELE DESCASCA nas escamas; "coberta": o contorno do gesso volta tracejado (a pele que
    ficou coberta); "solta": algumas escamas se soltam e caem devagar;
  * "uso": o pé passa a mexer solto, para cima e para baixo + COM O USO; "volta": a panturrilha começa a
    encher em direção ao contorno de antes + VOLTA AOS POUCOS com barra que enche devagar (sem número);
    "criança": cartão NA CRIANÇA / COSTUMA SER MAIS RÁPIDO; "rápido": brilhos e a barra anda mais;
  * "esfregue": uma esponja esfrega a pele e leva um X âmbar + NÃO ESFREGUE; "água"/"morna": bacia com
    ondinhas de vapor + ÁGUA MORNA; "hidratante": frasco de hidratante, a pele ganha brilho e as escamas somem
    + HIDRATANTE;
  * sinais de alerta (cartão SINAIS DE ALERTA, a parte mais destacada): "Dor"/"aumenta": estrela âmbar na
    canela que cresce + DOR QUE AUMENTA; "inchaço"/"forte": a perna incha, setas para fora + INCHAÇO FORTE;
    "vermelha"/"quente": a perna fica de um VERMELHO DE PELE (o do vídeo dos pinos), com ondas de calor (nunca vermelho-sangue) +
    PERNA VERMELHA E QUENTE; "vá"/"pronto-socorro"/"hora": cartão vermelho PRONTO-SOCORRO NA HORA sob os sinais, longe do pé (COM-89, 29/12/2026);
  * "Manda": CTA padrão com o aviãozinho.
Guardrails: criança vestida (bermuda), pele opaca de desenho, nenhum osso, nenhum exame, nenhum sangue, nenhuma
ferida; escamas claras estilizadas; "vermelha e quente" em vermelho de pele, ondas em laranja; nenhum número na tela. Todo texto
desenhado está em ep["tela"]. Cena PRESA ao roteiro pelas palavras-âncora (palavra ausente = KeyError).
"""
import math

import numpy as np
import skia

from .cf_alongamento import (CX, F_BLACK, F_SEMI, OURO, PELE, W, brilhos, clamp, e_back, e_in_back, e_inout,
                             e_out, fundo, larg_texto, lerp, lerpc, paint, prog, texto)
from .cf_comum import capa, carimbo as carimbo_ouro, fazer_render, interface, selo_como_funciona
from .cf_gesso_placa import FUNDO_CARTAO, _rejunta, etiqueta, ponta, seta, tracejado_path

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "tirou": ("tirou", 1, False), "fina": ("fina", 1, False), "dura": ("dura", 1, False),
    "descascando": ("descascando", 1, False), "normal": ("normal", 1, False),
    "costuma1": ("costuma", 1, False), "musculo1": ("músculo", 1, False), "afina": ("afina", 1, False),
    "semanas": ("semanas", 1, False), "articulacao": ("articulação", 1, False),
    "endurece": ("endurece", 1, False), "pele1": ("pele", 1, False), "coberta": ("coberta", 1, False),
    "solta": ("solta", 1, False), "uso": ("uso", 1, False), "volta": ("volta", 1, False),
    "poucos": ("poucos", 1, False), "crianca": ("criança", 1, False), "rapido": ("rápido", 1, False),
    "esfregue": ("esfregue", 1, False), "agua": ("água", 1, False), "morna": ("morna", 1, False),
    "hidratante": ("hidratante", 1, False), "dor": ("dor", 1, False), "aumenta": ("aumenta", 1, False),
    "inchaco": ("inchaço", 1, False), "forte": ("forte", 1, False), "vermelha": ("vermelha", 1, False),
    "quente": ("quente", 1, False), "va": ("vá", 1, False), "pronto": ("pronto-socorro", 1, False),
    "hora": ("hora", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"fina", "dura", "descascando", "músculo", "afina", "articulação", "endurece", "pele", "solta",
            "uso", "volta", "poucos", "criança", "esfregue", "morna", "hidratante", "dor", "aumenta", "inchaço",
            "forte", "vermelha", "quente", "pronto-socorro", "hora"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
T_FINA, T_DURA, T_DESC, T_INTERROG = "FINA", "DURA", "DESCASCANDO", "?"
T_NORMAL = "COSTUMA SER NORMAL"
T_AFINA, T_SEMANAS = "MÚSCULO PARADO AFINA", "EM POUCAS SEMANAS"
T_ART, T_ENDURECE = "ARTICULAÇÃO PARADA", "ENDURECE"
T_SOLTA = "A PELE DESCASCA"                 # "se solta" podia normalizar ferida
T_USO, T_POUCOS = "COM O USO", "VOLTA AOS POUCOS"
T_CRIANCA, T_RAPIDO = "NA CRIANÇA", "COSTUMA SER MAIS RÁPIDO"
T_ESFREGUE, T_AGUA, T_HIDRA = "NÃO ESFREGUE", "ÁGUA MORNA", "HIDRATANTE"
T_ALERTA = "SINAIS DE ALERTA"
T_DOR, T_INCHACO = "DOR QUE AUMENTA", "INCHAÇO FORTE"
T_VERMELHA, T_QUENTE = "PERNA VERMELHA", "E QUENTE"
T_ATEND, T_NAHORA = "PRONTO-SOCORRO", "NA HORA"
T_ILUS = "desenho ilustrativo"

# ------------------------------------------------------------------ cores
AMBAR = "#FFA53A"
LARANJA = "#FF8A2A"
AZUL_TXT = "#9CC9FF"
PELE_ESC, PELE_CL, PELE_LINHA = "#D9957A", "#F8CDB6", "#B97A62"
BERMUDA, BERMUDA_ESC, BERMUDA_CL = "#3F7FC1", "#2C5E93", "#5E9AD6"
GESSO_CL, GESSO_ESC, GESSO_LINHA = "#F6F8FA", "#C3CDD6", "#9AA8B5"
ESCAMA, ESCAMA_LINHA = "#FFF7EE", "#DDBBA6"
COL = 560                                 # coluna dos rótulos (a perna fica à esquerda)
JAN0, JAN1 = 226, 1250                    # janela da cena (abaixo do selo, acima da legenda)

# ------------------------------------------------------------------ geometria da perna (vista de lado)
Y_HEM = 392                               # barra da bermuda
Y_GESSO0 = 528                            # o gesso começa logo abaixo do joelho
ANKLE = (392.0, 985.0)                    # centro do tornozelo (o pé gira em volta dele)


def _catmull(ys, xs, y):
    """Interpolação Catmull-Rom de x(y) por nós (ys crescente)."""
    n = len(ys)
    if y <= ys[0]:
        return xs[0]
    if y >= ys[-1]:
        return xs[-1]
    i = max(j for j in range(n - 1) if ys[j] <= y)
    u = (y - ys[i]) / (ys[i + 1] - ys[i])
    p0 = xs[max(i - 1, 0)]; p1 = xs[i]; p2 = xs[i + 1]; p3 = xs[min(i + 2, n - 1)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)


YS = (300.0, Y_HEM, 470.0, 560.0, 650.0, 740.0, 830.0, 920.0, 990.0, 1010.0)


def x_tras(y, m, s):
    """Contorno de trás (panturrilha). m: músculo (0 fina, 1 como antes); s: inchaço."""
    xs = (288, 290, 300, lerp(262, 236, m) - 10 * s, lerp(250, 212, m) - 26 * s, lerp(268, 238, m) - 24 * s,
          lerp(305, 290, m) - 16 * s, 334 - 8 * s, 348 - 4 * s, 350)
    return _catmull(YS, xs, y)


def x_frente(y, m, s):
    """Contorno da frente (canela: quase não muda com o músculo)."""
    xs = (508, 506, 500, lerp(480, 486, m) + 8 * s, lerp(466, 474, m) + 16 * s, lerp(456, 462, m) + 16 * s,
          448 + 12 * s, 438 + 6 * s, 434 + 2 * s, 434)
    return _catmull(YS, xs, y)


def perna_path(m, s, y0=300.0, y1=1010.0, n=70):
    p = skia.Path()
    ys = [lerp(y0, y1, i / n) for i in range(n + 1)]
    p.moveTo(x_tras(ys[0], m, s), ys[0])
    for y in ys[1:]:
        p.lineTo(x_tras(y, m, s), y)
    for y in reversed(ys):
        p.lineTo(x_frente(y, m, s), y)
    p.close()
    return p


def contorno_tras_path(m, s, y0=470.0, y1=960.0, n=50):
    p = skia.Path()
    for i in range(n + 1):
        y = lerp(y0, y1, i / n)
        (p.moveTo if i == 0 else p.lineTo)(x_tras(y, m, s), y)
    return p


def _suave_fechado(pts):
    """Path fechado suave (Catmull-Rom -> bézier) pelos pontos."""
    p = skia.Path(); n = len(pts)
    p.moveTo(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    p.close()
    return p


PE = _suave_fechado([(352, 962), (340, 1010), (352, 1058), (420, 1068), (510, 1070), (566, 1062), (584, 1046),
                     (572, 1026), (520, 1016), (470, 1000), (440, 972)])


def pe_path(ang, s=0.0):
    p = skia.Path(PE)
    if s > 0:
        m = skia.Matrix(); m.setScale(1 + 0.05 * s, 1 + 0.08 * s, ANKLE[0], ANKLE[1]); p.transform(m)
    m = skia.Matrix(); m.setRotate(ang, ANKLE[0], ANKLE[1]); p.transform(m)
    return p


def bermuda_path():
    p = skia.Path()
    p.moveTo(250, 120); p.lineTo(540, 120); p.lineTo(546, Y_HEM + 8)
    p.quadTo(400, Y_HEM + 22, 268, Y_HEM + 6); p.close()
    return p


def _uniao(a, b):
    return skia.Op(a, b, skia.PathOp.kUnion_PathOp)


def _engorda(pth, w):
    pp = skia.Paint(AntiAlias=True); pp.setStyle(skia.Paint.kStroke_Style); pp.setStrokeWidth(w)
    pp.setStrokeJoin(skia.Paint.kRound_Join)
    borda = skia.Path(); pp.getFillPath(pth, borda)
    return _uniao(pth, borda)


def _gesso_path():
    base = _uniao(perna_path(1.0, 0.0), pe_path(0.0))
    base = _engorda(base, 30)
    caixa = skia.Path(); caixa.addRect(skia.Rect(0, Y_GESSO0, 534, 1200))
    return skia.Op(base, caixa, skia.PathOp.kIntersect_PathOp)


GESSO = _gesso_path()
CORTE = [(398, 480), (386, 640), (392, 800), (396, 940), (404, 1120)]


def _lado(esq):
    p = skia.Path()
    x_borda = -400 if esq else 1400
    p.moveTo(x_borda, CORTE[0][1])
    for q in CORTE:
        p.lineTo(*q)
    p.lineTo(x_borda, CORTE[-1][1]); p.close()
    return p


GESSO_TRAS = skia.Op(GESSO, _lado(True), skia.PathOp.kIntersect_PathOp)
GESSO_FRENTE = skia.Op(GESSO, _lado(False), skia.PathOp.kIntersect_PathOp)

# ------------------------------------------------------------------ estado no tempo
def musculo(t, T):
    m = 0.42 * e_inout(prog(t, T["volta"], T["poucos"] + 0.6))
    m += 0.28 * e_inout(prog(t, T["crianca"] + 0.2, T["rapido"] + 0.5))
    return m


def inchaco(t, T):
    return e_out(prog(t, T["inchaco"] - 0.05, T["forte"] + 0.3))


def calor(t, T):
    return e_inout(prog(t, T["vermelha"] - 0.05, T["quente"] + 0.25))


def escamas_amt(t, T):
    a = lerp(0.6, 1.0, e_out(prog(t, T["descascando"] - 0.05, T["descascando"] + 0.3)))
    return a * (1 - 0.88 * e_inout(prog(t, T["hidratante"] + 0.1, T["hidratante"] + 0.9)))


def trava(t, t0, amp=7.0):
    """O pé tenta subir, para no meio e treme (articulação dura). Ângulo em graus (negativo = sobe)."""
    k = t - t0
    if k < 0 or k > 1.1:
        return 0.0
    sobe = -amp * e_out(clamp(k / 0.25)) * (1 - e_inout(prog(k, 0.7, 1.1)))
    treme = 1.2 * math.sin(k * 60) * (1 if 0.22 < k < 0.7 else 0)
    return sobe + treme


def angulo_pe(t, T):
    ang = trava(t, T["dura"]) + trava(t, T["endurece"] - 0.05)
    # "uso": o pé mexe solto, para cima e para baixo, cada vez mais amplo
    a0, a1 = T["uso"], T["esfregue"] - 0.3
    if a0 <= t <= a1 + 0.6:
        amp = lerp(6, 16, prog(t, a0, T["rapido"])) * prog(t, a0, a0 + 0.3) * (1 - prog(t, a1, a1 + 0.6))
        ang += -amp * (0.5 - 0.5 * math.cos(2 * math.pi * 0.9 * (t - a0)))
    return ang


def gesso_abre(t, T):
    """-> deslocamento lateral de cada metade e alfa. Quadro 0: já aberto; "Tirou": saem do quadro."""
    k = e_in_back(prog(t, T["tirou"], T["tirou"] + 0.55), 1.2)
    d = lerp(150, 900, k)
    return d, 1 - prog(t, T["tirou"] + 0.4, T["tirou"] + 0.55)


# ------------------------------------------------------------------ escamas
_RNG = np.random.default_rng(23)
ESCAMAS = [(float(_RNG.uniform(0.08, 0.92)), float(_RNG.uniform(0.12, 0.88)), float(_RNG.uniform(0.75, 1.25)),
            float(_RNG.uniform(-35, 35)), float(_RNG.uniform(0, 1))) for _ in range(46)]


def escama(cv, x, y, esc, rot, a):
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(esc, esc)
    p = skia.Path()
    p.moveTo(-11, 2); p.quadTo(-4, -7, 11, -3); p.quadTo(5, 5, -11, 2); p.close()
    cv.drawPath(p, paint(ESCAMA, int(235 * a)))
    cv.drawPath(p, paint(ESCAMA_LINHA, int(200 * a), "stroke", 1.6))
    cv.drawLine(-6, 0, 7, -2, paint("#FFFFFF", int(200 * a), "stroke", 1.4))
    cv.restore()


def escamas(cv, t, T, m, s):
    amt = escamas_amt(t, T)
    if amt <= 0.01:
        return
    acende = prog(t, T["descascando"], T["descascando"] + 0.15) * (1 - prog(t, T["descascando"] + 0.5, T["descascando"] + 1.2))
    for i, (u, v, esc, rot, sorte) in enumerate(ESCAMAS):
        y = lerp(Y_GESSO0 + 20, 950, u)
        xb, xf = x_tras(y, m, s) + 14, x_frente(y, m, s) - 14
        x = lerp(xb, xf, v)
        # "solta": algumas se soltam e caem devagar, girando
        if sorte < 0.3:
            k = t - (T["solta"] + 0.15 * sorte / 0.3)
            if k > 0:
                x += -40 * k * (0.5 + sorte); y += 70 * k * k + 20 * k
                rot += 120 * k
                a_queda = 1 - clamp(k / 1.3)
                if a_queda <= 0:
                    continue
                escama(cv, x, y, esc, rot, amt * a_queda)
                continue
        if acende > 0:
            cv.drawCircle(x, y, 14 * esc, paint("#FFFFFF", int(90 * acende), blur=6))
        escama(cv, x, y, esc, rot, amt)


# ------------------------------------------------------------------ perna, pé, bermuda, gesso
def pinta_pele(cv, pth, x0, x1, quente):
    pele = lerpc(PELE, "#E36365", 0.58 * quente)               # mesmo vermelho de pele do cf_qualdosdois_pino
    esc = lerpc(PELE_ESC, "#C8474C", 0.58 * quente)
    cl = lerpc(PELE_CL, "#F08F8A", 0.58 * quente)
    sh = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)],
                                        [skia.Color(*_rgb(esc)), skia.Color(*_rgb(pele)), skia.Color(*_rgb(cl)),
                                         skia.Color(*_rgb(pele)), skia.Color(*_rgb(esc))],
                                        [0.0, 0.25, 0.55, 0.8, 1.0])
    cv.drawPath(pth, paint(pele, shader=sh))
    cv.drawPath(pth, paint(lerpc(PELE_LINHA, "#A8383E", 0.6 * quente), 255, "stroke", 3))


def _rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def perna_inteira(cv, t, T):
    m, s, q = musculo(t, T), inchaco(t, T), calor(t, T)
    ang = angulo_pe(t, T)
    pe = pe_path(ang, s)
    pr = perna_path(m, s)
    # sombra
    cv.drawPath(_uniao(pr, pe), paint("#000000", 70, blur=16))
    pinta_pele(cv, _uniao(pr, pe), 230, 590, q)              # perna e pé numa peça só (sem emenda)
    # dedinhos (riscos no fim do pé)
    cv.save(); cv.translate(ANKLE[0], ANKLE[1]); cv.rotate(ang); cv.translate(-ANKLE[0], -ANKLE[1])
    for dx in (0, 14):
        cv.drawLine(552 - dx, 1030 + dx * 0.4, 560 - dx, 1050, paint(PELE_LINHA, 170, "stroke", 2))
    cv.restore()
    # hidratante: brilho na pele
    br = prog(t, T["hidratante"] + 0.1, T["hidratante"] + 0.6) * (1 - prog(t, T["dor"] - 0.4, T["dor"]))
    if br > 0:
        cv.save(); cv.clipPath(pr, skia.ClipOp.kIntersect, True)
        xs = lerp(250, 470, prog(t, T["hidratante"] + 0.1, T["hidratante"] + 1.0))
        cv.drawRect(skia.Rect(xs - 40, 520, xs + 40, 960), paint("#FFFFFF", int(80 * br), blur=24))
        cv.drawLine(300, 600, 290, 880, paint("#FFFFFF", int(110 * br), "stroke", 8, blur=6))
        cv.restore()
    escamas(cv, t, T, m, s)
    # calor: brilho avermelhado em volta e ondas laranja que sobem
    if q > 0:
        cv.save(); cv.clipPath(_uniao(pr, pe), skia.ClipOp.kDifference, True)          # só por FORA: a pele não vira laranja
        cv.drawPath(pr, paint("#FF6A4A", int(120 * q), "stroke", 26, blur=18)); cv.restore()
        for i, (xx, yb) in enumerate(((175, 820), (200, 700), (535, 800), (520, 680))):
            fase = (t * 0.9 + i * 0.27) % 1.0
            y0 = yb - 120 * fase
            a = q * math.sin(math.pi * fase)
            w = skia.Path(); w.moveTo(xx, y0)
            for k in range(1, 9):
                w.lineTo(xx + 10 * math.sin(k * 1.2 + t * 6), y0 - k * 11)
            cv.drawPath(w, paint(LARANJA, int(200 * a), "stroke", 5))
    bermuda(cv)


def bermuda(cv):
    b = bermuda_path()
    cv.drawPath(b, paint("#000000", 80, blur=10))
    sh = skia.GradientShader.MakeLinear([skia.Point(250, 0), skia.Point(546, 0)],
                                        [skia.Color(*_rgb(BERMUDA_ESC)), skia.Color(*_rgb(BERMUDA_CL)),
                                         skia.Color(*_rgb(BERMUDA)), skia.Color(*_rgb(BERMUDA_ESC))],
                                        [0.0, 0.35, 0.7, 1.0])
    cv.drawPath(b, paint(BERMUDA, shader=sh))
    cv.drawPath(b, paint("#1F4670", 255, "stroke", 3))
    bainha = skia.Path(); bainha.moveTo(270, Y_HEM - 14); bainha.quadTo(400, Y_HEM + 2, 544, Y_HEM - 6)
    pp = paint("#FFFFFF", 150, "stroke", 2.5); pp.setPathEffect(skia.DashPathEffect.Make([10, 7], 0))
    cv.drawPath(bainha, pp)


def metade_gesso(cv, pth, dx, rot, a, esq):
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save(); cv.translate(dx, 0); cv.rotate(rot, 400, 760)
    cv.drawPath(pth, paint("#000000", 80, blur=12))
    sh = skia.GradientShader.MakeLinear([skia.Point(200, 0), skia.Point(560, 0)],
                                        [skia.Color(*_rgb(GESSO_ESC)), skia.Color(*_rgb(GESSO_CL)),
                                         skia.Color(*_rgb(GESSO_CL)), skia.Color(*_rgb(GESSO_ESC))],
                                        [0.0, 0.4, 0.6, 1.0])
    cv.drawPath(pth, paint(GESSO_CL, shader=sh))
    cv.save(); cv.clipPath(pth, skia.ClipOp.kIntersect, True)
    for i in range(18):                                            # voltas da faixa
        y = Y_GESSO0 + 8 + i * 34
        cv.drawLine(180, y + 22, 620, y, paint("#B3BFCA", 200, "stroke", 2.2))
    # borda serrada: o forro de algodão aparece na beira do corte
    z = skia.Path(); z.moveTo(*CORTE[0])
    for q in CORTE[1:]:
        z.lineTo(*q)
    cv.drawPath(z, paint("#FFFDF6", 255, "stroke", 16))
    cv.drawPath(z, paint("#D8D2C4", 255, "stroke", 3))
    cv.restore()
    cv.drawPath(pth, paint(GESSO_LINHA, 255, "stroke", 2.5))
    cv.restore()
    cv.restore()


def gesso(cv, t, T):
    d, a = gesso_abre(t, T)
    metade_gesso(cv, GESSO_TRAS, -d, -6 * min(d, 300) / 150, a, True)
    metade_gesso(cv, GESSO_FRENTE, d, 6 * min(d, 300) / 150, a, False)


def gesso_fantasma(cv, t, T):
    """"coberta": o contorno do gesso volta tracejado (onde a pele ficou coberta)."""
    a = prog(t, T["coberta"] - 0.05, T["coberta"] + 0.3) * (1 - prog(t, T["uso"] - 0.3, T["uso"]))
    if a <= 0:
        return
    cv.drawPath(GESSO, paint("#FFFFFF", int(40 * a)))
    tracejado_path(cv, GESSO, "#FFFFFF", a * 0.9, larg=4, traco=16, vazio=11, fase=-t * 20)


def contorno_antes(cv, t, T):
    """A panturrilha de ANTES do gesso, tracejada (fica até o músculo voltar)."""
    a = prog(t, T["fina"] - 0.05, T["fina"] + 0.3) * (1 - prog(t, T["esfregue"] - 0.4, T["esfregue"]))
    if a <= 0:
        return
    pth = contorno_tras_path(1.0, 0.0, 500, 930)
    cv.drawPath(pth, paint("#FFFFFF", int(50 * a), "stroke", 12, blur=6))
    tracejado_path(cv, pth, "#FFFFFF", a, larg=4.5, traco=16, vazio=11, fase=-t * 18)


def setas_dentro(cv, t, T, t0, dur=1.6):
    k = t - t0
    if k < 0 or k > dur:
        return
    a = clamp(k / 0.15) * (1 - prog(k, dur - 0.3, dur))
    m = musculo(t, T)
    for y in (610, 690):
        x0 = x_tras(y, 1.0, 0.0) - 44
        x1 = x_tras(y, m, 0.0) - 8
        pr = e_out(clamp(k / 0.45))
        seta(cv, (x0, y), ((x0 + x1) / 2, y), (lerp(x0, x1, pr), y), "#FFFFFF", a, larg=5, tam=18)


def setas_fora(cv, t, T):
    k = t - T["inchaco"]
    a = prog(t, T["inchaco"], T["inchaco"] + 0.2) * (1 - prog(t, T["vermelha"] - 0.2, T["vermelha"] + 0.2))
    if a <= 0:
        return
    pul = 10 * math.sin(k * 7)
    s = inchaco(t, T)
    for y in (640, 740):
        xb = x_tras(y, musculo(t, T), s) - 10
        seta(cv, (xb, y), (xb - 30, y), (xb - 60 - pul, y), AMBAR, a, larg=5, tam=18)
        xf = x_frente(y, musculo(t, T), s) + 10
        seta(cv, (xf, y), (xf + 30, y), (xf + 60 + pul, y), AMBAR, a, larg=5, tam=18)


def anel_tornozelo(cv, t, t0, dur=1.3, cor=OURO):
    k = t - t0
    if k < 0 or k > dur:
        return
    a = clamp(k / 0.12) * (1 - prog(k, dur - 0.3, dur))
    r = 56 + 6 * math.sin(k * 9)
    cv.drawCircle(ANKLE[0], ANKLE[1], r, paint(cor, int(90 * a), "stroke", 14, blur=8))
    cv.drawCircle(ANKLE[0], ANKLE[1], r, paint(cor, int(255 * a), "stroke", 4))


def estrela_dor(cv, t, T):
    a = prog(t, T["dor"] - 0.05, T["dor"] + 0.15) * (1 - prog(t, T["inchaco"] - 0.1, T["inchaco"] + 0.2))
    if a <= 0:
        return
    cresce = lerp(0.7, 1.25, e_back(prog(t, T["aumenta"], T["aumenta"] + 0.35)))
    pul = 1 + 0.08 * math.sin((t - T["dor"]) * 10)
    x, y = 478, 700
    cv.save(); cv.translate(x, y); cv.scale(cresce * pul, cresce * pul)
    p = skia.Path()
    for i in range(16):
        r = 46 if i % 2 == 0 else 20
        ang = i * math.pi / 8
        (p.moveTo if i == 0 else p.lineTo)(r * math.cos(ang), r * math.sin(ang))
    p.close()
    cv.drawPath(p, paint(AMBAR, int(110 * a), blur=10))
    cv.drawPath(p, paint(AMBAR, int(255 * a)))
    cv.drawPath(p, paint("#0B1824", int(200 * a), "stroke", 3))
    cv.restore()


def mundo(cv, t, T):
    contorno_antes(cv, t, T)
    perna_inteira(cv, t, T)
    gesso_fantasma(cv, t, T)
    gesso(cv, t, T)
    setas_dentro(cv, t, T, T["fina"] + 0.05)
    setas_dentro(cv, t, T, T["afina"] - 0.05)
    setas_fora(cv, t, T)
    anel_tornozelo(cv, t, T["dura"])
    anel_tornozelo(cv, t, T["articulacao"], dur=T["endurece"] - T["articulacao"] + 1.2)
    estrela_dor(cv, t, T)
    esponja(cv, t, T)
    creme(cv, t, T)
    brilhos(cv, 300, 720, t, T["rapido"] + 0.05, n=12, raio=170)
    brilhos(cv, 330, 720, t, T["hidratante"] + 0.35, n=12, raio=170)


# ------------------------------------------------------------------ objetos dos cuidados
def esponja(cv, t, T):
    t0, t1 = T["esfregue"] - 0.25, T["agua"] - 0.1
    a = prog(t, t0, t0 + 0.2) * (1 - prog(t, t1, t1 + 0.3))
    if a <= 0:
        return
    x = 340 + 60 * math.sin((t - t0) * 14) * (1 - prog(t, T["esfregue"] + 0.45, T["esfregue"] + 0.6))
    y = 720
    cv.save(); cv.translate(x, y); cv.rotate(-12)
    rr = skia.RRect.MakeRectXY(skia.Rect(-70, -38, 70, 38), 18, 18)
    cv.drawRRect(rr, paint("#000000", int(90 * a), blur=8))
    cv.drawRRect(rr, paint("#F3C94B", int(255 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-70, 12, 70, 38), 14, 14), paint("#4FA36B", int(255 * a)))
    for (px, py) in ((-40, -16), (-10, -22), (22, -12), (46, -20), (-26, 2), (8, 0), (36, 4)):
        cv.drawCircle(px, py, 4.5, paint("#C99A22", int(220 * a)))
    cv.drawRRect(rr, paint("#8A6A12", int(255 * a), "stroke", 2.5))
    cv.restore()
    # X âmbar por cima, quando a esponja para
    k = t - (T["esfregue"] + 0.5)
    if k > 0:
        ax = a * clamp(k / 0.12)
        esc = lerp(1.6, 1.0, e_out(clamp(k / 0.18)))
        cv.save(); cv.translate(340, 720); cv.scale(esc, esc)
        for sx in (-1, 1):
            cv.drawLine(-60 * sx, -60, 60 * sx, 60, paint("#0B1824", int(220 * ax), "stroke", 24))
            cv.drawLine(-60 * sx, -60, 60 * sx, 60, paint(AMBAR, int(255 * ax), "stroke", 15))
        cv.restore()


def creme(cv, t, T):
    """"hidratante": um pingo de creme na pele que se espalha."""
    k = t - (T["hidratante"] - 0.05)
    a = clamp(k / 0.15) * (1 - prog(t, T["hidratante"] + 0.5, T["hidratante"] + 0.9))
    if k < 0 or a <= 0:
        return
    r = lerp(10, 26, e_out(clamp(k / 0.3)))
    cv.save(); cv.translate(320, 700)
    p = skia.Path(); p.addOval(skia.Rect(-r * 1.4, -r, r * 1.4, r))
    cv.drawPath(p, paint("#FFFFFF", int(240 * a)))
    cv.drawArc(skia.Rect(-r * 0.8, -r * 0.6, r * 0.8, r * 0.6), 200, 220, False, paint("#E3E8EE", int(230 * a), "stroke", 3))
    cv.restore()


def icone_calendario(cv, x, y, t, t0, a):
    """Calendário sem números: folhas viram uma a uma."""
    if a <= 0:
        return
    w, h = 120, 110
    rr = skia.RRect.MakeRectXY(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 14, 14)
    cv.drawRRect(rr, paint("#000000", int(80 * a), blur=8))
    cv.drawRRect(rr, paint("#F4F6F8", int(255 * a)))
    topo = skia.RRect.MakeRectXY(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 30), 14, 14)
    cv.drawRRect(topo, paint(OURO, int(255 * a)))
    cv.drawRect(skia.Rect(x - w / 2, y - h / 2 + 18, x + w / 2, y - h / 2 + 30), paint(OURO, int(255 * a)))
    for sx in (-30, 30):
        cv.drawLine(x + sx, y - h / 2 - 10, x + sx, y - h / 2 + 10, paint("#5E7186", int(255 * a), "stroke", 6))
    for r in range(3):
        for c in range(4):
            cv.drawRect(skia.Rect(x - 44 + c * 24, y - 12 + r * 20, x - 30 + c * 24, y - 2 + r * 20),
                        paint("#C3CDD6", int(255 * a)))
    k = t - t0                                                       # folhas virando
    if 0 <= k < 1.6:
        f = (k * 3) % 1.0
        esc = math.cos(math.pi * f)
        cv.save(); cv.translate(x, y - h / 2 + 30); cv.scale(1, esc)
        cv.drawRect(skia.Rect(-w / 2 + 4, 0, w / 2 - 4, h - 34), paint("#FFFFFF" if esc > 0 else "#DDE3E9", int(235 * a)))
        cv.restore()


def icone_bacia(cv, x, y, t, a):
    if a <= 0:
        return
    p = skia.Path()
    p.moveTo(x - 70, y - 10); p.lineTo(x + 70, y - 10); p.quadTo(x + 60, y + 50, x, y + 50)
    p.quadTo(x - 60, y + 50, x - 70, y - 10); p.close()
    cv.drawPath(p, paint("#000000", int(80 * a), blur=8))
    cv.drawPath(p, paint("#8FB8DE", int(255 * a)))
    cv.drawOval(skia.Rect(x - 70, y - 22, x + 70, y + 2), paint("#CFE6FA", int(255 * a)))
    cv.drawOval(skia.Rect(x - 70, y - 22, x + 70, y + 2), paint("#5E86AC", int(255 * a), "stroke", 3))
    cv.drawPath(p, paint("#5E86AC", int(255 * a), "stroke", 3))
    for i, dx in enumerate((-30, 0, 30)):                             # vapor suave (morna)
        w = skia.Path(); y0 = y - 30
        for k in range(9):
            xx = x + dx + 7 * math.sin(k * 0.9 + t * 4 + i)
            (w.moveTo if k == 0 else w.lineTo)(xx, y0 - k * 7)
        cv.drawPath(w, paint("#FFFFFF", int(170 * a), "stroke", 4))


def icone_frasco(cv, x, y, a):
    if a <= 0:
        return
    corpo = skia.RRect.MakeRectXY(skia.Rect(x - 32, y - 30, x + 32, y + 56), 16, 16)
    cv.drawRRect(corpo, paint("#000000", int(80 * a), blur=8))
    cv.drawRRect(corpo, paint("#F4F6F8", int(255 * a)))
    cv.drawRRect(corpo, paint("#9AA8B5", int(255 * a), "stroke", 3))
    cv.drawRect(skia.Rect(x - 32, y + 4, x + 32, y + 30), paint("#9CC9FF", int(255 * a)))
    cv.drawRect(skia.Rect(x - 10, y - 50, x + 10, y - 30), paint("#5E7186", int(255 * a)))
    cv.drawRect(skia.Rect(x - 10, y - 58, x + 34, y - 48), paint("#5E7186", int(255 * a)))
    cv.drawCircle(x + 40, y - 53, 6, paint("#FFFFFF", int(255 * a)))


def icone_seta_cima(cv, x, y, a):
    seta(cv, (x, y + 26), (x, y), (x, y - 28), AMBAR, a, larg=8, tam=22)


def icone_incha(cv, x, y, a):
    seta(cv, (x - 6, y), (x - 14, y), (x - 26, y), AMBAR, a, larg=6, tam=14)
    seta(cv, (x + 6, y), (x + 14, y), (x + 26, y), AMBAR, a, larg=6, tam=14)


def icone_calor(cv, x, y, t, a):
    for i, dx in enumerate((-16, 0, 16)):
        w = skia.Path()
        for k in range(8):
            xx = x + dx + 5 * math.sin(k * 1.1 + t * 6 + i)
            (w.moveTo if k == 0 else w.lineTo)(xx, y + 24 - k * 7)
        cv.drawPath(w, paint(LARANJA, int(255 * a), "stroke", 5))


# ------------------------------------------------------------------ rótulos e cartões
def chip(cv, s, x, y, cor, a, tam=36, cor_txt=None):
    """Rótulo sem linha-guia (canto esquerdo em x, linha de base em y)."""
    etiqueta(cv, s, x, y, None, cor, a, tam=tam, cor_txt=cor_txt)


def cartao(cv, x0, y0, w, h, a, cor=OURO, brilho=0.0, esc=1.0):
    cv.save(); cv.translate(x0 + w / 2, y0 + h / 2); cv.scale(esc, esc); cv.translate(-(x0 + w / 2), -(y0 + h / 2))
    if brilho > 0:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8), 30, 30),
                     paint(cor, int(a * 160 * brilho), blur=18))
    rr = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 24, 24)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 4))


def rotulos(cv, t, T):
    # --- 1ª frase: fina, dura, descascando, normal?
    a_fim1 = 1 - prog(t, T["costuma1"] - 0.15, T["costuma1"] + 0.1)
    etiqueta(cv, T_FINA, COL + 40, 560, (x_tras(600, 0, 0) + 6, 600), OURO,
             prog(t, T["fina"] + 0.05, T["fina"] + 0.35) * a_fim1)
    etiqueta(cv, T_DURA, COL + 40, 700, (ANKLE[0] + 40, ANKLE[1] - 30), OURO,
             prog(t, T["dura"] + 0.05, T["dura"] + 0.35) * a_fim1)
    etiqueta(cv, T_DESC, COL + 40, 840, (400, 840), OURO,
             prog(t, T["descascando"] + 0.05, T["descascando"] + 0.35) * a_fim1)
    a = prog(t, T["normal"] - 0.05, T["normal"] + 0.2) * a_fim1
    if a > 0:
        pul = 1 + 0.12 * math.sin((t - T["normal"]) * 7.5)
        cv.save(); cv.translate(900, 420); cv.scale(pul, pul)
        cv.drawCircle(0, -30, 58, paint(FUNDO_CARTAO, int(235 * a)))
        cv.drawCircle(0, -30, 58, paint(OURO, int(255 * a), "stroke", 4))
        texto(cv, T_INTERROG, 0, 0, F_BLACK, 86, OURO, int(255 * a))
        cv.restore()
    # --- "Costuma ser, sim": carimbo
    carimbo_ouro(cv, T_NORMAL, 540, 640, -4, T["costuma1"] - 0.02, t,
                 dur=T["musculo1"] - T["costuma1"] + 0.05, tam=58)
    # --- músculo parado afina em poucas semanas
    a_fim2 = 1 - prog(t, T["articulacao"] - 0.2, T["articulacao"] + 0.1)
    etiqueta(cv, T_AFINA, COL - 20, 520, (x_tras(640, 0, 0) + 6, 640), OURO,
             prog(t, T["musculo1"] + 0.05, T["musculo1"] + 0.35) * a_fim2, tam=34)
    a = prog(t, T["semanas"] - 0.25, T["semanas"]) * a_fim2
    icone_calendario(cv, COL + 30, 660, t, T["semanas"] - 0.2, a)
    chip(cv, T_SEMANAS, COL + 104, 682, "#FFFFFF", prog(t, T["semanas"] + 0.0, T["semanas"] + 0.3) * a_fim2, tam=30)
    # --- articulação parada endurece
    a_fim3 = 1 - prog(t, T["pele1"] - 0.2, T["pele1"] + 0.1)
    etiqueta(cv, T_ART, COL - 20, 780, (ANKLE[0] + 52, ANKLE[1] - 22), OURO,
             prog(t, T["articulacao"] + 0.05, T["articulacao"] + 0.35) * a_fim3, tam=34)
    chip(cv, T_ENDURECE, COL - 20, 860, "#FFFFFF", prog(t, T["endurece"] + 0.05, T["endurece"] + 0.35) * a_fim3, tam=34)
    # --- a pele se solta
    a_fim4 = 1 - prog(t, T["uso"] - 0.2, T["uso"] + 0.1)
    etiqueta(cv, T_SOLTA, COL, 640, (420, 700), OURO, prog(t, T["pele1"] + 0.05, T["pele1"] + 0.35) * a_fim4)
    # --- com o uso, volta aos poucos; na criança, costuma ser mais rápido
    a_fim5 = 1 - prog(t, T["esfregue"] - 0.35, T["esfregue"] - 0.05)
    chip(cv, T_USO, COL, 500, OURO, prog(t, T["uso"] + 0.0, T["uso"] + 0.3) * a_fim5)
    a = prog(t, T["volta"] + 0.0, T["volta"] + 0.3) * a_fim5
    if a > 0:
        chip(cv, T_POUCOS, COL, 590, "#FFFFFF", a)
        x0, y0, w = COL + 26 * (1 - e_out(a)), 618, 400
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + 22), 11, 11), paint(FUNDO_CARTAO, int(220 * a)))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + 22), 11, 11), paint(OURO, int(255 * a), "stroke", 2.5))
        f = musculo(t, T) / 1.0
        if f > 0.01:
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 4, y0 + 4, x0 + 4 + (w - 8) * f, y0 + 18), 7, 7),
                         paint(OURO, int(255 * a)))
    k = t - (T["crianca"] - 0.05)
    a = clamp(k / 0.15) * a_fim5
    if k > 0 and a > 0:
        w1 = larg_texto(T_CRIANCA, F_BLACK, 50); w2 = larg_texto(T_RAPIDO, F_SEMI, 30)
        w = max(w1, w2) + 56; x0, y0, h = COL - 20, 720, 150
        cartao(cv, x0, y0, w, h, a, brilho=1 - clamp(k / 0.9), esc=lerp(0.6, 1.0, e_back(clamp(k / 0.4))))
        texto(cv, T_CRIANCA, x0 + w / 2, y0 + 70, F_BLACK, 50, OURO, int(255 * a))
        texto(cv, T_RAPIDO, x0 + w / 2, y0 + 118, F_SEMI, 30, "#FFFFFF", int(255 * a))
        cv.restore()
    # --- cuidados: não esfregue, água morna, hidratante
    a_fim6 = 1 - prog(t, T["dor"] - 0.3, T["dor"] - 0.05)
    a = prog(t, T["esfregue"] - 0.05, T["esfregue"] + 0.25) * a_fim6
    if a > 0:
        cv.drawCircle(COL + 50, 500, 44, paint(FUNDO_CARTAO, int(230 * a)))
        cv.drawCircle(COL + 50, 500, 44, paint(AMBAR, int(255 * a), "stroke", 4))
        for sx in (-1, 1):
            cv.drawLine(COL + 50 - 20 * sx, 480, COL + 50 + 20 * sx, 520, paint(AMBAR, int(255 * a), "stroke", 9))
        chip(cv, T_ESFREGUE, COL + 110, 516, AMBAR, a)
    a = prog(t, T["agua"] - 0.05, T["agua"] + 0.25) * a_fim6
    icone_bacia(cv, COL + 50, 680, t, a)
    chip(cv, T_AGUA, COL + 130, 700, "#FFFFFF", prog(t, T["morna"] - 0.1, T["morna"] + 0.2) * a_fim6)
    a = prog(t, T["hidratante"] - 0.1, T["hidratante"] + 0.2) * a_fim6
    icone_frasco(cv, COL + 50, 850, a)
    chip(cv, T_HIDRA, COL + 130, 880, OURO, a)
    # --- sinais de alerta
    a_cta = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.15)
    k = t - (T["dor"] - 0.25)
    a = clamp(k / 0.2) * a_cta
    if k > 0 and a > 0:
        x0, y0, w, h = 520, 300, 540, 455
        cartao(cv, x0, y0, w, h, a, cor=AMBAR, brilho=0.4 + 0.3 * math.sin(t * 4), esc=lerp(0.85, 1.0, e_back(clamp(k / 0.35))))
        texto(cv, T_ALERTA, x0 + w / 2, y0 + 70, F_BLACK, 44, AMBAR, int(255 * a))
        cv.drawLine(x0 + 40, y0 + 96, x0 + w - 40, y0 + 96, paint(AMBAR, int(120 * a), "stroke", 2))
        linhas = ((T_DOR, "dor", icone_seta_cima), (T_INCHACO, "inchaco", icone_incha), (T_VERMELHA, "vermelha", None))
        for i, (s, chave, ic) in enumerate(linhas):
            ai = a * prog(t, T[chave] - 0.05, T[chave] + 0.2)
            if ai <= 0:
                continue
            yy = y0 + 170 + i * 110
            dx = 20 * (1 - e_out(ai))
            if ic is None:
                icone_calor(cv, x0 + 62 + dx, yy - 14, t, ai)
            else:
                ic(cv, x0 + 62 + dx, yy - 14, ai)
            if i == 2:
                texto(cv, T_VERMELHA, x0 + 118 + dx, yy - 14, F_BLACK, 34, "#FFFFFF", int(255 * ai), centro=False)
                texto(cv, T_QUENTE, x0 + 118 + dx, yy + 30, F_BLACK, 34, LARANJA, int(255 * ai), centro=False)
            else:
                texto(cv, s, x0 + 118 + dx, yy, F_BLACK, 34, "#FFFFFF", int(255 * ai), centro=False)
        cv.restore()
    k = t - (T["va"] - 0.05)
    a = clamp(k / 0.18) * a_cta
    if k > 0 and a > 0:
        x0, y0, w, h = 520, 786, 540, 176                        # sob SINAIS DE ALERTA: não cobre o pé nem a legenda
        acende = 0.5 + 0.5 * math.sin(t * 5) if t > T["pronto"] else 1 - clamp(k / 0.6)
        cartao(cv, x0, y0, w, h, a, cor="#FFB3AC", brilho=acende, esc=lerp(0.6, 1.0, e_back(clamp(k / 0.4))))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 2, y0 + 2, x0 + w - 2, y0 + h - 2), 22, 22), paint("#D64045", int(255 * a)))
        for dx, dy in ((30, 10), (10, 30)):                      # cruz branca: o mesmo aviso dos outros vídeos
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 + 62 - dx, y0 + h / 2 - dy, x0 + 62 + dx, y0 + h / 2 + dy), 6, 6), paint("#FFFFFF", int(255 * a)))
        tam = min(50, 50 * (w - 112 - 30) / larg_texto(T_ATEND, F_BLACK, 50))
        for i, s in enumerate((T_ATEND, T_NAHORA)):
            texto(cv, s, x0 + 112, y0 + 80 + 58 * i, F_BLACK, tam, "#FFFFFF", int(255 * a), centro=False)
        cv.restore()


# ------------------------------------------------------------------ quadro
def camera(t, T):
    """(escala, foco_x, foco_y, tela_x, tela_y): leve aproximação nas escamas; recua no alerta."""
    s, fx, fy, px, py = 1.0, 400, 700, 400, 730
    for (a, b), alvo in (((T["pele1"] - 0.2, T["pele1"] + 0.4), (1.1, 380, 760, 380, 760)),
                         ((T["uso"] - 0.3, T["uso"] + 0.3), (1.0, 400, 700, 400, 730)),
                         ((T["dor"] - 0.4, T["dor"]), (0.92, 400, 700, 345, 760))):
        k = e_inout(prog(t, a, b))
        s, fx, fy, px, py = (lerp(s, alvo[0], k), lerp(fx, alvo[1], k), lerp(fy, alvo[2], k),
                             lerp(px, alvo[3], k), lerp(py, alvo[4], k))
    tremor = 0.0
    for t0, f in ((T["tirou"] + 0.3, 5), (T["costuma1"], 4)):
        kk = t - t0
        if 0 <= kk < 0.35:
            tremor += f * math.sin(kk * 70) * (1 - kk / 0.35)
    return s, fx, fy, px + tremor, py


def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    s, fx, fy, px, py = camera(t, T)
    jan = skia.Rect(0, JAN0, W, JAN1)
    cv.save(); cv.clipRect(jan)
    cv.saveLayer(jan, None)
    cv.save(); cv.translate(px, py); cv.scale(s, s); cv.translate(-fx, -fy)
    mundo(cv, t, T)
    cv.restore()
    for ya, yb, c0, c1 in ((JAN0, JAN0 + 40, 0, 255), (JAN1 - 30, JAN1, 255, 0)):
        masc = skia.Paint(AntiAlias=True)
        masc.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(0, ya), skia.Point(0, yb)],
            [skia.ColorSetARGB(c0, 0, 0, 0), skia.ColorSetARGB(c1, 0, 0, 0)]))
        masc.setBlendMode(skia.BlendMode.kDstIn)
        cv.drawRect(skia.Rect(0, ya, W, yb), masc)
    cv.restore()
    cv.restore()
    rotulos(cv, t, T)
    a_il = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.15)
    if a_il > 0:
        lw = larg_texto(T_ILUS, F_SEMI, 26)
        cima = prog(t, T["costuma1"] - 0.3, T["costuma1"])
        if cima < 1:
            texto(cv, T_ILUS, 1040 - lw, 1262, F_SEMI, 26, AZUL_TXT, int(190 * a_il * (1 - cima)), centro=False, contorno=5)
        if cima > 0:
            texto(cv, T_ILUS, 1040 - lw, 262, F_SEMI, 26, AZUL_TXT, int(190 * a_il * cima), centro=False, contorno=5)
    capa(cv, t, T["costuma1"] - 0.3, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["costuma1"], T["costuma1"] + 0.4) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, _rejunta(blocos), DESTAQUE)


# ------------------------------------------------------------------ som e prévias
def sons(T):
    ev = [(T["tirou"] + 0.05, "crackle", 0.6), (T["tirou"] + 0.2, "whoosh", 0.6),
          (T["fina"] + 0.05, "pop", 0.5), (T["dura"] + 0.25, "click", 0.7), (T["descascando"], "shimmer", 0.4),
          (T["normal"], "pop", 0.5), (T["costuma1"] - 0.02, "thump", 0.8), (T["musculo1"] + 0.05, "pop", 0.45),
          (T["semanas"] - 0.2, "whoosh", 0.3), (T["articulacao"], "ping", 0.45), (T["endurece"] + 0.2, "click", 0.7),
          (T["pele1"], "pop", 0.45), (T["coberta"], "whoosh", 0.3), (T["solta"] + 0.1, "shimmer", 0.35),
          (T["uso"], "pop", 0.5), (T["volta"], "ping", 0.4), (T["crianca"], "pop", 0.55),
          (T["rapido"] + 0.05, "ding", 0.45), (T["esfregue"] - 0.2, "whoosh", 0.35),
          (T["esfregue"] + 0.5, "thump", 0.7), (T["agua"], "pop", 0.45), (T["hidratante"], "shimmer", 0.5),
          (T["dor"] - 0.25, "whoosh", 0.5), (T["dor"], "thump", 0.7), (T["aumenta"], "pop", 0.5),
          (T["inchaco"], "pop", 0.55), (T["vermelha"], "pop", 0.55), (T["va"], "thump", 0.85),
          (T["pronto"], "ding", 0.5), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.3, T["fina"] + 0.5, T["descascando"] + 0.5, T["normal"] + 0.3, T["costuma1"] + 0.5,
            T["semanas"] + 0.5, T["endurece"] + 0.4, T["solta"] + 0.5, T["poucos"] + 0.3, T["rapido"] + 0.4,
            T["esfregue"] + 0.7, T["morna"] + 0.3, T["hidratante"] + 0.6, T["aumenta"] + 0.3, T["forte"] + 0.3,
            T["quente"] + 0.3, T["hora"] + 0.3, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa)
