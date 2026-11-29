# -*- coding: utf-8 -*-
"""CÂMERA LENTA — "AGACHA DEVAGAR: / O JOELHO ENTRA?" (joelho que cai para dentro no agachamento do adolescente).

Mesma mecânica da série (cf_cameralenta_ponta_pes, cf_cameralenta_joelho_estala): um REPLAY de TV. O agachamento
passa em 1×, a fita VOLTA e o MESMO agachamento é revisto em CÂMERA LENTA (0,25×), que CONGELA no ponto que
importa. A câmera fica DE FRENTE (como diz a fala): adolescente de short e camiseta, recortado do peito para baixo
(sem rosto), tênis de treino, piso de quadra.
  * "Agachamento, de frente, em câmera lenta.": 1× (um agachamento inteiro) -> ◀◀ no "em" -> 0,25× no "câmera".
  * "REPARA no joelho": círculo dourado em volta dos dois joelhos. "ESCORREGA para dentro": na descida lenta, a
    linha do eixo (quadril -> joelho -> pé) se desenha em cada perna, com a reta de referência quadril -> pé
    tracejada em branco: o joelho sai da reta para DENTRO; no "dentro", setas para dentro e "JOELHO PARA DENTRO".
    No "DESCIDA" o quadro CONGELA no fundo (flash + tique).
  * "No adolescente que treina...": volta a 1× (os agachamentos seguem, o joelho entrando a cada descida); no
    "FORÇA" o carimbo "FORÇA E CONTROLE". Nada de osso por dentro: o "não osso" fica só na fala.
  * "QUADRIL e COXA FRACOS": 0,25× de novo até o fundo; acendem, em azul-claro apagado que tremeluz, a lateral do
    quadril (no "quadril") e a coxa (no "coxa") + "FRACOS"; no "CAIR" as setas para dentro pulsam; congela.
  * "FORTALECER com orientação costuma RESOLVER": os mesmos músculos viram OURO cheio + "FORTES"; o filme anda
    (sobe e desce de novo) e, a cada centímetro de subida, o joelho volta para a linha: no "resolver" congela no
    fundo com a linha quadril -> joelho -> pé RETA, em ouro (brilhos). É ilustração do movimento, não promessa.
  * "Mas se DÓI toda VEZ, INCHA ou TRAVA": corte de fita (chiado) -> fita 2 (piso de borracha), 0,25×. No "dói" a
    estrela de dor (forma do cf_pe_virado, em ÂMBAR: a série proíbe vermelho) no joelho da direita, que volta no "vez";
    no "incha" esse joelho fica mais cheio, na MESMA cor de pele, com contorno branco; no "trava" a descida PARA
    no meio (flash + cadeado desenhado ao lado do joelho). "DÓI? INCHA? TRAVA?" se escreve palavra por palavra.
  * "AÍ merece AVALIAÇÃO": a cena escurece, os 3 sinais viram ícones em fila, o estetoscópio entra no "merece"
    e "MERECE AVALIAÇÃO" na "avaliação". Seguram até a CTA, sem voltar ao agachamento.

Regras da série: selo CÂMERA LENTA só com a câmera lenta ligada (0,25× ou congelamento dentro dela); nada de ❚❚,
timecode ou dígitos (congelar = flash + tique + chip esmaecido); nenhum texto além do `tela`, do gancho e da
interface. O tempo do FILME (`Filme.tf`) é separado do tempo do vídeo; a narração nunca para.

Peças por IMPORT: fundo, paleta, texto (cf_alongamento); comprimir/alinhar/âncoras/legenda/interface (cf_comum);
efeitos de replay, painel (relógio, chips, setas), círculo à mão, estetoscópio, carimbo, brilhos, selo da série e
o mix com a trilha em duas partes (cf_cameralenta_joelho_estala); estrela de dor (forma copiada do cf_pe_virado, em âmbar).
"""
import math
import os

import skia

from . import som, voz as _voz
from .base import FPS, codificar, previas as _previas
from .cf_alongamento import (BG_OUT, CX, F_BLACK, OURO, clamp, e_back, e_inout, e_out, lerp, paint, prog, texto)
from .cf_comum import alinhar, ancoras, capa, comprimir, interface, montar_blocos
from .cf_cameralenta_joelho_estala import (AMBAR, CENA, FUNDO_CARTAO, HUD_X, HUD_Y, POP_C, POP_ESC, _alfa, _blit,
                                           _c, _chip_hud_c, _img, _setas, brilhos_sobem, cantoneiras, carimbo_ouro,
                                           chiado, chip_c, circulo_mao, congelar, corte_fita, estetoscopio,
                                           faixas_tracking, flash, fundo_cl, mixar_cl, monitor_fundo, rebobinar,
                                           relogio, selo_lenta, varredura)

AMBAR_DOR, AMBAR_DOR_CL = "#FFB547", "#FFE3B0"                  # a dor em ÂMBAR (a série proíbe vermelho)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "agachamento": ("agachamento", 1, False), "frente": ("frente", 1, False), "em": ("em", 1, False),
    "camera": ("câmera", 1, False), "lenta": ("lenta", 1, False), "repara": ("repara", 1, False),
    "joelho1": ("joelho", 1, False), "escorrega": ("escorrega", 1, False), "dentro1": ("dentro", 1, False),
    "descida": ("descida", 1, False), "no": ("no", 2, False), "treina": ("treina", 1, False),
    "comum": ("comum", 1, False), "forca": ("força", 1, False), "controle": ("controle", 1, False),
    "osso": ("osso", 1, False), "quadril": ("quadril", 1, False), "coxa": ("coxa", 1, False),
    "fracos": ("fracos", 1, False), "cair": ("cair", 1, False), "dentro2": ("dentro", 2, False),
    "fortalecer": ("fortalecer", 1, False), "com": ("com", 1, False), "orientacao": ("orientação", 1, False),
    "resolver": ("resolver", 1, False), "mas": ("mas", 1, False), "doi": ("dói", 1, False),
    "vez": ("vez", 1, False), "incha": ("incha", 1, False), "trava": ("trava", 1, False),
    "ai": ("aí", 1, False), "merece": ("merece", 1, False), "avaliacao": ("avaliação", 1, False),
    "manda": ("manda", 1, False),
}
DESTAQUE = {"agachamento", "frente", "joelho", "escorrega", "dentro", "descida", "comum", "força", "controle",
            "quadril", "coxa", "fracos", "cair", "fortalecer", "orientação", "resolver", "dói", "incha", "trava",
            "avaliação"}
RESPIRO_CTA = 1.6

T_ENTRA, T_FORCA, T_FRACOS, T_FORTES = "JOELHO PARA DENTRO", "FORÇA E CONTROLE", "FRACOS", "FORTES"
T_SINAIS = ("DÓI?", "INCHA?", "TRAVA?")
T_SINAIS_LINHA = "DÓI? INCHA? TRAVA?"
T_MERECE = "MERECE AVALIAÇÃO"

# ------------------------------------------------------------------ paleta (sem vermelho no corpo)
PELE, PELE_CL, PELE_ESC, PELE_LINHA = "#E9A987", "#F4C4A8", "#CF8A6B", "#A9664D"
CAMISA, CAMISA_CL, CAMISA_ESC = "#3E7CB1", "#5B97C9", "#2C5F8C"
SHORT, SHORT_CL, SHORT_ESC, SHORT_LINHA = "#22304F", "#33456D", "#18223A", "#0E1528"
FRISO = "#F2F5F8"
MEIA, TENIS, TENIS_ESC, SOLA, DETALHE = "#F4F6F8", "#FAFBFC", "#C9D3DD", "#9AA6B2", "#E5A23A"
FRACO = "#8FC3FF"                                                 # músculo "fraco": azul-claro apagado
QUADRA = ("#B98552", "#AE7A49", "#C38E5B")                       # fita 1: piso de quadra (madeira clara)
QUADRA_JUNTA, QUADRA_FAIXA = "#7A5130", "#F2F0EA"
BORR = ("#2D5C63", "#28545A")                                     # fita 2: piso de borracha de academia
BORR_JUNTA = "#173A3F"

# ------------------------------------------------------------------ o corpo (de frente, em px de tela)
Y_TOR = 1072                                                      # tornozelos
Y_SOLA = 1146                                                     # sola dos tênis (linha do chão)
X_TOR = 112                                                       # meia distância entre os tornozelos
X_QUAD = 88                                                       # meia distância entre os quadris
HY_EM_PE, HY_FUNDO = 560.0, 768.0                                 # altura do quadril (em pé / no fundo)
KY_EM_PE, KY_FUNDO = 826.0, 884.0                                 # altura do joelho
R_COXA, R_JOE, R_CAN, R_TORN = 64.0, 45.0, 44.0, 25.0
VALGO = 62.0                                                      # quanto cada joelho entra no fundo (px)

# ------------------------------------------------------------------ o filme
P_CICLO = 2.0                                                     # um agachamento: desce 0,9 s, fica 0,2 s, sobe 0,9 s
DESCE, FUNDO = 0.9, 0.2
V1, VL = 1.0, 0.25


def prof(tf):
    """Profundidade 0 (em pé) -> 1 (fundo) no tempo do filme."""
    u = tf % P_CICLO
    if u < DESCE:
        return e_inout(u / DESCE)
    if u < DESCE + FUNDO:
        return 1.0
    return 1 - e_inout((u - DESCE - FUNDO) / DESCE)


def fita(t, T):
    return 1 if t < T["mas"] else 2


TF_FITA2 = 10.0
TF_TRAVA = TF_FITA2 + 0.68                                       # a descida da fita 2 PARA antes do fundo


class Filme:
    """Liga o tempo do VÍDEO ao do FILME por trechos presos às palavras-âncora: play (1×), volta (◀◀),
    lenta (0,25×), congela (0×). Mesmo contrato do Filme do cf_cameralenta_joelho_estala (tipo, tf, seg,
    inicio_trecho), que o mix (`mixar_cl`) lê para tirar a batida na câmera lenta."""

    def __init__(self, T):
        s = []
        tf_em = T["em"]                                          # 1×: um agachamento inteiro desde o quadro 0
        s.append((0.0, T["em"], "play", 0.0, tf_em, None))
        s.append((T["em"], T["camera"], "volta", tf_em, 0.0, "inout"))
        s.append((T["camera"], T["descida"], "lenta", 0.0, DESCE, None))            # fundo NO "descida"
        s.append((T["descida"], T["no"], "congela", DESCE, DESCE, None))
        s.append((T["no"], T["quadril"], "play", DESCE, 3 * P_CICLO, None))          # 1×: termina em pé
        s.append((T["quadril"], T["cair"], "lenta", 3 * P_CICLO, 3 * P_CICLO + DESCE, None))
        s.append((T["cair"], T["com"], "congela", 3 * P_CICLO + DESCE, 3 * P_CICLO + DESCE, None))
        tf_r = 4 * P_CICLO + DESCE                                # sobe e desce de novo: fundo NO "resolver"
        s.append((T["com"], T["resolver"], "play", 3 * P_CICLO + DESCE, tf_r, None))
        s.append((T["resolver"], T["mas"], "congela", tf_r, tf_r, None))
        s.append((T["mas"], T["trava"], "lenta", TF_FITA2, TF_TRAVA, None))
        s.append((T["trava"], T["total"] + 2.0, "congela", TF_TRAVA, TF_TRAVA, None))
        self.segs = s
        self.T = T

    def seg(self, t):
        for x in self.segs:
            if x[0] <= t < x[1]:
                return x
        return self.segs[-1] if t >= self.segs[-1][0] else self.segs[0]

    def tf(self, t):
        t0, t1, tipo, a, b, ease = self.seg(t)
        k = prog(t, t0, t1)
        if ease == "inout":
            k = e_inout(k)
        return lerp(a, b, k)

    def tipo(self, t):
        return self.seg(t)[2]

    def inicio_trecho(self, t):
        i = self.segs.index(self.seg(t))
        while i > 0 and self.segs[i - 1][2] == self.segs[i][2] and self.segs[i - 1][1] == self.segs[i][0]:
            i -= 1
        return self.segs[i][0]


def lento_k(t, T):
    """0..1: quanto a câmera lenta está LIGADA (selo e âmbar): 'câmera' -> 'No', 'quadril' -> 'com' e
    'mas' -> 'aí'. Apaga antes de o filme voltar a 1×."""
    return max(prog(t, T["camera"], T["camera"] + 0.18) * (1 - prog(t, T["no"] - 0.2, T["no"] - 0.02)),
               prog(t, T["quadril"], T["quadril"] + 0.18) * (1 - prog(t, T["com"] - 0.2, T["com"] - 0.02)),
               prog(t, T["mas"] + 0.15, T["mas"] + 0.33) * (1 - prog(t, T["ai"] - 0.2, T["ai"] - 0.02)))


def valgo(t, T, F):
    """Quanto o joelho entra (0..1, multiplicado pela profundidade). Fita 1: entra até o 'com'; depois, na
    subida, volta à linha (fica 0 do topo em diante). Fita 2 (os sinais): joelho na linha."""
    if fita(t, T) == 2:
        return 0.0
    if t < T["com"]:
        return 1.0
    return 1 - e_inout(prog(F.tf(t), 3 * P_CICLO + DESCE, 4 * P_CICLO))


def incha_k(t, T):
    return e_out(prog(t, T["incha"], T["incha"] + 0.35)) if fita(t, T) == 2 else 0.0


def estrela_dor(cv, x, y, r, a):
    """A estrela de dor do cf_pe_virado (mesma forma), em ÂMBAR: nesta série o vermelho é proibido."""
    if a <= 0:
        return
    p = skia.Path(); n = 9
    for i in range(2 * n):
        ang = -math.pi / 2 + i * math.pi / n
        rr = (r if i % 4 == 0 else r * 0.84) if i % 2 == 0 else r * 0.46
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(ang), y + rr * math.sin(ang))
    p.close()
    cv.drawPath(p, paint(AMBAR_DOR, int(120 * a), blur=12))
    cv.drawPath(p, paint(AMBAR_DOR, int(255 * a)))
    cv.drawPath(p, paint(AMBAR_DOR_CL, int(220 * a), "stroke", 2.5))


# ------------------------------------------------------------------ pose
def pose(d, v):
    """-> {quadril, joelho, tornozelo} por lado (0 = esquerda da tela, 1 = direita) e a cintura."""
    hy = lerp(HY_EM_PE, HY_FUNDO, d)
    ky = lerp(KY_EM_PE, KY_FUNDO, d)
    out = []
    for sgn in (-1, 1):
        kx = 540 + sgn * (98 + 16 * d - VALGO * v * d ** 1.2)
        out.append(dict(q=(540 + sgn * X_QUAD, hy), j=(kx, ky), t=(540 + sgn * X_TOR, Y_TOR), sgn=sgn, d=d))
    return out, hy - 58


def _uniao(a, b):
    return skia.Op(a, b, skia.PathOp.kUnion_PathOp) or a


def tubo(x0, y0, r0, x1, y1, r1):
    """(cópia do cf_crianca_mancando)"""
    L = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    p = skia.Path()
    p.moveTo(x0 + nx * r0, y0 + ny * r0); p.lineTo(x1 + nx * r1, y1 + ny * r1)
    p.lineTo(x1 - nx * r1, y1 - ny * r1); p.lineTo(x0 - nx * r0, y0 - ny * r0); p.close()
    c0 = skia.Path(); c0.addCircle(x0, y0, r0)
    c1 = skia.Path(); c1.addCircle(x1, y1, r1)
    return _uniao(_uniao(p, c0), c1)


def canela(j, t, sgn):
    """Perna de frente: do joelho ao tornozelo, com a panturrilha abaulada para FORA."""
    (kx, ky), (ax, ay) = j, t
    L = math.hypot(ax - kx, ay - ky) or 1.0
    ux, uy = (ax - kx) / L, (ay - ky) / L
    nx, ny = -uy, ux                                             # normal (aponta para a esquerda da tela quando desce)
    fora = -sgn                                                  # a normal "de fora" de cada perna

    def P(a, b):
        return kx + ux * a + nx * b, ky + uy * a + ny * b
    bo, bi = R_CAN + 9, R_CAN + 2                                # panturrilha: mais cheia por fora
    p = skia.Path()
    p.moveTo(*P(0, fora * R_JOE))
    p.cubicTo(*P(0.3 * L, fora * bo), *P(0.62 * L, fora * (R_TORN + 8)), *P(L, fora * R_TORN))
    p.lineTo(*P(L, -fora * R_TORN))
    p.cubicTo(*P(0.62 * L, -fora * (R_TORN + 5)), *P(0.3 * L, -fora * bi), *P(0, -fora * R_JOE))
    p.close()
    c0 = skia.Path(); c0.addCircle(kx, ky, R_JOE)
    return _uniao(p, c0)


def coxa(q, j):
    return tubo(q[0], q[1], R_COXA, j[0], j[1], R_JOE + 2)


def tenis(cv, x, sgn):
    """Tênis de treino visto de frente (bico levemente para fora)."""
    cv.save(); cv.translate(x + sgn * 6, 0)
    cv.drawOval(skia.Rect(-82, Y_SOLA - 16, 82, Y_SOLA + 14), paint("#000000", 95, blur=9))
    corpo = skia.Path()
    corpo.moveTo(-58, Y_SOLA - 6); corpo.cubicTo(-62, Y_SOLA - 52, -34, Y_TOR - 6, 0, Y_TOR - 4)
    corpo.cubicTo(34, Y_TOR - 6, 62, Y_SOLA - 52, 58, Y_SOLA - 6); corpo.close()
    cv.drawPath(corpo, paint(TENIS))
    cv.drawPath(corpo, paint(TENIS_ESC, 255, "stroke", 3))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, Y_SOLA - 14, 62, Y_SOLA + 2), 8, 8), paint(SOLA))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, Y_SOLA - 14, 62, Y_SOLA + 2), 8, 8), paint(TENIS_ESC, 255, "stroke", 2))
    for i in range(3):                                           # cadarço
        y = Y_TOR + 14 + i * 13
        cv.drawLine(-16 + 2 * i, y, 16 - 2 * i, y, paint(TENIS_ESC, 255, "stroke", 4))
    p = skia.Path(); p.moveTo(-sgn * 52, Y_SOLA - 30); p.quadTo(-sgn * 20, Y_SOLA - 22, sgn * 6, Y_SOLA - 40)
    cv.drawPath(p, paint(DETALHE, 255, "stroke", 6))
    cv.restore()


def _pele(cv, pth, x0, x1):
    sh = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)],
                                        [_c(PELE_ESC), _c(PELE), _c(PELE_CL), _c(PELE), _c(PELE_ESC)],
                                        [0.0, 0.25, 0.5, 0.75, 1.0])
    cv.drawPath(pth, paint(PELE, shader=sh))
    cv.drawPath(pth, paint(PELE_LINHA, 235, "stroke", 3.2))


def corpo(cv, lados, cint, incha=0.0):
    """Camiseta (até fora do quadro), short, coxas, canelas, joelhos, meias e tênis. `incha`: o joelho da
    DIREITA fica mais cheio (mesma cor de pele)."""
    # camiseta: do topo (sai do quadro) até um pouco abaixo da cintura
    cam = skia.Path()
    cam.moveTo(540 - 170, cint - 640); cam.lineTo(540 + 170, cint - 640)
    cam.lineTo(540 + 178, cint + 22); cam.quadTo(540, cint + 40, 540 - 178, cint + 22); cam.close()
    # short: faixa da cintura + duas pernas do short em volta do começo das coxas
    sh = skia.Path()
    sh.addRRect(skia.RRect.MakeRectXY(skia.Rect(540 - 168, cint - 6, 540 + 168, cint + 70), 22, 22))
    barras = []
    for L in lados:
        (qx, qy), (jx, jy) = L["q"], L["j"]
        bx, by = lerp(qx, jx, 0.36), lerp(qy, jy, 0.36)
        perna = tubo(qx + L["sgn"] * 10, qy, R_COXA + 14, bx, by, R_COXA + 8)
        sh = _uniao(sh, perna)
        barras.append((bx, by, qx, qy))
    for L in lados:                                              # tênis e meias
        tenis(cv, L["t"][0], L["sgn"])
    for L in lados:                                              # coxas (atrás), canelas, joelhos
        c = coxa(L["q"], L["j"])
        _pele(cv, c, L["q"][0] - R_COXA, L["q"][0] + R_COXA)
        if L["d"] > 0.02:                                         # a coxa que foge para trás escurece (profundidade)
            (qx, qy), (jx, jy) = L["q"], L["j"]
            gsh = skia.GradientShader.MakeLinear([skia.Point(qx, qy), skia.Point(jx, jy)],
                                                 [_c("#5A2E1E", int(150 * L["d"])), _c("#5A2E1E", 0)])
            cv.save(); cv.clipPath(c, skia.ClipOp.kIntersect, True)
            cv.drawPath(c, paint("#000000", 255, shader=gsh)); cv.restore()
    for i, L in enumerate(lados):
        cn = canela(L["j"], L["t"], L["sgn"])
        _pele(cv, cn, L["t"][0] - R_CAN - 10, L["t"][0] + R_CAN + 10)
        ax, ay = L["t"]
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(ax - 29, ay - 14, ax + 29, ay + 12), 10, 10), paint(MEIA))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(ax - 29, ay - 14, ax + 29, ay + 12), 10, 10), paint(TENIS_ESC, 255, "stroke", 2))
    for i, L in enumerate(lados):                                # a patela (o joelho vem para a frente)
        jx, jy = L["j"]
        r = 30 * (1 + 0.22 * L["d"]) + (14 * incha if i == 1 else 0)   # o joelho vem para a frente: cresce
        cv.drawOval(skia.Rect(jx - r, jy - r * 0.92, jx + r, jy + r * 0.92), paint(PELE_CL, 200))
        cv.drawArc(skia.Rect(jx - r, jy - r * 0.9, jx + r, jy + r * 0.9), 20, 140, False, paint(PELE_LINHA, 150, "stroke", 3))
        if i == 1 and incha > 0:                                  # joelho mais cheio: contorno maior, mesma pele
            rr = R_JOE + 14 * incha
            cv.drawCircle(jx, jy, rr, paint(PELE, int(255 * incha)))
            cv.drawOval(skia.Rect(jx - r, jy - r * 0.92, jx + r, jy + r * 0.92), paint(PELE_CL, int(200 * incha)))
            cv.drawCircle(jx, jy, rr + 3, paint("#FFFFFF", int(110 * incha), "stroke", 14, blur=7))
            cv.drawCircle(jx, jy, rr + 3, paint("#FFFFFF", int(255 * incha), "stroke", 4.5))
    # short por cima das coxas
    pt = paint(SHORT); pt.setPathEffect(skia.CornerPathEffect.Make(14))
    cv.drawPath(sh, paint("#000000", 80, blur=10))
    cv.drawPath(sh, pt)
    cv.drawPath(sh, paint(SHORT_LINHA, 255, "stroke", 3))
    for bx, by, qx, qy in barras:                                 # friso lateral do short
        cv.drawLine(qx + (qx - 540) * 0.6, qy - 30, bx + (bx - 540) * 0.35, by - 6, paint(FRISO, 200, "stroke", 6))
    cv.drawLine(540, cint + 40, 540, cint + 100, paint(SHORT_ESC, 255, "stroke", 4))
    # camiseta por cima da cintura do short
    sh2 = skia.GradientShader.MakeLinear([skia.Point(370, 0), skia.Point(710, 0)],
                                         [_c(CAMISA_ESC), _c(CAMISA), _c(CAMISA_CL), _c(CAMISA), _c(CAMISA_ESC)],
                                         [0.0, 0.2, 0.5, 0.8, 1.0])
    cv.drawPath(cam, paint(CAMISA, shader=sh2))
    cv.drawPath(cam, paint("#1F4A70", 255, "stroke", 3))
    cv.drawLine(540 - 176, cint + 8, 540 + 176, cint + 8, paint("#1F4A70", 160, "stroke", 3))


# ------------------------------------------------------------------ piso e fundo do "monitor"
def piso(cv, f):
    """Fita 1: tábuas de quadra (com a faixa da quadra); fita 2: placas de borracha de academia."""
    def d(c):
        c.translate(-CENA.left(), -CENA.top())
        y0 = 1040
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 330), skia.Point(0, y0)], [_c("#1D3E55"), _c("#2B5068")])
        c.drawRect(skia.Rect(CENA.left(), CENA.top(), CENA.right(), y0), paint("#1D3E55", shader=sh))
        c.drawRect(skia.Rect(CENA.left(), y0 - 70, CENA.right(), y0), paint("#16324A", 140))      # rodapé da parede
        cores = QUADRA if f == 1 else BORR
        n = 9
        for i in range(n):                                       # faixas no chão (perspectiva simples)
            ya, yb = y0 + (CENA.bottom() - y0) * (i / n) ** 1.5, y0 + (CENA.bottom() - y0) * ((i + 1) / n) ** 1.5
            c.drawRect(skia.Rect(CENA.left(), ya, CENA.right(), yb + 1), paint(cores[i % len(cores)]))
        junta = QUADRA_JUNTA if f == 1 else BORR_JUNTA
        for k in range(-8, 9):                                   # linhas que fogem para o fundo
            x_top = 540 + k * 70; x_bot = 540 + k * 175
            c.drawLine(x_top, y0, x_bot, CENA.bottom(), paint(junta, 160, "stroke", 2.5))
        c.drawLine(CENA.left(), y0, CENA.right(), y0, paint(junta, 255, "stroke", 3))
        if f == 1:                                               # a faixa da quadra
            p = skia.Path(); p.moveTo(CENA.left(), 1185); p.lineTo(CENA.right(), 1185)
            c.drawPath(p, paint(QUADRA_FAIXA, 200, "stroke", 9))
        sh = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, CENA.bottom())],
                                            [_c("#000000", 60), _c("#000000", 0)])
        c.drawRect(skia.Rect(CENA.left(), y0, CENA.right(), CENA.bottom()), paint("#000000", 255, shader=sh))
    _blit(cv, _img(("piso_agacha", f), CENA.width(), CENA.height(), d), CENA.left(), CENA.top())


# ------------------------------------------------------------------ o eixo (quadril -> joelho -> pé) e marcações
def pe_ponto(L):
    return L["t"][0], Y_SOLA - 18


def eixo(cv, lados, a, pr=1.0, cor=OURO, ref=1.0):
    """Linha do eixo em cada perna: reta de referência quadril -> pé (tracejada, branca) e a linha real quadril
    -> joelho -> pé (sólida, na cor), com pontos nas três articulações. `pr`: 0..1 desenhando de cima."""
    if a <= 0 or pr <= 0:
        return
    for L in lados:
        q, j, p = L["q"], L["j"], pe_ponto(L)
        if ref > 0:
            r = skia.Path(); r.moveTo(*q); r.lineTo(*p)
            pr_r = paint("#FFFFFF", int(200 * a * ref), "stroke", 4)
            pr_r.setPathEffect(skia.DashPathEffect.Make([14, 11], 0))
            m = skia.PathMeasure(r, False); seg = skia.Path(); m.getSegment(0, m.getLength() * pr, seg, True)
            cv.drawPath(seg, pr_r)
        ln = skia.Path(); ln.moveTo(*q); ln.lineTo(*j); ln.lineTo(*p)
        m = skia.PathMeasure(ln, False); seg = skia.Path(); m.getSegment(0, m.getLength() * pr, seg, True)
        cv.drawPath(seg, paint("#000000", int(120 * a), "stroke", 12, blur=4))
        cv.drawPath(seg, paint(FUNDO_CARTAO, int(200 * a), "stroke", 10))
        cv.drawPath(seg, paint(cor, int(255 * a), "stroke", 6))
        for k, pt in enumerate((q, j, p)):
            if pr >= k / 2 - 0.01:
                cv.drawCircle(*pt, 11, paint(FUNDO_CARTAO, int(230 * a)))
                cv.drawCircle(*pt, 8, paint(cor, int(255 * a)))


def setas_joelhos(cv, lados, a, para_dentro=True, puls=0.0):
    """Setas curtas ao lado de cada joelho (para dentro = o joelho entra; para fora = volta à linha)."""
    if a <= 0:
        return
    for L in lados:
        jx, jy = L["j"]; sgn = L["sgn"]
        d = -sgn if para_dentro else sgn                         # sentido da seta
        x0 = jx + sgn * (R_JOE + 70 + 10 * puls)                 # a seta fica por FORA do joelho
        x1 = jx + sgn * (R_JOE + 18 + 10 * puls)
        if not para_dentro:
            x0, x1 = x1, x0
        cv.drawLine(x0, jy, x1, jy, paint(FUNDO_CARTAO, int(200 * a), "stroke", 13))
        cv.drawLine(x0, jy, x1, jy, paint(OURO, int(255 * a), "stroke", 7))
        p = skia.Path(); p.moveTo(x1 + d * 16, jy); p.lineTo(x1 - d * 4, jy - 15); p.lineTo(x1 - d * 4, jy + 15); p.close()
        cv.drawPath(p, paint(OURO, int(255 * a)))


def musculos(cv, lados, cint, a_quad, a_coxa, forte, t):
    """Lateral do quadril e coxa acesas: FRACO = azul-claro apagado que tremeluz; FORTE = ouro cheio."""
    if a_quad <= 0 and a_coxa <= 0:
        return
    trem = 0.72 + 0.28 * math.sin(t * 9.0) * math.sin(t * 3.1)
    for L in lados:
        sgn = L["sgn"]; (qx, qy), (jx, jy) = L["q"], L["j"]
        for alvo, a, cx, cy, rx, ry in (
                ("quad", a_quad, qx + sgn * 62, qy - 8, 46, 64),
                ("coxa", a_coxa, lerp(qx, jx, 0.55) + sgn * 26, lerp(qy, jy, 0.55), 50, max(48.0, abs(jy - qy) * 0.42 + 24))):
            if a <= 0:
                continue
            cor = lerp_cor(FRACO, OURO, forte)
            al = a * lerp(0.55 * trem, 1.0, forte)
            cv.drawOval(skia.Rect(cx - rx * 1.5, cy - ry * 1.4, cx + rx * 1.5, cy + ry * 1.4), paint_c(cor, int(120 * al), blur=22))
            cv.drawOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry), paint_c(cor, int(lerp(120, 170, forte) * al)))
            cv.drawOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry), paint_c(cor, int(255 * al), "stroke", 4))


def lerp_cor(a, b, k):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    k = clamp(k)
    return tuple(int(lerp(ca[i], cb[i], k)) for i in range(3))


def paint_c(rgb, a, estilo="fill", larg=0, blur=0):
    p = paint("#000000", a, estilo, larg, blur=blur) if blur else paint("#000000", a, estilo, larg)
    p.setColor(skia.ColorSetARGB(int(clamp(a / 255) * 255), *rgb))
    return p


def cadeado(cv, x, y, a, esc=1.0):
    """Cadeado desenhado (forma, sem texto): o joelho que trava."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawCircle(0, 6, 46, paint("#000000", int(90 * a), blur=10))
    cv.drawCircle(0, 6, 44, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawCircle(0, 6, 44, paint("#FFFFFF", int(255 * a), "stroke", 3.5))
    cv.drawArc(skia.Rect(-15, -22, 15, 12), 180, 180, False, paint("#FFFFFF", int(255 * a), "stroke", 7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, -2, 22, 28), 6, 6), paint(OURO, int(255 * a)))
    cv.drawCircle(0, 10, 5, paint(FUNDO_CARTAO, int(255 * a)))
    cv.drawLine(0, 12, 0, 20, paint(FUNDO_CARTAO, int(255 * a), "stroke", 4))
    cv.restore()


def joelho_cheio_icone(cv, x, y, a, esc=1.0):
    """Ícone do 'incha': joelho de pele com o contorno mais cheio em branco (sem vermelho)."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawCircle(0, 6, 46, paint("#000000", int(90 * a), blur=10))
    cv.drawCircle(0, 6, 44, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawCircle(0, 6, 44, paint("#FFFFFF", int(255 * a), "stroke", 3.5))
    p = tubo(0, -26, 15, 0, 34, 13)
    cv.save(); cv.clipRect(skia.Rect(-44, -38, 44, 50)); cv.drawPath(p, paint(PELE, int(255 * a))); cv.restore()
    cv.drawCircle(0, 6, 22, paint(PELE, int(255 * a)))
    cv.drawCircle(0, 6, 22, paint("#FFFFFF", int(255 * a), "stroke", 3.5))
    cv.restore()


def icone_dor(cv, x, y, a, esc=1.0):
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawCircle(0, 6, 46, paint("#000000", int(90 * a), blur=10))
    cv.drawCircle(0, 6, 44, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawCircle(0, 6, 44, paint("#FFFFFF", int(255 * a), "stroke", 3.5))
    estrela_dor(cv, 0, 6, 26, a)
    cv.restore()


# ------------------------------------------------------------------ painel do replay
def painel(cv, t, T, F, a):
    if a <= 0:
        return
    tipo = F.tipo(t)
    relogio(cv, HUD_X, HUD_Y, 34, a, F.tf(t) * 2 * math.pi)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(HUD_X - 7, HUD_Y - 50, HUD_X + 7, HUD_Y - 38), 3, 3), paint(OURO, int(255 * a)))
    t0 = F.inicio_trecho(t)
    if tipo == "volta":
        _setas(cv, HUD_X + 52, HUD_Y, a * (0.75 + 0.25 * math.sin(t * 18)), 1.25, False)
        return
    if tipo == "congela":                                        # a fita 2 congela DENTRO da câmera lenta
        s = "0,25×" if lento_k(t, T) > 0 or fita(t, T) == 2 else "1×"
        chip_c(cv, s, *_chip_hud_c(s), a, dim=0.4)
        return
    s = "0,25×" if tipo == "lenta" else "1×"
    hx, hy = _chip_hud_c(s)
    k = t - t0
    if tipo == "lenta" and k < 0.75 and t0 in (T["camera"], T["quadril"], T["mas"]):   # "0,25×" grande que voa
        cx, cy = POP_C
        if k < 0.32:
            chip_c(cv, s, cx, cy, a, esc=POP_ESC * e_back(clamp(k / 0.16)))
        else:
            v = e_inout(prog(k, 0.32, 0.75))
            chip_c(cv, s, lerp(cx, hx, v), lerp(cy, hy, v), a, esc=lerp(POP_ESC, 1.0, v))
        return
    pop = 1 + 0.6 * (1 - e_out(prog(t, t0, t0 + 0.3))) if t0 > 0 else 1.0
    chip_c(cv, s, hx, hy, a, esc=pop)


def rotulo(cv, s, x, y, cor, a, tam=46, esc=1.0):
    """Rótulo opaco centrado em (x, linha de base y)."""
    if a <= 0:
        return
    f = skia.Font(F_BLACK, tam); lw = f.measureText(s)
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 24, -tam * 1.05, lw / 2 + 24, tam * 0.36), 16, 16)
    cv.drawRRect(rr, paint("#000000", int(100 * a), blur=10))
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 3.5))
    cv.drawString(s, -lw / 2, 0, f, paint(cor, int(255 * a)))
    cv.restore()


def rotulo_revela(cv, s, x, y, cor, a, cortes, tam=46):
    """O rótulo INTEIRO desenhado uma vez, revelado da esquerda para a direita até a fração `cortes`."""
    if a <= 0 or cortes <= 0:
        return
    f = skia.Font(F_BLACK, tam); lw = f.measureText(s)
    caixa = skia.Rect(x - lw / 2 - 24, y - tam * 1.05, x + lw / 2 + 24, y + tam * 0.36)
    cv.save(); cv.clipRect(skia.Rect(caixa.left() - 20, caixa.top() - 20, lerp(caixa.left(), caixa.right(), cortes) + 2,
                                     caixa.bottom() + 20))
    rotulo(cv, s, x, y, cor, a, tam)
    cv.restore()


# ------------------------------------------------------------------ o monitor
def cena(cv, t, T, F, limpo=False):
    tipo = F.tipo(t)
    f = fita(t, T)
    d = prof(F.tf(t))
    v = valgo(t, T, F)
    lados, cint = pose(d, v)
    jit = 0.0
    if tipo == "volta":
        jit = math.sin(t * 97) * 4 + math.sin(t * 41) * 3
    if 0 <= t - T["mas"] < 0.18:
        jit = 30 * math.sin((t - T["mas"]) * 140) * (1 - (t - T["mas"]) / 0.18)
    cv.save(); cv.clipRect(CENA, True)
    monitor_fundo(cv)
    piso(cv, f)
    cv.save(); cv.translate(0, jit)
    corpo(cv, lados, cint, incha_k(t, T))

    # músculos: fracos (quadril -> coxa) e depois fortes
    if f == 1 and t >= T["quadril"] - 0.05:
        a_q = prog(t, T["quadril"], T["quadril"] + 0.3)
        a_c = prog(t, T["coxa"], T["coxa"] + 0.3)
        musculos(cv, lados, cint, a_q, a_c, e_inout(prog(t, T["fortalecer"], T["fortalecer"] + 0.5)), t)

    # o eixo: desenha-se no "escorrega"; volta no "quadril"; reto e dourado no "resolver"
    if f == 1:
        a1 = prog(t, T["escorrega"], T["escorrega"] + 0.2) * (1 - prog(t, T["no"] + 0.3, T["no"] + 0.6))
        pr1 = prog(t, T["escorrega"], T["escorrega"] + 0.6)
        a2 = prog(t, T["quadril"] + 0.1, T["quadril"] + 0.4) * (1 - prog(t, T["mas"] - 0.25, T["mas"] - 0.05))
        eixo(cv, lados, max(a1, a2), pr1 if t < T["no"] + 0.6 else 1.0,
             ref=1 - 0.6 * prog(t, T["resolver"], T["resolver"] + 0.3))
        # setas: "dentro" (1ª) e "cair" (pulsam); para fora na subida forte
        a_s1 = prog(t, T["dentro1"], T["dentro1"] + 0.15) * (1 - prog(t, T["no"], T["no"] + 0.25))
        a_s2 = prog(t, T["cair"], T["cair"] + 0.15) * (1 - prog(t, T["fortalecer"], T["fortalecer"] + 0.25))
        puls = 0.5 + 0.5 * math.sin((t - T["cair"]) * 9) if t >= T["cair"] else 0.0
        setas_joelhos(cv, lados, max(a_s1, a_s2), True, puls if a_s2 > a_s1 else 0.0)
        a_s3 = prog(t, T["com"] + 0.15, T["com"] + 0.35) * (1 - prog(t, T["resolver"] - 0.2, T["resolver"]))
        setas_joelhos(cv, lados, a_s3, False)
        # "repara": círculo à mão em volta dos dois joelhos (sai no "dentro")
        if T["repara"] <= t < T["dentro1"] + 0.3:
            jy = (lados[0]["j"][1] + lados[1]["j"][1]) / 2
            circulo_mao(cv, 540, jy, 205, 82, prog(t, T["repara"], T["repara"] + 0.35),
                        1 - prog(t, T["dentro1"], T["dentro1"] + 0.3))
        if T["resolver"] <= t < T["resolver"] + 0.8:
            for L in lados:
                brilhos_sobem(cv, L["j"][0], L["j"][1] - 30, t, T["resolver"] + 0.05, n=6, raio=70)
    else:
        # fita 2: dor (estrela no joelho da direita, no "dói" e de novo no "vez"), incha, trava
        jx, jy = lados[1]["j"]
        for t0 in (T["doi"], T["vez"]):
            k = t - t0
            if 0 <= k < 0.9:
                esc = e_back(clamp(k / 0.25)) * (1 - prog(k, 0.65, 0.9))
                estrela_dor(cv, jx + 4, jy + 2, 34 * max(0.01, esc), 1.0)
        tv = T["trava"]
        if t >= tv:
            k = prog(t, tv + 0.05, tv + 0.35)
            cadeado(cv, jx + 128, jy - 10, k, esc=max(0.01, e_back(k)))
    cv.restore()

    varredura(cv, t, lento_k(t, T), limpo)
    faixas_tracking(cv, t, 1.0 if tipo == "volta" else 0.0)
    if tipo == "volta":
        t0 = F.inicio_trecho(t)
        _setas(cv, 96, 410, (0.55 + 0.45 * (math.sin((t - t0) * 16) > -0.3)) * prog(t, t0, t0 + 0.06), 2.2, False)
    for t0, fo in ((T["descida"], 1.0), (T["cair"], 0.8), (T["resolver"], 0.8), (T["trava"], 1.0)):
        flash(cv, t, t0, fo)
    corte_fita(cv, t, T["mas"] - 0.02)
    cv.restore()
    return lados


def sinais_finais(cv, t, T):
    """'Aí merece avaliação': escurece, os 3 sinais em fila, o estetoscópio e o rótulo. Seguram até a CTA."""
    if t < T["ai"] - 0.05:
        return
    cta = max(0.12, 1 - prog(t, T["manda"] - 0.3, T["manda"] + 0.2))
    cv.save(); cv.clipRect(CENA, True)
    img = _img("escurece_agacha", CENA.width(), CENA.height(), lambda c: c.clear(_c(BG_OUT, 255)))
    _blit(cv, img, CENA.left(), CENA.top(), 0.9 * prog(t, T["ai"] - 0.05, T["ai"] + 0.25))
    for i, fn in enumerate((icone_dor, joelho_cheio_icone, cadeado)):
        t0 = T["ai"] + 0.22 + 0.08 * i                            # só depois de a cena escurecer (~0,6)
        k = prog(t, t0, t0 + 0.3)
        fn(cv, 540 + (i - 1) * 170, 1020, prog(t, t0, t0 + 0.06) * cta, esc=1.25 * lerp(0.6, 1.0, e_back(k)))   # entra já grande (nunca uma estrela pequena solta)
    a_e = prog(t, T["merece"], T["merece"] + 0.2) * cta
    if a_e > 0:
        estetoscopio(cv, 540, 700, 1.45 * e_back(prog(t, T["merece"], T["merece"] + 0.3)), a_e)
    a_r = prog(t, T["avaliacao"], T["avaliacao"] + 0.15) * cta
    rotulo(cv, T_MERECE, 540, 880, OURO, a_r, tam=56, esc=max(0.01, e_back(prog(t, T["avaliacao"], T["avaliacao"] + 0.3))))
    cv.restore()


def rotulos(cv, t, T):
    """Os rótulos do `tela`, no alto da caixa (sobre a camiseta), um por vez."""
    a = prog(t, T["dentro1"], T["dentro1"] + 0.12) * (1 - prog(t, T["no"] + 0.4, T["no"] + 0.7))
    rotulo(cv, T_ENTRA, 540, 455, OURO, a, esc=max(0.01, e_back(prog(t, T["dentro1"], T["dentro1"] + 0.3))))
    carimbo_ouro(cv, T_FORCA, 540, 470, -4, T["forca"], t, dur=T["quadril"] - T["forca"] - 0.05)
    # FRACOS -> FORTES, à direita do quadril
    a_f = prog(t, T["fracos"], T["fracos"] + 0.12) * (1 - prog(t, T["fortalecer"], T["fortalecer"] + 0.2))
    rotulo(cv, T_FRACOS, 880, 640, "#BFE0FF", a_f, tam=40, esc=max(0.01, e_back(prog(t, T["fracos"], T["fracos"] + 0.3))))
    a_g = prog(t, T["fortalecer"] + 0.1, T["fortalecer"] + 0.25) * (1 - prog(t, T["mas"] - 0.3, T["mas"] - 0.05))
    rotulo(cv, T_FORTES, 880, 640, OURO, a_g, tam=40,
           esc=max(0.01, e_back(prog(t, T["fortalecer"] + 0.1, T["fortalecer"] + 0.4))))
    # DÓI? INCHA? TRAVA? — escrito palavra por palavra (o rótulo inteiro, revelado)
    if t >= T["doi"] - 0.05:
        f = skia.Font(F_BLACK, 46)
        tot = f.measureText(T_SINAIS_LINHA)
        partes = [f.measureText("DÓI?"), f.measureText("DÓI? INCHA?"), tot]
        cort = 0.0
        for t0, w in zip((T["doi"], T["incha"], T["trava"]), partes):
            if t >= t0 - 0.05:
                cort = (w + 24 + 8) / (tot + 48)
        cort = 1.0 if t >= T["trava"] - 0.05 else cort
        a = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
        rotulo_revela(cv, T_SINAIS_LINHA, 540, 455, "#FFFFFF", a, cort)


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep, F):
    fundo_cl(cv, t)
    cena(cv, t, T, F)
    sinais_finais(cv, t, T)
    fim = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
    cantoneiras(cv, fim)
    painel(cv, t, T, F, fim * (1 - prog(t, T["ai"] - 0.1, T["ai"] + 0.2)))
    rotulos(cv, t, T)
    capa(cv, t, T["em"], ep["gancho"][0], ep["gancho"][1])
    selo_lenta(cv, lento_k(t, T) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    if t >= 0.5 / FPS:                                          # quadro 0 (capa): o gancho é o ÚNICO texto grande
        interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som
def fundos(T, F):
    """Instantes (vídeo) em que o agachamento chega ao fundo, com o filme andando para a frente."""
    out = []; x = 0.0; ant = None
    while x < T["mas"]:
        tp = F.tipo(x); tf = F.tf(x)
        if ant is not None and tp in ("play", "lenta") and ant[0] in ("play", "lenta") and 0 < tf - ant[1] < 0.2:
            if math.floor((tf - DESCE) / P_CICLO) > math.floor((ant[1] - DESCE) / P_CICLO):
                out.append((x, "tick" if tp == "lenta" else "thump", 0.35 if tp == "lenta" else 0.25))
        ant = (tp, tf); x += 1 / 240
    return out


def sons(T, F):
    ev = fundos(T, F)
    ev += [(T["em"], lambda: rebobinar(T["camera"] - T["em"]), 0.9),
           (T["camera"], "pop", 0.55),
           (T["repara"], lambda: som.whoosh(0.22, 11), 0.3),
           (T["escorrega"], "shimmer", 0.3),
           (T["dentro1"], "pop", 0.5),
           (T["descida"], congelar, 1.0),
           (T["forca"], "thump", 0.7),
           (T["quadril"], "pop", 0.5), (T["coxa"], "pop", 0.45), (T["fracos"], "tick", 0.5),
           (T["cair"], congelar, 0.85),
           (T["fortalecer"], "shimmer", 0.5), (T["fortalecer"] + 0.1, "pop", 0.45),
           (T["resolver"], congelar, 0.8), (T["resolver"] + 0.05, "shimmer", 0.45),
           (T["mas"] - 0.04, chiado, 0.7),
           (T["mas"] + 0.15, "pop", 0.5),
           (T["doi"], "pop", 0.55), (T["vez"], "pop", 0.45), (T["incha"], lambda: som.whoosh(0.22, 13), 0.35),
           (T["trava"], congelar, 0.9), (T["trava"] + 0.1, "thump", 0.5),
           (T["ai"], lambda: som.whoosh(0.3, 14), 0.35),
           (T["merece"], "pop", 0.45), (T["avaliacao"] + 0.02, "ding", 0.45),
           (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T, F):
    return (0.0, 0.6, 1.0, T["em"] + 0.25, T["camera"] + 0.15, T["camera"] + 0.6, T["repara"] + 0.4,
            T["escorrega"] + 0.4, T["dentro1"] + 0.3, T["descida"] + 0.3, T["no"] + 0.5, T["comum"] + 0.2,
            T["forca"] + 0.3, T["osso"] + 0.3, T["quadril"] + 0.3, T["coxa"] + 0.3, T["fracos"] + 0.4,
            T["cair"] + 0.4, T["fortalecer"] + 0.5, T["orientacao"] + 0.2, T["orientacao"] + 0.7,
            T["resolver"] + 0.4, T["mas"] + 0.05, T["mas"] + 0.3, T["doi"] + 0.3, T["vez"] + 0.3,
            T["incha"] + 0.4, T["trava"] + 0.4, T["ai"] + 0.3, T["merece"] + 0.3, T["avaliacao"] + 0.4,
            T["manda"] - 0.6, T["manda"] + 1.2, T["total"] - 1 / 30)


# ------------------------------------------------------------------ entrada (réplica do cf_comum.fazer_render, com Filme e mix próprio)
def render(ep, mp4, tmp, previa=False):
    roteiro = "\n".join(ep["roteiro"])
    voz_bruta, palavras = _voz.narrar(roteiro, _voz.RITMO_COMO_FUNCIONA, os.path.join(tmp, "voz"))
    voz_c, pal, tirado = comprimir(voz_bruta, palavras, respiro_cta=RESPIRO_CTA)
    pal = alinhar(pal, roteiro)
    T = ancoras(pal, ANCORAS)
    ordem = ("em", "camera", "repara", "escorrega", "dentro1", "descida", "no", "forca", "quadril", "coxa",
             "fracos", "cair", "fortalecer", "com", "resolver", "mas", "doi", "vez", "incha", "trava", "ai",
             "merece", "avaliacao", "manda")
    if any(T[a] >= T[b] for a, b in zip(ordem, ordem[1:])):
        raise SystemExit("ERRO: âncoras fora de ordem (o filme do replay depende delas).")
    print(f"{ep['id']}: silêncio cortado {tirado:.2f}s | duração final {T['total']:.2f}s")
    blocos = montar_blocos(pal)
    F = Filme(T)

    def quadro_t(cv, t):
        quadro(cv, t, T, blocos, ep, F)

    if previa:
        return _previas(quadro_t, tempos_previa(T, F), tmp, ep["id"]), T["total"]
    wav = os.path.join(tmp, f"{ep['id']}_mix.wav")
    som.gravar_wav(wav, mixar_cl(voz_c, T["total"], sons(T, F), T, F, ganho_trilha=0.40))
    codificar(quadro_t, T["total"], wav, mp4)
    return mp4, T["total"]
