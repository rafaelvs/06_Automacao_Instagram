# -*- coding: utf-8 -*-
"""COMO FUNCIONA — caroço atrás do joelho da criança ("CAROÇO ATRÁS DO JOELHO / DA CRIANÇA: É GRAVE?").

Mesmo estilo das cenas aprovadas (fundo azul-petróleo com partículas, marfim, dourado, rótulos com fio
e ponto, cartão de atenção, legenda karaokê, CTA com aviãozinho). Peças reaproveitadas por import:
cf_osgood_sever (chip, triângulo de atenção, paleta da perna, âmbar) e cf_joelho_quadril (contorno
liso Catmull-Rom, etiqueta com fio, onda, tique).

  * Uma perna de DESENHO, de lado (pé para a direita, então a parte de TRÁS do joelho fica à esquerda),
    pele lisa e OPACA, de bermuda. Atrás do joelho, um calombo arredondado da MESMA pele (contorno
    unido ao da perna): já aparece no quadro 0, junto do gancho.
  * "caroço": o calombo cresce um pouco (com uma onda); "macio": balança como gelatina e entra o
    rótulo CAROÇO MACIO; "atrás": anel dourado tracejado em volta da dobra do joelho.
  * "cisto": a perna recua para a direita e entra, à esquerda, um balão de lupa SOLTO, ligado ao
    calombo só por um pontilhado. Dentro, um esquema (desenho ilustrativo do cisto poplíteo, de Baker):
    dois blocos marfim genéricos (a articulação), o espaço entre eles com líquido azul, e atrás uma
    bolsinha do MESMO azul ligada por um gargalo. "bolsinha": a bolsinha se enche e balança;
    "líquido": o líquido ondula; "articulação": o espaço da articulação acende e gotinhas correm pelo
    gargalo até a bolsinha (o líquido é parecido).
  * "costuma": o balão sai; a perna vai para a esquerda e a coluna da direita mostra COSTUMA NÃO DOER
    (nenhum brilho de dor), EM MUITAS CRIANÇAS, SOME SOZINHO ("some": o calombo começa a encolher e
    termina de sumir depois de "anos"). Calendário com folhas virando em "meses" / "anos" e o rótulo
    MESES OU ANOS.
  * "isso": a coluna troca para NA MAIORIA DAS VEZES / ACOMPANHAR / SEM OPERAR; "acompanha": o
    calendário ganha três tiques (as consultas de acompanhamento).
  * "caroço" (2ª): a perna sai e entra o cartão de atenção ÂMBAR (nunca vermelho-sangue): CAROÇO DURO
    (pedrinha facetada), VERMELHO (o ponto é desenhado em LARANJA/âmbar, como pediu o Dr.), CRESCE
    RÁPIDO (setas para cima), DOR QUE ACORDA À NOITE (lua); "avaliação": AVALIAÇÃO SEM DEMORA.
A cena é PRESA ao roteiro pelas palavras-âncora (ANCORAS): mudar o roteiro sem elas quebra o render
de propósito (KeyError), em vez de sair vídeo dessincronizado. Todo texto desenhado está em
ep["tela"] (o render recusa o vídeo se não estiver).
"""
import math

import skia

from .cf_alongamento import (F_BLACK, F_SEMI, OSSO_B, OSSO_C, OSSO_L, OURO, PELE, C, brilhos, clamp, e_back,
                             e_in_back, e_inout, e_out, fundo, larg_texto, lerp, paint, prog, texto)
from .cf_alongamento import BG_OUT, CX, W
from .cf_comum import fazer_render, interface, selo_como_funciona
from .cf_joelho_quadril import etiqueta, onda, suave, tique
from .cf_osgood_sever import (AMARELO, AZUL, FUNDO_CARTAO, PELE_CL, PELE_ESC, PELE_LINHA, SHORT, SHORT_CL,
                              SHORT_ESC, _alfa, _p, chip, triangulo_atencao)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "caroco1": ("caroço", 1, False), "macio": ("macio", 1, False), "atras": ("atrás", 1, False),
    "cisto": ("cisto", 1, False), "bolsinha": ("bolsinha", 1, False), "liquido": ("líquido", 1, False),
    "articulacao": ("articulação", 1, False), "costuma": ("costuma", 1, False), "doer": ("doer", 1, False),
    "muitas": ("muitas", 1, False), "some": ("some", 1, False), "meses": ("meses", 1, False),
    "anos": ("anos", 1, False), "isso": ("isso", 1, False), "maioria": ("maioria", 1, False),
    "acompanha": ("acompanha", 1, False), "operar": ("operar", 1, False), "caroco2": ("caroço", 2, False),
    "duro": ("duro", 1, False), "vermelho": ("vermelho", 1, False), "cresce": ("cresce", 1, False),
    "dor": ("dor", 1, False), "noite": ("noite", 1, False), "avaliacao": ("avaliação", 1, False),
    "manda": ("manda", 1, False),
}
DESTAQUE = {"caroço", "macio", "atrás", "joelho", "cisto", "bolsinha", "líquido", "articulação", "doer",
            "sozinho", "meses", "anos", "acompanha", "operar", "duro", "vermelho", "rápido", "noite",
            "avaliação", "demora"}

# ------------------------------------------------------------------ textos da tela (TODOS em ep["tela"])
T_MACIO = "CAROÇO MACIO"
T_CISTO = "CISTO"
T_BOLSA = "BOLSINHA COM LÍQUIDO"
T_PARECIDO = "PARECIDO COM O DA ARTICULAÇÃO"
T_DOER, T_MUITAS, T_SOME = "COSTUMA NÃO DOER", "EM MUITAS CRIANÇAS", "SOME SOZINHO"
T_MESES = "MESES OU ANOS"
T_MAIORIA, T_ACOMP, T_SEMOP = "NA MAIORIA DAS VEZES", "ACOMPANHAR", "SEM OPERAR"
ALERTAS = ("CAROÇO DURO", "VERMELHO", "CRESCE RÁPIDO", "DOR QUE ACORDA À NOITE")
T_AVAL = "AVALIAÇÃO SEM DEMORA"
T_ILUS = "desenho ilustrativo"

# ------------------------------------------------------------------ paleta própria
LIQ, LIQ_CL, LIQ_LINHA = "#6FB9EC", "#BFE6FF", "#DDF3FF"
LARANJA = "#FF9F43"                 # o sinal "vermelho" é desenhado em laranja/âmbar (pedido do Dr.)

# ------------------------------------------------------------------ a perna (de lado, pé para a direita)
# local: chão em y = 0, tornozelo em x = 0. A parte de TRÁS do joelho fica à esquerda (x ≈ -70, y ≈ -470).
_POST = [(-128, -905), (-126, -800), (-112, -680), (-92, -575), (-74, -505), (-70, -455), (-82, -385),
         (-92, -310), (-80, -230), (-60, -152), (-48, -102), (-58, -56), (-66, -22), (-46, 2)]
_PE = [(20, 5), (110, 5), (164, 2), (182, -14), (162, -36), (104, -58), (54, -86), (40, -122)]
_ANT = [(44, -200), (50, -300), (56, -396), (64, -452), (68, -505), (68, -566), (78, -680), (86, -800),
        (84, -905)]
PERNA = suave(_POST + _PE + _ANT + [(-22, -918)])
TOPO = -930
P_CISTO = (-78, -476)                # centro do calombo (atrás do joelho)
P_DOBRA = (-66, -476)


def _bermuda():
    p = skia.Path()
    p.moveTo(-150, -960); p.lineTo(104, -960)
    p.cubicTo(108, -860, 110, -770, 104, -700)
    p.cubicTo(40, -688, -70, -684, -140, -700)
    p.cubicTo(-150, -780, -156, -880, -150, -960)
    p.close()
    return p


BERMUDA = _bermuda()
_SH_PELE = skia.GradientShader.MakeLinear([skia.Point(-120, 0), skia.Point(190, 0)],
                                          [C(PELE_ESC), C(PELE), C(PELE_CL), C(PELE), C(PELE)],
                                          [0.0, 0.16, 0.38, 0.6, 1.0])
_MASC_AL = (0, 18, 70, 150, 215, 245, 255)
_MASC_POS = [0.0, 0.18, 0.38, 0.58, 0.76, 0.9, 1.0]


def calombo(tam, sx=1.0, sy=1.0):
    """Calombo arredondado atrás do joelho (local). `tam` 0..1; sx/sy = o balanço de gelatina."""
    rx, ry = 34 * tam * sx, 46 * tam * sy
    cx = P_CISTO[0] + 14 * (1 - tam)            # pequeno: fica colado ao contorno; grande: salta para trás
    p = skia.Path(); p.addOval(skia.Rect(cx - rx, P_CISTO[1] - ry, cx + rx, P_CISTO[1] + ry))
    return p


def na_tela(pose, lx, ly):
    x, yf, s = pose
    return x + lx * s, yf + ly * s


def perna(cv, pose, tam, sx, sy, a, tinta=0.0):
    """Perna OPACA + calombo (contorno unido); o alto da bermuda dissolve no fundo (máscara DstIn).
    `tinta`: brilho azul-claro suave no calombo enquanto o balão mostra o líquido."""
    x, yf, s = pose
    if a <= 0 or s <= 0:
        return
    forma = PERNA
    if tam > 0.02:
        u = skia.Op(PERNA, calombo(tam, sx, sy), skia.PathOp.kUnion_PathOp)
        if u is not None:
            forma = u
    cv.save(); cv.translate(x, yf); cv.scale(s, s)
    cv.drawOval(skia.Rect(-90, -10, 200, 16), paint("#000000", int(80 * a), blur=10))
    caixa = skia.Rect(-200, TOPO - 40, 240, 30)
    cv.saveLayer(caixa, _alfa(a)) if a < 1 else cv.saveLayer(caixa, None)
    cv.drawPath(forma, paint(PELE, 255, shader=_SH_PELE))
    cv.save(); cv.clipPath(forma, skia.ClipOp.kIntersect, True)
    cv.drawPath(forma, paint(PELE_ESC, 150, "stroke", 30, blur=14))
    cv.drawOval(skia.Rect(40, -500, 76, -440), paint(PELE_CL, 120, blur=8))            # luz na frente do joelho
    if tam > 0.02:
        cx = P_CISTO[0] + 14 * (1 - tam)
        cv.drawCircle(cx - 8 * tam, P_CISTO[1] - 14 * tam, 18 * tam, paint("#FFE3D4", 170, blur=8))
        if tinta > 0:
            cv.drawCircle(cx, P_CISTO[1], 40 * tam, paint(LIQ_CL, int(110 * tinta), blur=12))
    cv.restore()
    b = paint(SHORT); b.setPathEffect(skia.CornerPathEffect.Make(16))
    cv.drawPath(BERMUDA, paint("#000000", 60, blur=8))
    cv.drawPath(BERMUDA, b)
    cv.drawLine(-138, -712, 100, -714, paint(SHORT_ESC, 255, "stroke", 5))
    cv.drawLine(-24, -950, -18, -760, paint(SHORT_CL, 140, "stroke", 4))
    cv.drawPath(forma, _p(PELE_LINHA, 230, "stroke", 3.6 / max(s, 0.5), junta=True))
    cv.drawPath(BERMUDA, _p(SHORT_ESC, 200, "stroke", 2.5 / max(s, 0.5), junta=True))
    masc = skia.Paint(AntiAlias=True)
    masc.setShader(skia.GradientShader.MakeLinear([skia.Point(0, TOPO), skia.Point(0, TOPO + 200)],
                                                  [skia.ColorSetARGB(v, 0, 0, 0) for v in _MASC_AL], _MASC_POS))
    masc.setBlendMode(skia.BlendMode.kDstIn)
    cv.drawRect(caixa, masc)
    cv.restore()
    cv.restore()


# ------------------------------------------------------------------ poses (a "câmera")
POSE_A = (600, 1120, 0.95)          # abertura: perna no centro, joelho no meio da tela
POSE_B = (730, 1010, 0.80)          # balão à esquerda
POSE_C = (370, 1110, 0.90)          # coluna de textos à direita


def _mix(a, b, k):
    return tuple(lerp(u, v, k) for u, v in zip(a, b))


def pose(t, T):
    ent = lerp(0.94, 1.0, e_back(prog(t, 0.0, 0.5)))
    a = (POSE_A[0], POSE_A[1], POSE_A[2] * ent)
    k1 = e_inout(prog(t, T["cisto"] - 0.45, T["cisto"] + 0.2))
    k2 = e_inout(prog(t, T["costuma"] + 0.05, T["costuma"] + 0.6))
    return _mix(_mix(a, POSE_B, k1), POSE_C, k2)


def a_perna(t, T):
    return 1 - prog(t, T["caroco2"] + 0.0, T["caroco2"] + 0.2)


def tamanho(t, T):
    """Tamanho do calombo: já visível na capa; cresce no "caroço"; encolhe de "some" até depois de "anos"."""
    k = e_back(prog(t, T["caroco1"] - 0.05, T["caroco1"] + 0.4))
    base = lerp(0.72, 1.0, k)
    some = e_inout(prog(t, T["some"] + 0.05, T["anos"] + 0.7))
    return base * (1 - some)


def gelatina(t, T):
    k = t - T["macio"]
    if k < 0:
        return 1.0, 1.0
    w = 0.16 * math.exp(-3.2 * k) * math.sin(2 * math.pi * 2.4 * k)
    return 1 + w, 1 - w


# ------------------------------------------------------------------ balão de lupa com o esquema do cisto
BX, BY, BR = 300, 610, 210


def _bloco(cx, cy, w, h):
    p = skia.Path(); n = 64
    for i in range(n):
        ph = 2 * math.pi * i / n
        c, s = math.cos(ph), math.sin(ph)
        (p.moveTo if i == 0 else p.lineTo)(cx + w / 2 * math.copysign(abs(c) ** 0.6, c),
                                           cy + h / 2 * math.copysign(abs(s) ** 0.6, s))
    p.close()
    return p


BLOCO_SUP = _bloco(36, -86, 230, 136)
BLOCO_INF = _bloco(36, 86, 230, 136)
ESPACO = skia.Path(); ESPACO.addRRect(skia.RRect.MakeRectXY(skia.Rect(-82, -34, 156, 34), 30, 30))
GARGALO = skia.Path(); GARGALO.addRRect(skia.RRect.MakeRectXY(skia.Rect(-108, -13, -70, 13), 8, 8))
_SH_LENTE = skia.GradientShader.MakeRadial(skia.Point(-40, -50), 260, [C("#2B5C7A"), C("#183B52")])
_SH_OSSO = skia.GradientShader.MakeLinear([skia.Point(0, -160), skia.Point(0, 160)],
                                          [C(OSSO_C), C(OSSO_C), C(OSSO_B)], [0.0, 0.5, 1.0])


def bolsa(enche):
    r = 1.0 * enche
    p = skia.Path(); p.addOval(skia.Rect(-128 - 60 * r, -76 * r + 6, -128 + 60 * r, 76 * r + 6))
    return p


def esc_balao(t, T):
    return e_back(prog(t, T["cisto"] - 0.1, T["cisto"] + 0.35)) * (1 - e_in_back(prog(t, T["costuma"] - 0.05, T["costuma"] + 0.3)))


def balao(cv, t, T):
    esc = esc_balao(t, T)
    if esc <= 0.01:
        return
    by = BY + 5 * math.sin(t * 1.2)
    cv.save(); cv.translate(BX, by); cv.scale(esc, esc)
    cv.drawCircle(0, 14, BR + 6, paint("#000000", 110, blur=22))
    cv.save()
    clip = skia.Path(); clip.addCircle(0, 0, BR)
    cv.clipPath(clip, skia.ClipOp.kIntersect, True)
    cv.drawRect(skia.Rect(-BR, -BR, BR, BR), paint("#2B5C7A", shader=_SH_LENTE))
    enche = lerp(0.82, 1.0, e_back(prog(t, T["bolsinha"] - 0.05, T["bolsinha"] + 0.4)))
    bal = 1 + 0.05 * math.exp(-2.5 * max(0, t - T["bolsinha"])) * math.sin(2 * math.pi * 2 * max(0, t - T["bolsinha"]))
    cv.save(); cv.translate(-128, 6); cv.scale(bal, 2 - bal); cv.translate(128, -6)
    B = bolsa(enche)
    liq = skia.Op(skia.Op(B, GARGALO, skia.PathOp.kUnion_PathOp), ESPACO, skia.PathOp.kUnion_PathOp)
    cv.drawPath(liq, paint(LIQ, 215))
    # o líquido ondula (faixa clara que corre dentro da bolsinha e do espaço da articulação)
    ond = prog(t, T["liquido"] - 0.05, T["liquido"] + 0.3)
    cv.save(); cv.clipPath(liq, skia.ClipOp.kIntersect, True)
    for j in range(2):
        w = skia.Path(); y0 = -18 + 30 * j
        w.moveTo(-200, y0)
        for i in range(1, 41):
            xx = -200 + i * 10
            w.lineTo(xx, y0 + (4 + 6 * ond) * math.sin(xx / 22 + t * (2.2 + 2.8 * ond) + j))
        cv.drawPath(w, paint(LIQ_CL, int(90 + 90 * ond), "stroke", 6, blur=2))
    acende = prog(t, T["articulacao"] - 0.05, T["articulacao"] + 0.3)
    if acende > 0:
        pu = 0.5 + 0.5 * math.cos(2 * math.pi * (t - T["articulacao"]) / 0.9)
        cv.drawPath(ESPACO, paint("#FFFFFF", int(acende * (40 + 50 * pu))))
    cv.restore()
    cv.drawPath(liq, _p(LIQ_LINHA, 230, "stroke", 4, junta=True))
    cv.restore()
    # os blocos da articulação (genéricos, marfim), por cima do espaço
    for bl in (BLOCO_SUP, BLOCO_INF):
        cv.save(); cv.translate(0, 6); cv.drawPath(bl, paint("#000000", 60, blur=10)); cv.restore()
        cv.drawPath(bl, paint(OSSO_C, shader=_SH_OSSO))
        cv.drawPath(bl, _p(OSSO_L, 170, "stroke", 3, junta=True))
    # gotinhas do espaço da articulação até a bolsinha, pelo gargalo: o líquido é parecido
    if acende > 0:
        for i in range(4):
            q = ((t - T["articulacao"]) / 1.1 + i / 4) % 1.0
            x = lerp(-20, -150, e_inout(q)); y = 6 * math.sin(q * 6)
            al = acende * clamp(q * 5) * clamp((1 - q) * 5)
            cv.drawCircle(x, y, 13, paint("#FFFFFF", int(110 * al), blur=6))
            cv.drawCircle(x, y, 7, paint("#FFFFFF", int(240 * al)))
    cv.restore()
    cv.drawCircle(0, 0, BR, paint("#000000", 90, "stroke", 24, blur=8))
    cv.drawCircle(0, 0, BR, paint(OURO, 255, "stroke", 12))
    cv.drawCircle(0, 0, BR - 10, paint("#FFFFFF", 80, "stroke", 3))
    cv.drawArc(skia.Rect(-150, -150, 150, 150), 200, 50, False, paint("#FFFFFF", 70, "stroke", 6))
    cv.restore()
    brilhos(cv, BX, by, t, T["cisto"] + 0.1, n=12, raio=200)


def ligacao(cv, t, T, p):
    """Pontilhado do calombo até a borda do balão (o balão mostra o que é aquele caroço)."""
    a = prog(t, T["cisto"] + 0.2, T["cisto"] + 0.45) * (1 - prog(t, T["costuma"] - 0.15, T["costuma"] + 0.05))
    if a <= 0:
        return
    cx, cy = na_tela(p, P_CISTO[0] - 30, P_CISTO[1])
    ang = math.atan2(cy - BY, cx - BX)
    ex, ey = BX + (BR + 8) * math.cos(ang), BY + (BR + 8) * math.sin(ang)
    cv.drawLine(cx, cy, ex, ey, _p(OURO, int(230 * a), "stroke", 5, traco=(14, 10), fase=-(t * 30) % 24))
    cv.drawCircle(cx, cy, 8, paint(FUNDO_CARTAO, int(220 * a)))
    cv.drawCircle(cx, cy, 6, paint(OURO, int(255 * a)))


# ------------------------------------------------------------------ calendário (meses ou anos; acompanhar)
CAL_X, CAL_Y = 820, 850


def calendario(cv, t, T):
    a = prog(t, T["meses"] - 0.15, T["meses"] + 0.2) * (1 - prog(t, T["caroco2"] + 0.0, T["caroco2"] + 0.2))
    if a <= 0:
        return
    k = e_back(prog(t, T["meses"] - 0.15, T["meses"] + 0.3))
    cv.save(); cv.translate(CAL_X, CAL_Y); cv.scale(lerp(0.6, 1.0, k), lerp(0.6, 1.0, k))
    corpo = skia.RRect.MakeRectXY(skia.Rect(-120, -100, 120, 110), 20, 20)
    cv.drawRRect(corpo, paint("#000000", int(90 * a), blur=12))
    cv.drawRRect(corpo, paint(FUNDO_CARTAO, int(240 * a)))
    cv.drawRRect(corpo, paint(AZUL, int(255 * a), "stroke", 4))
    cv.save(); cv.clipRRect(corpo, True)
    cv.drawRect(skia.Rect(-120, -100, 120, -50), paint(AZUL, int(220 * a)))
    cv.restore()
    for x in (-60, 60):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 8, -122, x + 8, -82), 8, 8), paint(OURO, int(255 * a)))
    cel = [(-80 + 53 * (i % 4), -18 + 44 * (i // 4)) for i in range(12)]
    for (x, y) in cel:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 19, y - 15, x + 19, y + 15), 6, 6),
                     paint("#FFFFFF", int(40 * a)))
    # folhas virando enquanto se fala "meses ou anos"
    t0, t1 = T["meses"], T["anos"] + 0.6
    if t0 <= t <= t1 + 0.35:
        q = ((t - t0) / 0.38) % 1.0
        if t > t1:
            q = min(1.0, (t - t0) / 0.38 - math.floor((t1 - t0) / 0.38))
        h = 210 * (1 - e_inout(q))
        fol = skia.RRect.MakeRectXY(skia.Rect(-116, -50, 116, -50 + h * 0.76), 12, 12)
        cv.drawRRect(fol, paint("#E8F3FF", int(200 * a * (1 - q * 0.6))))
        cv.drawRRect(fol, paint(AZUL, int(220 * a * (1 - q * 0.6)), "stroke", 2.5))
    # acompanhar: três tiques (as consultas)
    for i, ci in enumerate((1, 6, 11)):
        tk = T["acompanha"] + 0.05 + 0.28 * i
        pr = e_out(prog(t, tk, tk + 0.3))
        x, y = cel[ci]
        tique(cv, x - 26, y + 14, pr, OURO, a, esc=0.85, larg=6)
    cv.restore()
    chip(cv, T_MESES, CAL_X, CAL_Y + 190, OURO, a * prog(t, T["meses"], T["meses"] + 0.25), tam=38)


# ------------------------------------------------------------------ coluna da direita (textos)
COL_X = 790


def coluna(cv, t, T):
    sai1 = 1 - prog(t, T["isso"] - 0.1, T["isso"] + 0.15)
    for s, chave, y, cor, tam in ((T_DOER, "doer", 420, "#FFFFFF", 36), (T_MUITAS, "muitas", 506, AZUL, 34),
                                  (T_SOME, "some", 600, OURO, 46)):
        k = e_out(prog(t, T[chave] - 0.08, T[chave] + 0.3))
        a = clamp(k * 1.5) * sai1
        if a > 0:
            chip(cv, s, COL_X + 30 * (1 - k), y, cor, a, tam=tam, borda=OURO if cor == OURO else AZUL)
    fim = 1 - prog(t, T["caroco2"] + 0.0, T["caroco2"] + 0.2)
    for s, t_in, y, cor, tam in ((T_MAIORIA, T["maioria"] - 0.1, 430, AZUL, 34),
                                 (T_ACOMP, T["acompanha"], 528, OURO, 56),
                                 (T_SEMOP, T["operar"] - 0.05, 616, "#FFFFFF", 46)):
        k = e_out(prog(t, t_in - 0.05, t_in + 0.3))
        a = clamp(k * 1.5) * fim
        if a <= 0:
            continue
        cv.save(); cv.translate(COL_X, y + 14 * (1 - k)); cv.scale(lerp(0.9, 1.0, k), lerp(0.9, 1.0, k))
        texto(cv, s, 0, 0, F_BLACK, tam, cor, int(255 * a), contorno=9)
        cv.restore()


# ------------------------------------------------------------------ cartão de atenção (âmbar)
CA_X0, CA_X1, CA_Y0, CA_Y1 = 80, 1000, 520, 1118
CX_A = (CA_X0 + CA_X1) / 2


def pedra(cv, x, y, a, dureza):
    """Pedrinha facetada (caroço duro): contorno anguloso, sem textura de pele."""
    if a <= 0:
        return
    pts = [(-30, 6), (-20, -22), (6, -30), (28, -14), (30, 12), (10, 28), (-18, 24)]
    p = skia.Path(); p.moveTo(x + pts[0][0], y + pts[0][1])
    for px, py in pts[1:]:
        p.lineTo(x + px, y + py)
    p.close()
    cv.drawPath(p, paint("#C9D2DA", int(255 * a)))
    cv.drawPath(p, _p("#6C7A88", int(255 * a), "stroke", 3, junta=True))
    cv.drawLine(x - 20, y - 22, x + 4, y + 4, paint("#FFFFFF", int(150 * a), "stroke", 3))
    cv.drawLine(x + 4, y + 4, x + 30, y + 12, paint("#6C7A88", int(170 * a), "stroke", 2.5))
    if dureza > 0:
        cv.drawPath(p, _p(AMARELO, int(200 * a * dureza), "stroke", 4, junta=True))


def ponto_laranja(cv, x, y, a, t):
    if a <= 0:
        return
    pu = 0.5 + 0.5 * math.sin(t * 5)
    cv.drawCircle(x, y, 34 + 4 * pu, paint(LARANJA, int(90 * a), blur=12))
    cv.drawCircle(x, y, 24, paint(LARANJA, int(255 * a)))
    cv.drawCircle(x - 7, y - 8, 7, paint("#FFE2C2", int(200 * a), blur=2))


def setas_sobe(cv, x, y, a, t):
    if a <= 0:
        return
    for j in range(2):
        q = ((t * 1.6) + j * 0.5) % 1.0
        yy = y + 20 - 34 * q
        al = a * clamp(q * 4) * clamp((1 - q) * 4)
        ch = skia.Path(); ch.moveTo(x - 22, yy + 12); ch.lineTo(x, yy - 10); ch.lineTo(x + 22, yy + 12)
        cv.drawPath(ch, _p(AMARELO, int(255 * max(al, 0.35 * a)), "stroke", 8, junta=True))


def lua(cv, x, y, a):
    if a <= 0:
        return
    cv.saveLayer(skia.Rect(x - 40, y - 40, x + 40, y + 40), None)
    cv.drawCircle(x, y, 26, paint(AMARELO, int(255 * a)))
    rec = paint("#000000", 255); rec.setBlendMode(skia.BlendMode.kClear)
    cv.drawCircle(x + 12, y - 9, 22, rec)
    cv.restore()
    for sx, sy, r in ((x + 24, y + 14, 4), (x + 30, y - 22, 3)):
        cv.drawCircle(sx, sy, r, paint("#FFFFFF", int(220 * a)))


def cartao_atencao(cv, t, T):
    t_in = T["caroco2"]
    a_g = prog(t, t_in + 0.1, t_in + 0.4) * (1 - prog(t, T["manda"] - 0.45, T["manda"] - 0.1))
    if a_g <= 0:
        return
    dy = 70 * (1 - e_out(prog(t, t_in + 0.1, t_in + 0.55)))
    cv.save(); cv.translate(0, dy)
    card = skia.RRect.MakeRectXY(skia.Rect(CA_X0, CA_Y0, CA_X1, CA_Y1), 30, 30)
    cv.drawRRect(card, paint("#000000", int(90 * a_g), blur=16))
    cv.drawRRect(card, paint(FUNDO_CARTAO, int(245 * a_g)))
    cv.drawRRect(card, paint(AMARELO, int(255 * a_g), "stroke", 5))
    cv.drawCircle(CX_A, CA_Y0, 50, paint(FUNDO_CARTAO, int(255 * a_g)))
    cv.drawCircle(CX_A, CA_Y0, 50, paint(AMARELO, int(255 * a_g), "stroke", 5))
    cv.save(); cv.translate(CX_A, CA_Y0 + 2); cv.scale(0.8, 0.8)
    triangulo_atencao(cv, 0, 0, a_g)
    cv.restore()
    for i, (s, chave) in enumerate(zip(ALERTAS, ("duro", "vermelho", "cresce", "dor"))):
        k = prog(t, T[chave] - 0.08, T[chave] + 0.25)
        if k <= 0:
            continue
        a = a_g * k
        y = 650 + i * 96
        xi = 176 + 40 * (1 - e_out(k))
        if i == 0:
            pedra(cv, xi, y - 16, a, prog(t, T["duro"] + 0.1, T["duro"] + 0.3))
        elif i == 1:
            ponto_laranja(cv, xi, y - 16, a, t)
        elif i == 2:
            setas_sobe(cv, xi, y - 16, a, t)
        else:
            lua(cv, xi, y - 16, a)
        texto(cv, s, 240 + 40 * (1 - e_out(k)), y, F_BLACK, 46, LARANJA if i == 1 else "#FFFFFF",
              int(255 * a), centro=False)
    k = prog(t, T["avaliacao"] - 0.05, T["avaliacao"] + 0.25)
    if k > 0:
        a = a_g * k
        cv.drawLine(230, 1000, 850, 1000, paint(AMARELO, int(120 * a), "stroke", 2.5))
        esc = lerp(1.25, 1.0, e_out(clamp((t - T["avaliacao"]) / 0.2)))
        cv.save(); cv.translate(CX_A, 1074); cv.scale(esc, esc)
        texto(cv, T_AVAL, 0, 0, F_BLACK, 58, AMARELO, int(255 * a))
        cv.restore()
    cv.restore()


# ------------------------------------------------------------------ rótulos da abertura e do balão
def rotulos(cv, t, T, p):
    cx, cy = na_tela(p, *P_CISTO)
    a = prog(t, T["macio"], T["macio"] + 0.25) * (1 - prog(t, T["cisto"] - 0.45, T["cisto"] - 0.15))
    etiqueta(cv, T_MACIO, cx - 64, cy + 14, "#FFFFFF", a, alinh="dir", ancora=(cx - 30 * p[2], cy), borda=OURO)
    # "atrás": anel tracejado na dobra do joelho
    k = prog(t, T["atras"] - 0.05, T["atras"] + 0.3) * (1 - prog(t, T["cisto"] - 0.45, T["cisto"] - 0.15))
    if k > 0:
        dx, dy = na_tela(p, *P_DOBRA)
        r = 82 * p[2] * lerp(1.3, 1.0, e_out(k))
        cv.drawCircle(dx, dy, r, _p(OURO, int(235 * k), "stroke", 5, traco=(16, 11), fase=-(t * 30) % 27))
    # balão: CISTO em cima; embaixo a bolsinha e o líquido
    sai = 1 - prog(t, T["costuma"] - 0.1, T["costuma"] + 0.15)
    chip(cv, T_CISTO, BX, 362, OURO, prog(t, T["cisto"] + 0.05, T["cisto"] + 0.3) * sai, tam=50)
    k = e_out(prog(t, T["bolsinha"] - 0.05, T["bolsinha"] + 0.3))
    chip(cv, T_BOLSA, 540, 1110 + 14 * (1 - k), LIQ_CL, clamp(k * 1.5) * sai, tam=40, borda=LIQ)
    k = e_out(prog(t, T["articulacao"] - 0.05, T["articulacao"] + 0.3))
    chip(cv, T_PARECIDO, 540, 1194 + 14 * (1 - k), "#FFFFFF", clamp(k * 1.5) * sai, tam=36, borda=LIQ)


def ilustrativo(cv, t, T):
    a = prog(t, 0.6, 1.1) * (1 - prog(t, T["manda"] - 0.45, T["manda"] - 0.1))
    a *= 1 - clamp(esc_balao(t, T) * 3)          # durante o balão o aviso fica logo abaixo da lente
    if a <= 0:
        return
    lw = larg_texto(T_ILUS, F_SEMI, 28)
    texto(cv, T_ILUS, 1036 - lw, 1182, F_SEMI, 28, AZUL, int(200 * a), centro=False, contorno=5)


def ilustrativo_balao(cv, t, T):
    """Durante o balão a faixa de baixo é dos rótulos: o aviso vai para logo abaixo da lente."""
    a = esc_balao(t, T)
    if a <= 0.05:
        return
    lw = larg_texto(T_ILUS, F_SEMI, 26)
    texto(cv, T_ILUS, BX - lw / 2, BY + BR + 46, F_SEMI, 26, AZUL, int(210 * clamp(a)), centro=False, contorno=5)


# ------------------------------------------------------------------ capa (gancho que cabe na largura)
MARGEM_CAPA = 60                     # px livres de cada lado (área segura das outras peças)


def capa(cv, t, t_sai, linha1, linha2):
    """A capa do cf_comum, com o corpo reduzido até a linha mais larga (já com o pulso de 2,5 % e o
    contorno) deixar MARGEM_CAPA de cada lado: "CAROÇO ATRÁS DO JOELHO" a 78 px encostava nas bordas."""
    sai = e_inout(prog(t, t_sai, t_sai + 0.5))
    if sai >= 1:
        return
    a = 1 - sai
    larg = max(larg_texto(linha1, F_BLACK, 78), larg_texto(linha2, F_BLACK, 78)) + 10
    tam = min(78.0, 78.0 * (W - 2 * MARGEM_CAPA) / (larg * 1.025))
    cv.drawRect(skia.Rect(0, 0, W, 360), paint(BG_OUT, 255, shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, 360)], [C(BG_OUT, int(235 * a)), C(BG_OUT, 0)])))
    pulso = 1 + 0.025 * math.sin(t * 5)
    cv.save(); cv.translate(CX, 205 - 60 * sai); cv.scale(pulso, pulso)
    texto(cv, linha1, 0, 0, F_BLACK, tam, "#FFFFFF", int(255 * a), contorno=10)
    texto(cv, linha2, 0, tam + 10, F_BLACK, tam, OURO, int(255 * a), contorno=10)
    cv.restore()


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    p = pose(t, T)
    ap = a_perna(t, T)
    tinta = prog(t, T["liquido"], T["liquido"] + 0.4) * (1 - prog(t, T["costuma"] - 0.05, T["costuma"] + 0.25))
    if ap > 0:
        x, yf, s = p
        cv.drawLine(40, yf + 2, 1040, yf + 2, paint("#FFFFFF", int(28 * ap), "stroke", 3))
        sx, sy = gelatina(t, T)
        perna(cv, p, tamanho(t, T), sx, sy, ap, tinta)
        cx, cy = na_tela(p, *P_CISTO)
        onda(cv, cx, cy, t, (T["caroco1"],), OURO, 30, 120, 1.0)
    ligacao(cv, t, T, p)
    balao(cv, t, T)
    rotulos(cv, t, T, p)
    ilustrativo_balao(cv, t, T)
    coluna(cv, t, T)
    calendario(cv, t, T)
    cartao_atencao(cv, t, T)
    ilustrativo(cv, t, T)

    capa(cv, t, T["cisto"] - 0.45, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["cisto"] + 0.05, T["cisto"] + 0.45) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som e prévias
def sons(T):
    ev = [(0.02, "whoosh", 0.35), (0.3, "pop", 0.45),
          (T["caroco1"], "pop", 0.6), (T["macio"] + 0.02, "click", 0.4), (T["macio"] + 0.2, "click", 0.3),
          (T["atras"], "ping", 0.5),
          (T["cisto"] - 0.15, "whoosh", 0.5), (T["cisto"] + 0.12, "pop", 0.6), (T["cisto"] + 0.15, "shimmer", 0.45),
          (T["bolsinha"], "pop", 0.45), (T["liquido"], "shimmer", 0.35),
          (T["articulacao"], "ping", 0.45),
          (T["costuma"] - 0.2, "whoosh", 0.5), (T["doer"], "tick", 0.45), (T["muitas"], "tick", 0.4),
          (T["some"], "whoosh", 0.3), (T["meses"], "pop", 0.5)]
    ev += [(T["meses"] + 0.38 * i, "tick", 0.25) for i in range(1, 5)]
    ev += [(T["isso"] - 0.05, "whoosh", 0.35), (T["maioria"], "tick", 0.4)]
    ev += [(T["acompanha"] + 0.05 + 0.28 * i, "click", 0.5) for i in range(3)]
    ev += [(T["operar"], "ding", 0.4),
           (T["caroco2"] + 0.05, "whoosh", 0.55), (T["caroco2"] + 0.3, "pop", 0.5),
           (T["duro"], "pop", 0.5), (T["vermelho"], "pop", 0.5), (T["cresce"], "pop", 0.5), (T["dor"], "pop", 0.5),
           (T["avaliacao"], "thump", 0.7), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["macio"] + 0.5, T["atras"] + 0.4, T["bolsinha"] + 0.5, T["articulacao"] + 0.8, T["costuma"] + 0.2,
            T["some"] + 0.5, T["meses"] + 0.3, T["anos"] + 0.7, T["operar"] + 0.3, T["caroco2"] + 0.2, T["vermelho"] + 0.5, T["noite"] + 0.4,
            T["avaliacao"] + 1.0, T["manda"] + 1.6]


# respiro antes da CTA: o cartão de atenção completo fica ~2,4 s na tela para ser lido.
render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=2.4)
