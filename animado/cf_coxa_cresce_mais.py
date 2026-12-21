# -*- coding: utf-8 -*-
"""COMO FUNCIONA — "Quebrou a coxa: a perna cresce mais?" (hipercrescimento depois de fratura do fêmur
na criança).

Mesmo estilo e mesmas peças das cenas aprovadas: o par de pernas de criança só em osso (bacia, fêmur,
tíbia, fíbula, pé) e a faixa azul-clara da placa de crescimento do cf_frear_crescimento; traço de
fratura em zigue-zague que vira costura fina no marfim, rebobinar, "?" e chip do
cf_discrepancia_causas; cota SEM número (cf_placa_crescimento); legenda karaokê e CTA com aviãozinho
(cf_comum). O que cada palavra-âncora dispara:
  * capa (quadro 0): o par visto de frente; o fêmur da perna da direita da tela já tem um traço fino
    de fratura (só traço: sem fragmento, sem deslocamento, sem sangue) e um "?" dourado ao lado.
  * "quebra": o traço lampeja e a perna treme. "coxa": rótulo OSSO DA COXA apontando o fêmur.
  * "comprida": essa perna fica um pouco mais comprida; a bacia inclina, linha de nível tracejada e
    cota dourada SEM número. "Por quê": símbolo de rebobinar e as duas voltam a ficar iguais (a cena
    vai mostrar de onde vem).
  * "colar": brilho dourado (nunca vermelho) em volta do traço. "sangue": partículas douradas descem
    do quadril até a fratura por um fio de fluxo junto ao fêmur — MAIS SANGUE PARA A REGIÃO. O traço
    vai virando costura fina no próprio marfim (sem calo, sem check).
  * "sangue" (2ª): o fluxo continua até a placa de crescimento do fim do fêmur; "estimular": a faixa
    azul-clara acende e pulsa em dourado; "placa": PLACA DE CRESCIMENTO. A perna volta a crescer
    (escala esquemática, sem unidade) e a cota reaparece.
  * "primeiro … meio": linha do tempo SEM números; o trecho grosso dourado (o começo) enche junto
    com a maior parte do crescimento extra — PRIMEIRO ANO E MEIO; o resto vem fino e devagar.
  * "costuma … pequena": COSTUMA SER PEQUENA; a cota (sem número) pulsa, o fluxo apaga.
  * Alerta: "Por isso se mede": chip dourado MEDIR DE NOVO (destaque) e uma régua dourada varre as
    duas bacias, três vezes; "mesmo … colou": MESMO DEPOIS QUE O OSSO COLOU e a costura brilha.
  * "manda": cartão final (cf_comum).
Nenhum centímetro, nenhum exame simulado (sem fundo preto, filme ou osso translúcido), nenhuma promessa.
Cena PRESA ao roteiro pelas palavras-âncora (roteiro sem elas = KeyError, não vídeo torto).
Todo texto desenhado está em ep["tela"] (o render recusa o vídeo se não estiver).
"""
import math

import skia

from .cf_alongamento import (F_BLACK, F_SEMI, NOVO_G, OSSO_B, OSSO_C, OSSO_L, OURO, brilhos, clamp, e_back, e_inout,
                             e_out, fundo, larg_texto, lerp, lerpc, paint, prog, texto)
from .cf_comum import capa, fazer_render, interface, selo_como_funciona
from .cf_discrepancia_causas import _poli, chip, interrogacao, rebobina, tremor
from .cf_frear_crescimento import (AZUL, CART, Y_CHAO, cota, etiqueta, femur_path, fibula_path, fise, geo, peca,
                                   tibia_path, titulo)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "quebra": ("quebra", 1, False), "coxa": ("coxa", 1, False), "comprida": ("comprida", 1, False),
    "por1": ("por", 1, False), "colar": ("colar", 1, False), "sangue1": ("sangue", 1, False),
    "regiao": ("região", 1, False), "sangue2": ("sangue", 2, False), "estimular": ("estimular", 1, False),
    "placa": ("placa", 1, False), "maior": ("maior", 1, False), "primeiro": ("primeiro", 1, False),
    "meio": ("meio", 1, False), "costuma": ("costuma", 1, False), "pequena": ("pequena", 1, False),
    "por2": ("por", 2, False), "mede": ("mede", 1, False), "mesmo": ("mesmo", 1, False),
    "colou": ("colou", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"quebra", "coxa", "comprida", "sangue", "região", "placa", "crescimento", "primeiro", "ano",
            "meio", "pequena", "mede", "novo", "colou"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
T_COXA = "OSSO DA COXA"
T_SANGUE = "MAIS SANGUE PARA A REGIÃO"
T_PLACA = "PLACA DE CRESCIMENTO"
T_ANO = "PRIMEIRO ANO E MEIO"
T_PEQUENA = "COSTUMA SER PEQUENA"
T_MEDIR = "MEDIR DE NOVO"
T_COLOU = "MESMO DEPOIS QUE O OSSO COLOU"
T_ILUS = "desenho ilustrativo"

# ------------------------------------------------------------------ paleta própria
TRINCA = "#2B2118"
FLUXO, FLUXO_HL = "#F5C04A", "#FFE9A8"       # o "mais sangue": dourado, nunca vermelho

# ------------------------------------------------------------------ geometria
XL, XR = 330, 650             # perna sem fratura (esquerda da tela) e a da fratura (direita)
XM = (XL + XR) / 2
L0 = 670                      # comprimento esquemático (quadril -> tornozelo), sem unidade
EXTRA = 34                    # o "um pouco mais comprida" (esquemático, sem número na tela)
TL_X0, TL_X1, TL_Y = 150, 930, 418
TL_K = 0.42                   # fração da linha do tempo que é o trecho grosso (o começo)


def _p(cor, a=255, estilo="fill", w=0, blur=0, traco=None):
    p = paint(cor, a, estilo, w, blur)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    if traco:
        p.setPathEffect(skia.DashPathEffect.Make(list(traco), 0.0))
    return p


# ------------------------------------------------------------------ estado
def crescimento(t, T):
    """Fração do EXTRA na perna da fratura: prévia em "comprida", rebobina em "Por quê", e cresce de
    verdade de "placa" em diante (a maior parte até "meio", o resto devagar até "pequena")."""
    previa = e_inout(prog(t, T["comprida"] - 0.1, T["comprida"] + 0.5)) * (1 - e_inout(prog(t, T["por1"], T["por1"] + 0.5)))
    real = (0.75 * e_inout(prog(t, T["placa"] + 0.1, T["meio"] + 0.2))
            + 0.25 * e_inout(prog(t, T["meio"] + 0.2, T["pequena"] + 0.2)))
    return max(previa, real)


def y_fratura(g):
    return g["f0"] + 0.5 * (g["f1"] - g["f0"])


def costura(t, T):
    return e_inout(prog(t, T["colar"] + 0.3, T["maior"]))


# ------------------------------------------------------------------ peças
def perna(cv, x, L, m, t, T, fratura=False):
    """Perna só em osso (peças do cf_frear_crescimento); na da fratura, o traço e a faixa que acende."""
    g = geo(L)
    fem = femur_path(x, g["f0"], g["f1"], m)
    tib = tibia_path(x, g["t0"], g["t1"], m)
    cv.drawOval(skia.Rect(x - 52 + m * 6, Y_CHAO - 10, x + 52 + m * 6, Y_CHAO + 14), paint(OSSO_B, 235))
    cv.drawOval(skia.Rect(x - 52 + m * 6, Y_CHAO - 10, x + 52 + m * 6, Y_CHAO + 14), _p(OSSO_L, 150, "stroke", 2.5))
    fib = fibula_path(x, g["t0"], g["t1"], m)
    cv.drawPath(fib, _p(OSSO_L, 200, "stroke", 17))
    cv.drawPath(fib, _p(OSSO_B, 255, "stroke", 12))
    yf = y_fratura(g)
    if fratura:                                   # halo dourado do "mais sangue" (atrás do osso)
        h = prog(t, T["colar"], T["colar"] + 0.4) * (1 - prog(t, T["pequena"], T["pequena"] + 0.8))
        if h > 0:
            pul = 0.75 + 0.25 * math.sin(t * 4.2)
            cv.drawOval(skia.Rect(x - 95, yf - 62, x + 95, yf + 62), paint(NOVO_G, int(150 * h * pul), blur=26))
    peca(cv, fem, x)
    peca(cv, tib, x)
    brilho = pulso = 0.0
    if fratura:
        on = prog(t, T["estimular"] - 0.05, T["estimular"] + 0.25) * (1 - prog(t, T["pequena"] + 0.2, T["pequena"] + 0.9))
        pul = 0.5 + 0.5 * math.sin(t * 6)
        brilho, pulso = on * (0.6 + 0.4 * pul), on * 0.45 * pul
    fise(cv, fem, x, g["fise_f"], CART, brilho, pulso)
    if fratura and brilho > 0:
        yp = g["fise_f"]
        cv.drawRect(skia.Rect(x - 90, yp - 18, x + 90, yp + 18), paint(NOVO_G, int(150 * brilho), blur=16))
        cv.save(); cv.clipPath(fem, skia.ClipOp.kIntersect, True)
        cv.drawRect(skia.Rect(x - 80, yp - 6, x + 80, yp + 6), paint(OURO, int(170 * brilho)))
        cv.restore()
        anel = prog(t, T["placa"] - 0.05, T["placa"] + 0.25) * (1 - prog(t, T["primeiro"] - 0.2, T["primeiro"] + 0.2))
        if anel > 0:
            cv.drawOval(skia.Rect(x - 92, yp - 46, x + 92, yp + 46),
                        _p(OURO, int(255 * anel), "stroke", 5, traco=(16, 10)))
    fise(cv, tib, x, g["fise_t"], CART, 0.0, 0.0)
    if fratura:
        cs = costura(t, T)
        amp = lerp(8, 2.5, cs)
        pts = [(x + lerp(-34, 34, k / 8), yf + (amp if k % 2 else -amp)) for k in range(9)]
        pth = _poli(pts, 1.0)
        flash = max(0.0, 1 - abs(t - (T["quebra"] + 0.1)) / 0.25)
        brilho_c = prog(t, T["colou"] - 0.05, T["colou"] + 0.2) * (1 - prog(t, T["colou"] + 0.9, T["colou"] + 1.5))
        cv.save(); cv.clipPath(fem, skia.ClipOp.kIntersect, True)
        if flash > 0:
            cv.drawPath(pth, _p("#FFFFFF", int(220 * flash), "stroke", 14, blur=6))
        if brilho_c > 0:
            cv.drawPath(pth, _p(NOVO_G, int(230 * brilho_c), "stroke", 14, blur=7))
        cv.drawPath(pth, _p(lerpc(TRINCA, OSSO_L, cs), int(255 * lerp(1.0, 0.85, cs)), "stroke", lerp(4.5, 3.0, cs)))
        cv.restore()
    return g, fem


def fluxo(cv, x, m, g, t, T):
    """Fio de fluxo junto ao fêmur com partículas douradas descendo: do quadril à fratura ("sangue")
    e, na 2ª vez, até a placa de crescimento do fim do fêmur."""
    a1 = prog(t, T["sangue1"] - 0.15, T["sangue1"] + 0.2)
    fim = 1 - prog(t, T["pequena"], T["pequena"] + 0.7)
    a1 *= fim
    if a1 <= 0:
        return
    xs = x + m * 40
    y0, yf, yp = g["quadril"] + 18, y_fratura(g), g["fise_f"]
    ext = e_inout(prog(t, T["sangue2"] - 0.1, T["sangue2"] + 0.5))       # o fio se estende até a placa
    y_fim = lerp(yf, yp, ext)
    p = skia.Path(); p.moveTo(xs, y0); p.cubicTo(xs + m * 8, lerp(y0, y_fim, 0.35), xs + m * 6, lerp(y0, y_fim, 0.7), x + m * 22, y_fim)
    cv.drawPath(p, _p(FLUXO, int(70 * a1), "stroke", 16, blur=8))
    cv.drawPath(p, _p(FLUXO, int(150 * a1), "stroke", 4, traco=(10, 10)))
    me = skia.PathMeasure(p, False)
    comp = me.getLength()
    n = 9
    for i in range(n):
        u = ((t - T["sangue1"]) * 0.7 + i / n) % 1.0
        pos = me.getPosTan(u * comp)
        if not pos:
            continue
        (px, py), _ = pos
        r = 7 + 2 * math.sin(t * 5 + i)
        cv.drawCircle(px, py, r + 7, paint(NOVO_G, int(120 * a1), blur=8))
        cv.drawCircle(px, py, r, paint(FLUXO_HL, int(255 * a1)))


def linha_tempo(cv, t, T, a):
    """Linha do tempo SEM números: o trecho grosso dourado (o começo) enche junto com a maior parte do
    crescimento extra; o resto vem fino e devagar."""
    if a <= 0:
        return
    xk = lerp(TL_X0, TL_X1, TL_K)
    cv.drawLine(TL_X0, TL_Y, TL_X1, TL_Y, paint("#FFFFFF", int(55 * a), "stroke", 8))
    k1 = e_inout(prog(t, T["primeiro"], T["meio"] + 0.25))
    k2 = e_inout(prog(t, T["meio"] + 0.25, T["pequena"] + 0.3))
    x1 = lerp(TL_X0, xk, k1)
    cv.drawLine(TL_X0, TL_Y, x1, TL_Y, paint(NOVO_G, int(120 * a), "stroke", 30, blur=10))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(TL_X0, TL_Y - 13, max(TL_X0 + 1, x1), TL_Y + 13), 13, 13),
                 paint(OURO, int(255 * a)))
    if k2 > 0:
        cv.drawLine(xk, TL_Y, lerp(xk, TL_X1, k2), TL_Y, paint(OURO, int(200 * a), "stroke", 5))
    cv.drawLine(xk, TL_Y - 26, xk, TL_Y + 26, paint("#FFFFFF", int(200 * a), "stroke", 3))
    cv.drawCircle(TL_X0, TL_Y, 14, paint(OURO, int(255 * a)))
    xm = lerp(TL_X0, xk, k1) if k2 <= 0 else lerp(xk, TL_X1, k2)
    cv.drawCircle(xm, TL_Y, 16, paint("#0B1824", int(240 * a)))
    cv.drawCircle(xm, TL_Y, 16, paint(OURO, int(255 * a), "stroke", 5))


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    t_cta = T["manda"] - 0.15
    Lc, Ll = L0, L0 + EXTRA * crescimento(t, T)
    gc, gl = geo(Lc), geo(Ll)
    ent = e_back(prog(t, 0.0, 0.6))
    dxr = tremor(t, ((T["quebra"] + 0.05, 7),))

    a_apaga = 1 - 0.7 * prog(t, t_cta, t_cta + 0.35)
    cv.saveLayerAlpha(None, int(255 * a_apaga)) if a_apaga < 1 else cv.save()
    s0 = 0.96 * lerp(0.94, 1.0, ent)
    cv.translate(XM, Y_CHAO); cv.scale(s0, s0); cv.translate(-XM, -Y_CHAO)

    cv.drawLine(XL - 140, Y_CHAO + 18, XR + 140, Y_CHAO + 18, paint("#FFFFFF", 55, "stroke", 3))
    yqc, yql = gc["quadril"], gl["quadril"]
    bac = skia.Path(); bac.moveTo(XL - 66, yqc - 6); bac.lineTo(XR + 66 + dxr, yql - 6)
    cv.drawPath(bac, _p("#000000", 70, "stroke", 54, blur=10))
    cv.drawPath(bac, _p(OSSO_L, 255, "stroke", 50))
    cv.drawPath(bac, _p(OSSO_B, 255, "stroke", 44))
    cv.drawPath(bac, _p(OSSO_C, 255, "stroke", 26))
    perna(cv, XL, Lc, +1, t, T)
    gl, _ = perna(cv, XR + dxr, Ll, -1, t, T, fratura=True)
    fluxo(cv, XR + dxr, -1, gl, t, T)

    # nível + cota SEM número (prévia em "comprida" e de novo enquanto cresce de verdade)
    dif = yqc - yql
    a_niv = clamp(dif / 8.0) * (1 - prog(t, t_cta - 0.3, t_cta))
    if a_niv > 0:
        pul = 1 + 0.5 * max(0.0, 1 - abs(t - (T["pequena"] + 0.3)) / 0.5)
        cv.drawLine(XL - 110, yql - 6, XR + 150, yql - 6, _p("#FFFFFF", int(190 * a_niv), "stroke", 4, traco=(16, 10)))
        cv.drawLine(XL - 110, yqc - 6, XL + 60, yqc - 6, _p("#FFFFFF", int(120 * a_niv), "stroke", 3, traco=(12, 10)))
        cota(cv, XR + 130, yql - 6, yqc - 6, a_niv * min(1.0, pul), t)
        if pul > 1.01:
            cv.drawCircle(XR + 130, (yql + yqc) / 2 - 6, 30 * pul, paint(NOVO_G, int(110 * (pul - 1) * 2), blur=12))

    # régua que varre as duas bacias ("se mede de novo"), três vezes
    marcos = [lerp(T["mede"], T["colou"] + 0.3, i / 2) for i in range(3)]
    for tm in marcos:
        k = t - tm
        if 0 <= k < 0.7 and t < t_cta:
            x0, x1 = XL - 120, XR + 120
            xs = lerp(x0, x1, e_out(k / 0.7)); al = 1 - k / 0.7
            for yy in (yqc - 6, yql - 6):
                cv.drawLine(x0, yy, xs, yy, paint(OURO, int(230 * al), "stroke", 5))
            cv.drawLine(xs, yql - 40, xs, yqc + 30, paint(OURO, int(255 * al), "stroke", 6))
            cv.drawCircle(xs, yql - 6, 10, paint(NOVO_G, int(220 * al), blur=6))
    yf = y_fratura(gl)
    yp = gl["fise_f"]
    cv.restore()

    # ---------------- tela (coordenadas da tela)
    def na_tela(x, y):
        return XM + (x - XM) * s0, Y_CHAO + (y - Y_CHAO) * s0

    brilhos(cv, *na_tela(XR, yf), t, T["regiao"] + 0.05, n=12, raio=120)
    brilhos(cv, *na_tela(XR, yp), t, T["placa"] + 0.05, n=14, raio=140)
    brilhos(cv, *na_tela(XR, yf), t, T["colou"] + 0.1, n=12, raio=120)

    interrogacao(cv, 885, 700, t, -1.0, T["colar"] - 0.3)
    a_coxa = prog(t, T["coxa"] - 0.05, T["coxa"] + 0.2) * (1 - prog(t, T["por1"] - 0.2, T["por1"] + 0.1))
    etiqueta(cv, T_COXA, 870, 860, na_tela(XR + 24, yf - 70), AZUL, a_coxa)
    rebobina(cv, 870, 1010, t, T["por1"])

    def janela(a0, a1):
        return prog(t, a0 - 0.05, a0 + 0.2) * (1 - prog(t, a1 - 0.2, a1))
    titulo(cv, T_SANGUE, None, janela(T["sangue1"], T["sangue2"] - 0.1), T["sangue1"], t)
    titulo(cv, T_PLACA, None, janela(T["placa"] - 0.1, T["primeiro"]), T["placa"], t)
    titulo(cv, T_ANO, None, janela(T["primeiro"], T["costuma"]), T["primeiro"], t)
    titulo(cv, T_PEQUENA, None, janela(T["costuma"], T["por2"] + 0.1), T["costuma"], t)
    a_tl = prog(t, T["primeiro"] - 0.1, T["primeiro"] + 0.2) * (1 - prog(t, T["por2"] - 0.1, T["por2"] + 0.2))
    linha_tempo(cv, t, T, a_tl)

    # alerta: MEDIR DE NOVO (destaque) + MESMO DEPOIS QUE O OSSO COLOU
    a_m = prog(t, T["por2"] + 0.05, T["por2"] + 0.3) * (1 - prog(t, t_cta - 0.25, t_cta))
    if a_m > 0:
        esc = lerp(0.6, 1.0, e_back(prog(t, T["por2"] + 0.05, T["por2"] + 0.45)))
        chip(cv, T_MEDIR, 540, 305, OURO, a_m, tam=58, esc=esc, brilho=0.6 + 0.4 * math.sin(t * 5))
        a_s = prog(t, T["mesmo"] - 0.05, T["mesmo"] + 0.25) * a_m
        if a_s > 0:
            texto(cv, T_COLOU, 540, 392 + 14 * (1 - e_out(a_s)), F_BLACK, 40, "#FFFFFF", int(255 * a_s), contorno=8)

    a_il = prog(t, T["quebra"], T["quebra"] + 0.4) * (1 - prog(t, t_cta - 0.3, t_cta))
    if a_il > 0:
        lw = larg_texto(T_ILUS, F_SEMI, 28)
        texto(cv, T_ILUS, 1036 - lw, 1668, F_SEMI, 28, AZUL, int(200 * a_il), centro=False, contorno=5)

    capa(cv, t, T["por1"] - 0.1, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["por1"] + 0.4, T["por1"] + 0.8) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som e prévias
def sons(T):
    ev = [(0.05, "whoosh", 0.4), (0.25, "pop", 0.5),
          (T["quebra"] + 0.05, "tick", 0.9), (T["quebra"] + 0.07, "thump", 0.7),
          (T["coxa"], "pop", 0.5), (T["comprida"], "whoosh", 0.4), (T["comprida"] + 0.45, "tick", 0.45),
          (T["por1"], "whoosh", 0.5), (T["colar"], "shimmer", 0.5),
          (T["sangue1"], "shimmer", 0.75), (T["regiao"] + 0.05, "ping", 0.45),
          (T["sangue2"], "shimmer", 0.6), (T["estimular"], "ping", 0.55), (T["placa"], "shimmer", 0.6)]
    n = max(2, int((T["meio"] - T["placa"]) / 0.3))
    ev += [(T["placa"] + 0.2 + 0.3 * i, "click", 0.5) for i in range(n)]
    ev += [(T["primeiro"], "whoosh", 0.35), (T["meio"] + 0.25, "ding", 0.5),
           (T["pequena"] + 0.3, "tick", 0.5), (T["por2"] + 0.05, "pop", 0.7)]
    ev += [(lerp(T["mede"], T["colou"] + 0.3, i / 2), "ping", 0.45) for i in range(3)]
    ev += [(T["colou"], "shimmer", 0.6), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["coxa"] + 0.4, T["comprida"] + 0.6, T["por1"] + 0.35, T["regiao"] + 0.3, T["placa"] + 0.5,
            T["meio"] + 0.4, T["pequena"] + 0.4, T["mede"] + 0.3, T["colou"] + 0.4, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=2.0)
