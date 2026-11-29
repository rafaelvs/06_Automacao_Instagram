# -*- coding: utf-8 -*-
"""COMO FUNCIONA — "Na criança dá para frear um lado?" (epifisiodese / crescimento guiado na
discrepância de membros).

Mesmo estilo das cenas aprovadas (osso marfim liso, cartilagem azul-clara da placa como em
cf_placa_crescimento, aço do fixador, brilhos, legenda karaokê, CTA com aviãozinho). Encenação:
  * duas pernas de criança vistas de frente, só os ossos (bacia, fêmur, tíbia, fíbula, pé em
    elipse); a do lado direito da tela é mais comprida, e a bacia fica inclinada. Uma linha de nível
    tracejada e uma cota SEM número mostram a diferença ("maior").
  * "frear": selo de pausa no joelho da perna maior; "cresce mais": rótulo LADO QUE CRESCE MAIS.
  * "placas"/"joelho": as quatro placas de crescimento perto do joelho (fim do fêmur, começo da
    tíbia) acendem e pulsam; as duas pernas crescem um pouco por igual (a diferença continua).
  * "trava": peças de aço pequenas (placa com dois parafusos, desenho simples e não sangrento)
    encaixam dos dois lados das duas placas da perna maior; a cartilagem dela fica cinza, parada.
    "hora certa": relogiozinho ao lado do subtítulo.
  * "outro … alcança": calendário virando folhas; só a perna livre cresce, em passinhos (as placas
    dela piscam douradas a cada passo), até a bacia ficar reta; a linha de nível vira dourada.
  * "segredo/tempo": as pernas recuam para a esquerda; coluna da direita com relógio girando,
    "idade": mão esquemática (ossinhos) + IDADE ÓSSEA; "falta crescer": barra SEM número, com o
    trecho que falta pulsando.
  * "medição … anos": linha do tempo com marcos que acendem um a um; a cada marco uma régua dourada
    varre as duas bacias (a medição que se repete).
  * Nada de número de centímetros, de exame simulado (sem fundo preto, filme ou osso translúcido),
    de sangue ou de promessa de resultado.
Cena PRESA ao roteiro pelas palavras-âncora (roteiro sem elas = KeyError, não vídeo torto).
Todo texto desenhado está em ep["tela"] (o render recusa o vídeo se não estiver).
"""
import math

import skia

from .cf_alongamento import (ACO, ACO_ESC, ACO_HL, F_BLACK, F_SEMI, NOVO_G, OSSO_B, OSSO_C, OSSO_L, OURO, C,
                             brilhos, clamp, e_back, e_inout, e_out, fundo, larg_texto, lerp, paint, prog, texto)
from .cf_comum import capa, fazer_render, interface, selo_como_funciona
from .cf_fratura_cola import calendario

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "maior": ("maior", 1, False), "frear": ("frear", 1, False), "cresce1": ("cresce", 1, False),
    "osso": ("osso", 1, False), "placas": ("placas", 1, False), "joelho": ("joelho", 1, False),
    "cirurgia": ("cirurgia", 1, False), "trava": ("trava", 1, False), "comprido": ("comprido", 1, False),
    "hora": ("hora", 1, False), "outro": ("outro", 1, False), "crescendo": ("crescendo", 1, False),
    "alcanca": ("alcança", 1, False), "segredo": ("segredo", 1, False), "tempo": ("tempo", 1, False),
    "idade": ("idade", 1, False), "quanto": ("quanto", 1, False), "falta": ("falta", 1, False), "medicao": ("medição", 1, False),
    "anos": ("anos", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"frear", "placas", "crescimento", "joelho", "trava", "placa", "hora", "certa", "alcança",
            "segredo", "tempo", "idade", "óssea", "medição", "anos"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
T_MAIS = "LADO QUE CRESCE MAIS"
T_PLACAS, T_JOELHO = "PLACAS DE CRESCIMENTO", "PERTO DO JOELHO"
T_CIRURGIA, T_TRAVA, T_HORA = "CIRURGIA PEQUENA", "TRAVA A PLACA", "NA HORA CERTA"
T_ALCANCA = "O OUTRO LADO ALCANÇA"
T_SEGREDO, T_IDADE, T_FALTA = "O SEGREDO É O TEMPO", "IDADE ÓSSEA", "QUANTO FALTA CRESCER"
T_MEDICAO = "MEDIÇÃO AO LONGO DOS ANOS"
T_ILUS = "desenho ilustrativo"

# ------------------------------------------------------------------ paleta própria
FUNDO_CARTAO = "#0B1824"
AZUL = "#9CC9FF"
CART, CART_ESC = "#8ECFEE", "#4F93BA"
TRAVADA = "#8A97A3"                         # cartilagem travada: cinza, parada

# ------------------------------------------------------------------ geometria
Y_CHAO = 1190
XL, XR = 330, 650                           # perna da esquerda (mais curta) e da direita (mais comprida)
XM = (XL + XR) / 2
L_CURTA, L_LONGA = 690, 780                 # comprimento esquemático (quadril -> tornozelo), sem unidade
CRESCE_JUNTO = 30                           # o que as duas crescem juntas na frase das placas
N_PASSOS = 6                                # passinhos da perna livre até alcançar (NÃO vão para a tela)
X_COL = 835                                 # centro da coluna da direita (frases 4 a 6)


def _p(cor, a=255, estilo="fill", w=0, blur=0, traco=None):
    p = paint(cor, a, estilo, w, blur)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    if traco:
        p.setPathEffect(skia.DashPathEffect.Make(list(traco), 0.0))
    return p


# ------------------------------------------------------------------ ossos (vista de frente)
def _pt(x, m, u, y):
    return x + m * u, y


def femur_path(x, y0, y1, m):
    """Fêmur esquemático: cabeça voltada para o meio (m = sentido medial: +1 ou -1)."""
    P = lambda u, y: _pt(x, m, u, y)  # noqa: E731
    p = skia.Path()
    p.moveTo(*P(-26, y0 + 24))
    p.lineTo(*P(-22, y1 - 120))
    p.cubicTo(*P(-24, y1 - 70), *P(-58, y1 - 56), *P(-56, y1 - 16))
    p.cubicTo(*P(-55, y1 + 6), *P(-14, y1 + 8), *P(-4, y1 - 10))
    p.cubicTo(*P(2, y1 - 18), *P(8, y1 - 18), *P(12, y1 - 10))
    p.cubicTo(*P(22, y1 + 8), *P(60, y1 + 6), *P(58, y1 - 16))
    p.cubicTo(*P(58, y1 - 56), *P(24, y1 - 70), *P(22, y1 - 120))
    p.lineTo(*P(24, y0 + 64))
    p.lineTo(*P(4, y0 + 22))
    p.close()
    colo = skia.Path()
    colo.moveTo(*P(-8, y0 + 44)); colo.lineTo(*P(32, y0 + 10)); colo.lineTo(*P(52, y0 + 38)); colo.lineTo(*P(22, y0 + 84))
    colo.close()
    cab = skia.Path(); cab.addCircle(*P(44, y0 + 24), 28)
    troc = skia.Path(); troc.addCircle(*P(-24, y0 + 32), 19)
    for q in (colo, cab, troc):
        p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
    return p


def tibia_path(x, y0, y1, m):
    P = lambda u, y: _pt(x, m, u, y)  # noqa: E731
    p = skia.Path()
    p.moveTo(*P(-54, y0 + 8))
    p.cubicTo(*P(-30, y0 - 2), *P(30, y0 - 2), *P(54, y0 + 8))
    p.cubicTo(*P(58, y0 + 30), *P(48, y0 + 52), *P(22, y0 + 100))
    p.lineTo(*P(19, y1 - 80))
    p.cubicTo(*P(22, y1 - 50), *P(38, y1 - 30), *P(36, y1 - 8))
    p.cubicTo(*P(36, y1 + 14), *P(26, y1 + 18), *P(18, y1 + 4))
    p.lineTo(*P(-24, y1 + 2))
    p.cubicTo(*P(-30, y1 - 10), *P(-26, y1 - 40), *P(-20, y1 - 80))
    p.lineTo(*P(-20, y0 + 100))
    p.cubicTo(*P(-46, y0 + 52), *P(-58, y0 + 30), *P(-54, y0 + 8))
    p.close()
    return p


def fibula_path(x, y0, y1, m):
    P = lambda u, y: _pt(x, m, u, y)  # noqa: E731
    p = skia.Path()
    p.moveTo(*P(-44, y0 + 36))
    p.cubicTo(*P(-50, y0 + 120), *P(-42, y1 - 140), *P(-38, y1 + 4))
    return p


def geo(L):
    """-> dict com as alturas de cada peça de uma perna de comprimento L (pé no chão)."""
    yb = Y_CHAO - 6
    quadril = yb - L
    f0, f1 = quadril - 24, quadril + 0.53 * L
    t0 = f1 + 16
    return dict(quadril=quadril, f0=f0, f1=f1, t0=t0, t1=yb, fise_f=f1 - 40, fise_t=t0 + 28)


def peca(cv, pth, x):
    sh = skia.GradientShader.MakeLinear([skia.Point(x - 70, 0), skia.Point(x + 70, 0)],
                                        [C(OSSO_B), C(OSSO_C), C(OSSO_C), C(OSSO_B)], [0.0, 0.42, 0.58, 1.0])
    cv.drawPath(pth, paint("#000000", 70, blur=12))
    cv.drawPath(pth, paint(OSSO_C, shader=sh))
    cv.drawPath(pth, _p(OSSO_L, 150, "stroke", 2.5))


def fise(cv, pth, x, y, cor, brilho, pulso):
    """Faixa da placa de crescimento (recortada pelo contorno do osso)."""
    cv.save(); cv.clipPath(pth, skia.ClipOp.kIntersect, True)
    cv.drawRect(skia.Rect(x - 80, y - 6, x + 80, y + 6), paint(cor))
    cv.drawLine(x - 80, y - 6, x + 80, y - 6, paint(CART_ESC, 200, "stroke", 2))
    cv.drawLine(x - 80, y + 6, x + 80, y + 6, paint(CART_ESC, 200, "stroke", 2))
    if pulso > 0:
        cv.drawRect(skia.Rect(x - 80, y - 6, x + 80, y + 6), paint(OURO, int(200 * pulso)))
    cv.restore()
    if brilho > 0:
        cv.drawRect(skia.Rect(x - 74, y - 14, x + 74, y + 14), paint(NOVO_G, int(130 * brilho), blur=14))


def trava(cv, x, y, lado, k):
    """Peça de aço pequena (placa com 2 parafusos) cruzando a placa de crescimento, por fora do osso."""
    if k <= 0:
        return
    a = clamp(k * 3); esc = lerp(0.3, 1.0, e_back(clamp(k)))
    cv.save(); cv.translate(x + lado * 62, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-9, -30, 9, 30), 9, 9)
    cv.drawRRect(rr, paint("#000000", int(90 * a), blur=5))
    cv.drawRRect(rr, paint(ACO, int(255 * a)))
    cv.drawRRect(rr, _p(ACO_ESC, int(255 * a), "stroke", 2.5))
    for yy in (-17, 17):
        cv.drawLine(0, yy, -lado * 26, yy, paint(ACO_ESC, int(230 * a), "stroke", 5))      # parafuso entrando
        cv.drawCircle(0, yy, 7, paint(ACO_HL, int(255 * a)))
        cv.drawCircle(0, yy, 7, _p(ACO_ESC, int(255 * a), "stroke", 2))
        cv.drawLine(-3.5, yy, 3.5, yy, paint(ACO_ESC, int(255 * a), "stroke", 2))
    cv.restore()


def perna(cv, x, L, m, est, t):
    g = geo(L)
    fem = femur_path(x, g["f0"], g["f1"], m)
    tib = tibia_path(x, g["t0"], g["t1"], m)
    # pé (elipse) e fíbula atrás da tíbia
    cv.drawOval(skia.Rect(x - 52 + m * 6, Y_CHAO - 10, x + 52 + m * 6, Y_CHAO + 14), paint(OSSO_B, 235))
    cv.drawOval(skia.Rect(x - 52 + m * 6, Y_CHAO - 10, x + 52 + m * 6, Y_CHAO + 14), _p(OSSO_L, 150, "stroke", 2.5))
    fib = fibula_path(x, g["t0"], g["t1"], m)
    cv.drawPath(fib, _p(OSSO_L, 200, "stroke", 17))
    cv.drawPath(fib, _p(OSSO_B, 255, "stroke", 12))
    peca(cv, fem, x)
    peca(cv, tib, x)
    cor = est.get("cor_fise", CART)
    for pth, y in ((fem, g["fise_f"]), (tib, g["fise_t"])):
        fise(cv, pth, x, y, cor, est.get("brilho", 0.0), est.get("pulso", 0.0))
    k = est.get("trava", 0.0)
    if k > 0:
        for i, y in enumerate((g["fise_f"], g["fise_t"])):
            for j, lado in enumerate((-1, 1)):
                trava(cv, x, y, lado, clamp(k * 4 - (2 * i + j) * 0.5))
    return g


# ------------------------------------------------------------------ peças de tela
def titulo(cv, s, sub, a, t0, t, icone=None):
    if a <= 0:
        return
    dy = -16 * (1 - e_out(clamp((t - t0) / 0.35)))
    texto(cv, s, 540, 318 + dy, F_BLACK, 52, "#FFFFFF", int(255 * a), contorno=9)
    if sub:
        sa, ss, t1 = sub
        if sa > 0:
            lw = larg_texto(ss, F_BLACK, 38)
            texto(cv, ss, 540 + (26 if icone else 0), 370, F_BLACK, 38, OURO, int(255 * a * sa), contorno=7)
            if icone:
                relogio(cv, 540 - lw / 2 - 18, 357, 22, a * sa, t, t1, giro=1.0)


def relogio(cv, x, y, r, a, t, t0, giro=4.0):
    """Relógio de ponteiros girando (sem números)."""
    if a <= 0:
        return
    cv.drawCircle(x, y, r + 6, paint(NOVO_G, int(70 * a), blur=10))
    cv.drawCircle(x, y, r, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawCircle(x, y, r, paint(OURO, int(255 * a), "stroke", max(3, r * 0.09)))
    for i in range(12):
        ang = i * math.pi / 6
        r0 = r * (0.78 if i % 3 else 0.68)
        cv.drawLine(x + r0 * math.cos(ang), y + r0 * math.sin(ang), x + r * 0.88 * math.cos(ang),
                    y + r * 0.88 * math.sin(ang), paint("#FFFFFF", int(200 * a), "stroke", max(1.5, r * 0.04)))
    k = max(0.0, t - t0)
    am = -math.pi / 2 + k * giro * 2 * math.pi
    ah = -math.pi / 2 + k * giro * 2 * math.pi / 12 + 1.2
    cv.drawLine(x, y, x + r * 0.72 * math.cos(am), y + r * 0.72 * math.sin(am), paint("#FFFFFF", int(255 * a), "stroke", max(2.5, r * 0.07)))
    cv.drawLine(x, y, x + r * 0.48 * math.cos(ah), y + r * 0.48 * math.sin(ah), paint(OURO, int(255 * a), "stroke", max(3, r * 0.10)))
    cv.drawCircle(x, y, max(3, r * 0.08), paint(OURO, int(255 * a)))


def selo_pausa(cv, x, y, k, a):
    """Selo dourado de pausa (o 'freio'), sem texto."""
    if a <= 0 or k <= 0:
        return
    esc = lerp(0.4, 1.0, e_back(clamp(k / 0.4))) * (1 + 0.05 * math.sin(k * 7))
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawCircle(0, 0, 46, paint(NOVO_G, int(110 * a), blur=16))
    cv.drawCircle(0, 0, 38, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawCircle(0, 0, 38, paint(OURO, int(255 * a), "stroke", 5))
    for dx in (-10, 10):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(dx - 5, -16, dx + 5, 16), 3, 3), paint(OURO, int(255 * a)))
    cv.restore()


def etiqueta(cv, s, x, y, ancora, cor, a, tam=34):
    if a <= 0:
        return
    x += 26 * (1 - e_out(a))
    lw = larg_texto(s, F_BLACK, tam)
    xa, ya = ancora
    cv.drawLine(xa, ya, x, y, paint(cor, int(200 * a), "stroke", 2.5))
    cv.drawCircle(xa, ya, 6, paint(cor, int(255 * a)))
    rr = skia.RRect.MakeRectXY(skia.Rect(x - lw / 2 - 18, y - tam - 2, x + lw / 2 + 18, y + tam * 0.4), 14, 14)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(225 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 2.5))
    texto(cv, s, x, y, F_BLACK, tam, cor, int(255 * a))


def mao(cv, x, y, a, t):
    """Mão esquemática (ossinhos arredondados) num cartão: lembra a idade óssea, sem simular exame."""
    if a <= 0:
        return
    rr = skia.RRect.MakeRectXY(skia.Rect(x - 92, y - 118, x + 92, y + 86), 22, 22)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(225 * a)))
    cv.drawRRect(rr, paint(AZUL, int(220 * a), "stroke", 3))
    osso = paint(OSSO_C, int(255 * a), "stroke", 11)
    for i in range(5):                                        # carpo: bolinhas
        cv.drawCircle(x - 32 + i * 16, y + 48 + (i % 2) * 10, 8, paint(OSSO_C, int(255 * a)))
    for i, (dx, comp) in enumerate(((-30, 1.0), (-10, 1.12), (10, 1.06), (30, 0.9))):
        xb, yb = x + dx * 0.9, y + 30
        xt, yt = x + dx * 1.15, y - 18
        cv.drawLine(xb, yb, xt, yt, osso)                     # metacarpo
        yy = yt - 10
        for s in (24, 18, 13):                                 # falanges
            s *= comp
            cv.drawLine(xt + dx * 0.05, yy, xt + dx * 0.08, yy - s, osso)
            yy -= s + 9
    cv.drawLine(x - 46, y + 36, x - 64, y + 4, osso)            # polegar
    cv.drawLine(x - 70, y - 6, x - 80, y - 28, osso)
    cv.drawLine(x - 84, y - 38, x - 88, y - 54, osso)
    k = (t * 0.8) % 1.0                                         # pontos de crescimento piscando (azuis)
    for dx in (-30, -10, 10, 30):
        cv.drawCircle(x + dx * 1.15, y - 23, 4.5, paint(AZUL, int(255 * a * (0.5 + 0.5 * math.sin(t * 5 + dx)))))
    del k


def barra_falta(cv, x, y, a, t, k):
    """Barra SEM número: a parte já crescida em marfim e o trecho que falta pulsando em dourado."""
    if a <= 0:
        return
    w, h = 340, 30
    tam = 30
    lw = larg_texto(T_FALTA, F_BLACK, tam)
    if lw > 400:
        tam = tam * 400 / lw
    texto(cv, T_FALTA, x, y - 26, F_BLACK, tam, "#FFFFFF", int(255 * a), contorno=6)
    x0 = x - w / 2; frac = 0.68
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y, x0 + w, y + h), 15, 15), paint("#FFFFFF", int(40 * a)))
    xf = x0 + w * frac * e_out(clamp(k))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y, xf, y + h), 15, 15), paint(OSSO_C, int(240 * a)))
    if k >= 0.9:
        pul = 0.5 + 0.5 * math.sin(t * 6)
        r = skia.RRect.MakeRectXY(skia.Rect(xf + 4, y, x0 + w, y + h), 15, 15)
        cv.drawRRect(r, paint(NOVO_G, int(90 * a * pul), blur=10))
        cv.drawRRect(r, _p(OURO, int(255 * a), "stroke", 4, traco=(12, 8)))


def linha_tempo(cv, x0, x1, y, a, t, marcos):
    """Linha do tempo com marcos (sem números); cada marco acende com uma reguinha."""
    if a <= 0:
        return
    cv.drawLine(x0, y, x1, y, paint("#FFFFFF", int(60 * a), "stroke", 8))
    n = len(marcos)
    for i, tm in enumerate(marcos):
        xx = lerp(x0, x1, i / (n - 1))
        k = t - tm
        aceso = clamp(k / 0.2)
        if i > 0 and k > -0.4:
            xa = lerp(x0, x1, (i - 1) / (n - 1))
            cv.drawLine(xa, y, lerp(xa, xx, clamp((k + 0.4) / 0.4)), y, paint(OURO, int(255 * a), "stroke", 8))
        cv.drawCircle(xx, y, 14, paint(FUNDO_CARTAO, int(240 * a)))
        cv.drawCircle(xx, y, 14, paint(OURO if aceso > 0 else "#7F95AD", int(255 * a), "stroke", 4))
        if aceso > 0:
            esc = lerp(1.6, 1.0, e_out(aceso))
            cv.drawCircle(xx, y, 8 * esc, paint(OURO, int(255 * a * aceso)))
            # reguinha acima do marco
            cv.save(); cv.translate(xx, y - 58); cv.scale(esc, esc)
            r = skia.RRect.MakeRectXY(skia.Rect(-9, -30, 9, 30), 4, 4)
            cv.drawRRect(r, paint(OURO, int(235 * a * aceso)))
            for j in range(5):
                cv.drawLine(-9, -22 + j * 11, -1 if j % 2 else 2, -22 + j * 11, paint("#6B4A10", int(255 * a * aceso), "stroke", 2.5))
            cv.restore()


def cota(cv, x, ya, yb, a, t):
    """Cota dourada entre as duas alturas (SEM número)."""
    if a <= 0 or abs(yb - ya) < 4:
        return
    cv.drawLine(x, ya, x, yb, paint(NOVO_G, int(100 * a * (0.7 + 0.3 * math.sin(t * 5))), "stroke", 16, blur=8))
    cv.drawLine(x, ya, x, yb, paint(OURO, int(255 * a), "stroke", 5))
    for yy in (ya, yb):
        cv.drawLine(x - 16, yy, x + 16, yy, paint(OURO, int(255 * a), "stroke", 5))


# ------------------------------------------------------------------ estado
def t_passo(T, i):
    t0, t1 = T["crescendo"] - 0.1, T["alcanca"] + 0.05
    return lerp(t0, t1, i / N_PASSOS)


def comprimentos(t, T):
    junto = CRESCE_JUNTO * e_inout(prog(t, T["osso"], T["joelho"] + 0.4))
    k = 0.0
    for i in range(N_PASSOS):
        k += e_inout(prog(t, t_passo(T, i), t_passo(T, i) + 0.28))
    livre = (L_LONGA - L_CURTA) * k / N_PASSOS
    return L_CURTA + junto + livre, L_LONGA + junto


def grupo(t, T):
    """-> (dx, escala) do conjunto das pernas (recua para a esquerda na frase do tempo)."""
    g = e_inout(prog(t, T["segredo"] - 0.15, T["segredo"] + 0.6))
    return lerp(0, -150, g), lerp(0.88, 0.76, g)


def na_tela(t, T, x, y):
    dx, s = grupo(t, T)
    return XM + dx + (x - XM) * s, Y_CHAO + (y - Y_CHAO) * s


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    t_cta = T["manda"] - 0.15
    Lc, Ll = comprimentos(t, T)
    gc, gl = geo(Lc), geo(Ll)
    ent = e_back(prog(t, 0.0, 0.6))

    # pulsos das placas
    acende = prog(t, T["placas"] - 0.05, T["placas"] + 0.2) * (1 - prog(t, T["trava"] + 1.2, T["trava"] + 1.8))
    pul_placas = 0.5 + 0.5 * math.sin(t * 6)
    pul_passo = max([max(0.0, 1 - abs(t - (t_passo(T, i) + 0.12)) / 0.16) for i in range(N_PASSOS)])
    k_trava = prog(t, T["trava"] - 0.05, T["trava"] + 0.7)
    cinza = prog(t, T["trava"] + 0.6, T["comprido"] + 0.3)

    dx, s = grupo(t, T)
    a_apaga = 1 - 0.7 * prog(t, t_cta, t_cta + 0.35)
    cv.saveLayerAlpha(None, int(255 * a_apaga)) if a_apaga < 1 else cv.save()
    cv.translate(XM + dx, Y_CHAO); cv.scale(s * lerp(0.92, 1.0, ent), s * lerp(0.92, 1.0, ent)); cv.translate(-XM, -Y_CHAO)

    # chão
    cv.drawLine(XL - 140, Y_CHAO + 18, XR + 140, Y_CHAO + 18, paint("#FFFFFF", 55, "stroke", 3))
    # bacia (barra que liga os dois quadris: inclinada enquanto as pernas são diferentes)
    yqc, yql = gc["quadril"], gl["quadril"]
    bac = skia.Path(); bac.moveTo(XL - 66, yqc - 6); bac.lineTo(XR + 66, yql - 6)
    cv.drawPath(bac, _p("#000000", 70, "stroke", 54, blur=10))
    cv.drawPath(bac, _p(OSSO_L, 255, "stroke", 50))
    cv.drawPath(bac, _p(OSSO_B, 255, "stroke", 44))
    cv.drawPath(bac, _p(OSSO_C, 255, "stroke", 26))

    est_c = dict(brilho=acende * (0.6 + 0.4 * pul_placas) + pul_passo * 0.8,
                 pulso=max(acende * 0.35 * pul_placas, pul_passo))
    est_l = dict(brilho=acende * (0.6 + 0.4 * pul_placas) * (1 - cinza),
                 pulso=acende * 0.35 * pul_placas * (1 - cinza),
                 trava=k_trava, cor_fise=CART if cinza <= 0 else _mistura(CART, TRAVADA, cinza))
    perna(cv, XL, Lc, +1, est_c, t)
    perna(cv, XR, Ll, -1, est_l, t)

    # círculo tracejado nos joelhos ("perto do joelho")
    a_j = prog(t, T["joelho"] - 0.05, T["joelho"] + 0.25) * (1 - prog(t, T["cirurgia"] - 0.1, T["cirurgia"] + 0.3))
    if a_j > 0:
        for x, g in ((XL, gc), (XR, gl)):
            yk = (g["f1"] + g["t0"]) / 2
            cv.drawCircle(x, yk, 92 * lerp(1.3, 1.0, e_out(a_j)), _p(OURO, int(255 * a_j), "stroke", 5, traco=(16, 10)))

    # linha de nível tracejada na altura do quadril mais alto + cota sem número
    a_niv = prog(t, T["maior"] - 0.05, T["maior"] + 0.3) * (1 - prog(t, T["segredo"] - 0.3, T["segredo"]))
    igual = prog(t, T["alcanca"] - 0.05, T["alcanca"] + 0.25)
    if a_niv > 0:
        cor = _mistura("#FFFFFF", OURO, igual)
        cv.drawLine(XL - 110, yql - 6, XR + 150, yql - 6, _p(cor, int(210 * a_niv), "stroke", 4, traco=(16, 10)))
        cota(cv, XR + 130, yql - 6, yqc - 6, a_niv * (1 - igual), t)
    brilhos(cv, XM, yql - 6, t, T["alcanca"] + 0.15, n=16, raio=260)
    cv.restore()

    # ---------------- tela (rótulos fora do conjunto)
    # "frear": selo de pausa no joelho da perna maior
    a_f = prog(t, T["frear"] - 0.05, T["frear"] + 0.2) * (1 - prog(t, T["osso"] - 0.3, T["osso"]))
    xk, yk = na_tela(t, T, XR, (gl["f1"] + gl["t0"]) / 2)
    selo_pausa(cv, xk + 110, yk, t - T["frear"], a_f)
    # LADO QUE CRESCE MAIS
    a_m = prog(t, T["cresce1"] - 0.05, T["cresce1"] + 0.25) * (1 - prog(t, T["osso"] - 0.3, T["osso"]))
    etiqueta(cv, T_MAIS, 800, 650, na_tela(t, T, XR + 20, gl["f0"] + 170), OURO, a_m, tam=30)

    # títulos (um por vez)
    def janela(a0, a1):
        return prog(t, a0 - 0.05, a0 + 0.2) * (1 - prog(t, a1 - 0.2, a1))
    titulo(cv, T_PLACAS, (prog(t, T["joelho"] - 0.05, T["joelho"] + 0.2), T_JOELHO, T["joelho"]),
           janela(T["placas"], T["cirurgia"]), T["placas"], t)
    titulo(cv, T_CIRURGIA, None, janela(T["cirurgia"], T["trava"]), T["cirurgia"], t)
    titulo(cv, T_TRAVA, (prog(t, T["hora"] - 0.05, T["hora"] + 0.2), T_HORA, T["hora"]),
           janela(T["trava"], T["outro"]), T["trava"], t, icone=True)
    titulo(cv, T_ALCANCA, None, janela(T["outro"], T["segredo"]), T["outro"], t)
    titulo(cv, T_SEGREDO, None, janela(T["segredo"], T["medicao"]), T["segredo"], t)
    titulo(cv, T_MEDICAO, None, janela(T["medicao"], t_cta), T["medicao"], t)

    # calendário virando folhas enquanto a perna livre cresce
    a_cal = prog(t, T["outro"] - 0.1, T["outro"] + 0.2) * (1 - prog(t, T["segredo"] - 0.3, T["segredo"]))
    calendario(cv, 868 + 20 * (1 - e_out(a_cal)), 520, t, T["outro"], a_cal)

    # coluna da direita: relógio, mão + IDADE ÓSSEA, barra do que falta crescer
    a_col = 1 - prog(t, T["medicao"] - 0.05, T["medicao"] + 0.25)
    a_rel = prog(t, T["tempo"] - 0.05, T["tempo"] + 0.25) * a_col
    relogio(cv, X_COL, 480, 62 * lerp(0.6, 1.0, e_back(clamp((t - T["tempo"]) / 0.4))), a_rel, t, T["tempo"], giro=1.2)
    a_id = prog(t, T["idade"] - 0.05, T["idade"] + 0.25) * a_col
    mao(cv, X_COL, 710, a_id, t)
    if a_id > 0:
        texto(cv, T_IDADE, X_COL, 850, F_BLACK, 40, AZUL, int(255 * a_id), contorno=7)
    a_fa = prog(t, T["quanto"] - 0.15, T["quanto"] + 0.15) * a_col
    barra_falta(cv, X_COL, 960, a_fa, t, prog(t, T["quanto"] - 0.1, T["falta"] + 0.3))

    # medição ao longo dos anos: marcos acendendo + régua varrendo os quadris
    marcos = [lerp(T["medicao"] + 0.1, T["anos"] + 0.2, i / 3) for i in range(4)]
    a_tl = prog(t, T["medicao"] + 0.1, T["medicao"] + 0.4) * (1 - prog(t, t_cta - 0.3, t_cta))
    linha_tempo(cv, 660, 1010, 900, a_tl, t, marcos)
    a_cal2 = a_tl
    calendario(cv, X_COL - 48, 620, t, T["medicao"], a_cal2)
    for tm in marcos:
        k = t - tm
        if 0 <= k < 0.6 and a_tl > 0:
            _, yq = na_tela(t, T, XR, gl["quadril"] - 6)
            x0, _ = na_tela(t, T, XL - 110, 0); x1, _ = na_tela(t, T, XR + 110, 0)
            xs = lerp(x0, x1, e_out(k / 0.6)); al = 1 - k / 0.6
            cv.drawLine(x0, yq, xs, yq, paint(OURO, int(230 * al * a_tl), "stroke", 5))
            cv.drawCircle(xs, yq, 9, paint(NOVO_G, int(200 * al * a_tl), blur=6))

    # aviso de ilustração (até a CTA)
    a_il = prog(t, T["frear"], T["frear"] + 0.4) * (1 - prog(t, t_cta - 0.3, t_cta))
    if a_il > 0:
        lw = larg_texto(T_ILUS, F_SEMI, 28)
        texto(cv, T_ILUS, 1036 - lw, 1236, F_SEMI, 28, AZUL, int(200 * a_il), centro=False, contorno=5)

    capa(cv, t, T["frear"] - 0.2, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["frear"] + 0.3, T["frear"] + 0.7) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


def _mistura(c0, c1, k):
    k = clamp(k)
    a = [int(c0.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(c1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(lerp(x, y, k)):02X}" for x, y in zip(a, b))


# ------------------------------------------------------------------ som e prévias
def sons(T):
    ev = [(0.05, "whoosh", 0.4), (T["maior"], "tick", 0.45), (T["frear"], "pop", 0.65),
          (T["cresce1"], "whoosh", 0.35), (T["placas"], "shimmer", 0.75), (T["joelho"], "ping", 0.5),
          (T["cirurgia"] - 0.05, "whoosh", 0.4)]
    ev += [(T["trava"] + 0.1 + 0.12 * i, "click", 0.7) for i in range(4)]
    ev += [(T["hora"], "tick", 0.5), (T["outro"] - 0.1, "whoosh", 0.4)]
    ev += [(t_passo(T, i) + 0.1, "click", 0.55) for i in range(N_PASSOS)]
    ev += [(T["alcanca"] + 0.15, "ding", 0.6), (T["alcanca"] + 0.2, "shimmer", 0.5),
           (T["segredo"] - 0.1, "whoosh", 0.45), (T["tempo"], "tick", 0.6), (T["idade"], "pop", 0.6),
           (T["quanto"], "shimmer", 0.45), (T["medicao"] - 0.05, "whoosh", 0.35)]
    ev += [(lerp(T["medicao"] + 0.1, T["anos"] + 0.2, i / 3), "ping", 0.45) for i in range(4)]
    ev += [(T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["maior"] + 0.3, T["cresce1"] + 0.3, T["joelho"] + 0.4, T["cirurgia"] + 0.3, T["trava"] + 0.9,
            T["hora"] + 0.4, T["crescendo"] + 0.3, T["alcanca"] + 0.4, T["idade"] + 0.4, T["falta"] + 0.5,
            T["anos"] + 0.3, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=2.0)
