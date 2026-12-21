# -*- coding: utf-8 -*-
"""CÂMERA LENTA — "ESCORREGADOR NO COLO: / POR QUE QUEBRA A PERNA?" (fratura da canela no escorregador).

Mesma mecânica de replay da série (cf_cameralenta_ponta_pes, cf_cameralenta_sever): o lance passa em 1×
(borrado), a fita VOLTA, é revisto em CÂMERA LENTA e CONGELA no detalhe. O mundo é desenhado em função do tempo
do filme (`Filme.tf`), separado do tempo do vídeo; a narração nunca para.

Mundo: escorregador comprido de parquinho, visto de lado (calha azul com a parede lateral da frente). Fita 1: um
adulto desce sentado com a criança no colo; a perninha da frente da criança fica por cima da borda e o tênis
encosta na face da parede lateral. Figuras simples, vestidas, sem rosto.
  * "Descer … seguro": 1× (borrado; a câmera acompanha a dupla). O 1× já passa pelo lance inteiro, rápido.
  * Volta a fita (◀◀) e "câmera lenta": 0,25×. "olha": bolinha dourada no tênis da criança (a lenta o segue).
  * "encosta": anel dourado no toque do tênis na parede; "lateral": a face da parede acende em dourado perto do
    pé; "prende": CONGELA (flash + tique), círculo traçado à mão no pé e o carimbo "PRENDEU".
  * "adulto": a lenta volta: o adulto segue descendo, o pé fica parado na parede e a perninha é arrastada para
    trás; "peso": seta dourada grande nas costas do adulto, ao longo da descida, e o carimbo "TODO O PESO".
  * "torce": o tênis gira (pé virando) e uma seta ÂMBAR curva roda em volta da canela; a lenta congela na torção.
    "canela": círculo âmbar na canela e o carimbo "TORÇÃO NA CANELA". A fratura NÃO é desenhada (nenhum traço,
    nenhum osso, nada chocante); "DESENHO ILUSTRATIVO" no canto.
  * "Sozinha": CORTE DE FITA para a fita 2, ainda em câmera lenta: a criança desce sozinha, o pé prende no
    "prende" e ela só freia (a perna quase não arrasta); "empurra": seta dourada PEQUENA nas costas dela; "peso":
    carimbo "SÓ O PESO DELA".
  * "Melhor": corte de fita para a fita 3, em 1× (sem selo): escorregador baixo, a criança desce sozinha e o
    adulto fica em pé ao lado, com a mão perto. "brinquedo"/"idade": o escorregador pequeno acende em dourado e o
    carimbo "BRINQUEDO DA IDADE"; "lado": anel dourado na mão do adulto e o carimbo "VOCÊ DO LADO".
  * "Manda": cartão final (interface) com a nota da fonte.
Regras da série: selo CÂMERA LENTA e moldura âmbar SÓ com a lentidão ligada; nada de ❚❚/barra/"PAUSA"/dígitos;
sem vermelho (a torção é âmbar); sem rosto; nenhum texto além de `tela`, gancho e interface.

Maquinaria IMPORTADA do piloto cf_cameralenta_ponta_pes (efeitos de replay, relógio, chips, selo, estetoscópio
não usado, sons de fita, mix próprio). As figuras e o escorregador são desenhados aqui (membros = traços
arredondados com contorno).
A cena é PRESA ao roteiro pelas palavras-âncora (ANCORAS): roteiro sem elas = KeyError no render.
"""
import math
import os

import skia

from . import som, voz as _voz
from .base import codificar, previas as _previas
from .cf_alongamento import (F_SEMI, OURO, clamp, e_back, e_inout, e_out, lerp, lerpc, paint, prog, texto)
from .cf_comum import ancoras, capa, interface
from .cf_fratura_cola import alinhar, carimbo_ouro, comprimir, montar_blocos
from .cf_cameralenta_ponta_pes import (
    AMBAR, CENA, _alfa, _c, _mist, _setas, _trim, cantoneiras, chiado, chip_c, chip_dim, circulo_mao, congelar,
    corte_fita, faixas_tracking, flash, fundo_cl, mixar_cl, monitor_fundo, ponta_seta, ponto_ouro, rebobinar,
    relogio, selo_lenta, varredura)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "descer": ("descer", 1, False), "colo": ("colo", 1, False), "seguro": ("seguro", 1, False),
    "camera": ("câmera", 1, False), "lenta": ("lenta", 1, False), "olha": ("olha", 1, False),
    "pe1": ("pé", 1, False), "tenis": ("tênis", 1, False), "encosta": ("encosta", 1, False),
    "lateral": ("lateral", 1, False), "prende1": ("prende", 1, False), "adulto": ("adulto", 1, False),
    "continua": ("continua", 1, False), "peso1": ("peso", 1, False), "perninha": ("perninha", 1, False),
    "torce": ("torce", 1, False), "osso": ("osso", 1, False), "canela": ("canela", 1, False),
    "quebrar": ("quebrar", 1, False), "sozinha1": ("sozinha", 1, False), "prende2": ("prende", 2, False),
    "empurra": ("empurra", 1, False), "peso2": ("peso", 2, False), "melhor": ("melhor", 1, False),
    "sozinha2": ("sozinha", 2, False), "brinquedo": ("brinquedo", 1, False), "idade": ("idade", 1, False),
    "voce": ("você", 1, False), "lado": ("lado", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"colo", "pé", "tênis", "lateral", "prende", "peso", "torce", "canela", "quebrar", "sozinha", "só",
            "brinquedo", "idade", "lado"}
RESPIRO_CTA = 1.6
NOTA = "Fonte: Jennissen et al., 2018"                          # em ep["tela"]

# ------------------------------------------------------------------ paleta (sem vermelho)
CALHA, CALHA_CL, CALHA_ESC, CALHA_LINHA = "#3FA7D6", "#7CCBEB", "#2A7FA8", "#17506D"
POSTE, POSTE_LINHA = "#9AA8B5", "#5B6570"
GRAMA, GRAMA_ESC = "#2C5F52", "#244E44"
ARV, ARV_ESC = "#1E4A47", "#193F3D"
PELE, PELE_LINHA = "#F0B49A", "#B9765E"
PELE_A, PELE_A_LINHA = "#D9A07F", "#9A6247"                     # adulto
CAM_A, CAM_A_CL, CAM_A_LINHA = "#2E6B8F", "#3F84AD", "#173A50"   # camisa do adulto
JEANS, JEANS_LINHA = "#3D4F6B", "#1E2838"
SAP_A = "#2A2F36"
CABELO_A = "#3A2A20"
CAM_C, CAM_C_LINHA = "#6FD3B5", "#2F8C70"                         # camiseta da criança
BERM_C, BERM_C_LINHA = "#C9CED6", "#7E8794"
TENIS, TENIS_SOLA, TENIS_LINHA = "#F4F7FA", "#B8C2CC", "#6D7886"
CABELO_C = "#5A3B26"
ESCURO = "#1C2A38"

TH = 24.0                                                       # inclinação da calha (graus)
_C, _S = math.cos(math.radians(TH)), math.sin(math.radians(TH))
LIP, BASE_CALHA = -22.0, 36.0                                   # borda e base da parede da frente (referencial da calha)
S_INI, S_FIM = -2200.0, 900.0
CHAO = S_FIM * _S + BASE_CALHA * _C                             # y do chão no mundo
V1, VL = 1.0, 0.25
V_DESCE = 300.0                                                 # px de calha por s de filme


def calha_mundo(s, y):
    return s * _C - y * _S, s * _S + y * _C


# ------------------------------------------------------------------ figuras (membros = traço redondo com contorno)
def membro(cv, pts, larg, cor, linha, a=255):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    for w, c in ((larg + 7, linha), (larg, cor)):
        pt = paint(c, a, "stroke", w)
        pt.setStrokeCap(skia.Paint.kRound_Cap); pt.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawPath(p, pt)


def ik(hx, hy, fx, fy, l1, l2, frente=True):
    dx, dy = fx - hx, fy - hy
    d = max(1.0, min(math.hypot(dx, dy), l1 + l2 - 0.5))
    fi = math.atan2(dy, dx)
    al = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1.0, 1.0))
    s = -1 if frente else 1
    return hx + l1 * math.cos(fi + s * al), hy + l1 * math.sin(fi + s * al)


def cabeca(cv, x, y, r, cabelo, pele, linha, rabo=False, curto=False):
    if rabo:                                                    # rabo de cavalo (criança)
        membro(cv, [(x - r * 0.7, y - r * 0.5), (x - r * 1.35, y - r * 0.1), (x - r * 1.45, y + r * 0.5)], r * 0.42,
               cabelo, lerpc(cabelo, "#000000", 0.4))
    cv.drawCircle(x, y, r + 3.5, paint(linha))
    cv.drawCircle(x, y, r, paint(pele))
    cab = skia.Path()
    cab.addArc(skia.Rect(x - r - 2, y - r - 3, x + r + 2, y + r + 1), 160 if not curto else 175, 225 if not curto else 195)
    cab.close()
    cv.drawPath(cab, paint(cabelo))
    cv.drawCircle(x + r * 0.88, y + r * 0.12, r * 0.16, paint(lerpc(pele, "#000000", 0.08)))   # orelha/nariz sugerido


def tronco(cv, p0, p1, larg, cor, linha, gola=None):
    """Tronco = cápsula de p0 (quadril) a p1 (ombro)."""
    membro(cv, [p0, p1], larg, cor, linha)
    if gola:
        cv.drawCircle(p1[0], p1[1] - larg * 0.18, larg * 0.22, paint(gola))


def tenis(cv, x, y, ang, sx, esc=1.0, a=255):
    """Tênis de perfil com o calcanhar em (x, y), bico para +x; `sx` <1 = pé virando (escala horizontal)."""
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(sx * esc, esc)
    p = skia.Path()
    p.moveTo(-10, -16); p.cubicTo(-16, -6, -14, 8, -8, 12); p.lineTo(40, 12)
    p.cubicTo(50, 12, 52, 2, 46, -2); p.cubicTo(36, -8, 22, -12, 12, -18); p.close()
    cv.drawPath(p, paint(TENIS, a))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    cv.drawRect(skia.Rect(-20, 5, 60, 14), paint(TENIS_SOLA, a))
    cv.drawLine(14, -12, 30, -4, paint("#8FC3F0", a, "stroke", 3))
    cv.restore()
    cv.drawPath(p, paint(TENIS_LINHA, a, "stroke", 3.2))
    cv.restore()


# ------------------------------------------------------------------ fita 1: adulto + criança no colo
D_ARRASTO = 62.0                                                # quanto o adulto anda depois que o pé prende
D_TOR = 0.5                                                     # s de filme da torção inteira


class Dupla:
    """Pose da dupla em função do tempo de filme (referencial da calha)."""

    def __init__(self, f_pega):
        self.f_pega = f_pega
        self.pe_preso = (130.0, 26.0)                            # pé da criança rel. ao quadril do adulto, no toque

    def sA(self, f):
        if f < self.f_pega:
            return V_DESCE * (f - self.f_pega)
        return D_ARRASTO * e_out(clamp((f - self.f_pega) / D_TOR))

    def torcao(self, f):
        return e_inout(clamp((f - self.f_pega - 0.12) / (D_TOR - 0.12)))

    def pe_crianca(self, f):
        """Pé da frente da criança no referencial da calha (absoluto)."""
        if f < self.f_pega:
            sa = self.sA(f)
            bal = 4 * math.sin(f * 9)                            # o pezinho balança um pouco antes de encostar
            return sa + self.pe_preso[0] + bal, self.pe_preso[1] - 4 + 4 * clamp((f - self.f_pega + 0.15) / 0.15)
        return self.pe_preso[0], self.pe_preso[1]


def desenha_dupla(cv, f, D, marca=None):
    """Desenha a dupla no referencial da calha. Devolve pontos-chave (referencial da calha)."""
    sa = D.sA(f)
    o = lambda x, y: (sa + x, y)
    hipA, joeA, peA = o(0, -16), o(125, -36), o(238, -22)
    ombA, cabA = o(-104, -178), o(-124, -232)
    hipC, ombC, cabC = o(90, -60), o(46, -146), o(38, -186)
    # adulto: braço e perna de trás (escuros)
    membro(cv, [o(-98, -168), o(-24, -108), o(84, -110)], 24, lerpc(CAM_A, ESCURO, 0.45), CAM_A_LINHA)
    membro(cv, [o(4, -18), o(120, -40), o(232, -28)], 30, lerpc(JEANS, ESCURO, 0.4), JEANS_LINHA)
    tronco(cv, hipA, ombA, 78, CAM_A, CAM_A_LINHA)
    cabeca(cv, cabA[0], cabA[1], 34, CABELO_A, PELE_A, PELE_A_LINHA, curto=True)
    membro(cv, [hipA, joeA, peA], 32, JEANS, JEANS_LINHA)
    tenis_ad = skia.Path()
    cv.save(); cv.translate(*peA); cv.rotate(-8)
    tenis_ad.addRRect(skia.RRect.MakeRectXY(skia.Rect(-14, -24, 46, 10), 12, 12))
    cv.drawPath(tenis_ad, paint(SAP_A)); cv.restore()
    # criança: perna de trás ao longo da perna do adulto
    membro(cv, [hipC, o(150, -66), o(196, -48)], 20, lerpc(PELE, ESCURO, 0.35), PELE_LINHA)
    membro(cv, [hipC, o(128, -62)], 26, lerpc(BERM_C, ESCURO, 0.35), BERM_C_LINHA)
    tronco(cv, hipC, ombC, 54, CAM_C, CAM_C_LINHA)
    cabeca(cv, cabC[0], cabC[1], 28, CABELO_C, PELE, PELE_LINHA, rabo=True)
    # braço da frente do adulto abraçando a criança
    membro(cv, [o(-96, -162), o(-14, -100), o(104, -98)], 25, CAM_A_CL, CAM_A_LINHA)
    cv.drawCircle(*o(108, -98), 13, paint(PELE_A)); cv.drawCircle(*o(108, -98), 13, paint(PELE_A_LINHA, 255, "stroke", 3))
    # braço da criança apoiado no braço do adulto
    membro(cv, [o(50, -134), o(80, -110), o(118, -106)], 16, PELE, PELE_LINHA)
    membro(cv, [o(50, -134), o(64, -122)], 22, CAM_C, CAM_C_LINHA)
    # parede da frente (cobre a parte de baixo dos corpos)
    parede(cv, sa - 600, sa + 700)
    # perna da frente da criança: coxa por cima da borda, canela na face da parede
    px, py = D.pe_crianca(f)
    kx, ky = ik(hipC[0], hipC[1], px, py, 64, 62, frente=True)
    membro(cv, [hipC, (kx, ky), (px, py)], 20, PELE, PELE_LINHA)
    membro(cv, [hipC, (lerp(hipC[0], kx, 0.62), lerp(hipC[1], ky, 0.62))], 27, BERM_C, BERM_C_LINHA)
    tor = D.torcao(f)
    tenis(cv, px - 4, py + 2, 28 * tor, lerp(1.0, 0.5, tor))     # o pé vira (encurta e gira), sem quebra
    return dict(pe=(px, py), joelho=(kx, ky), canela=((kx + px) / 2, (ky + py) / 2), hipA=hipA, ombA=ombA,
                hipC=hipC, ombC=ombC)


# ------------------------------------------------------------------ fita 2: a criança sozinha
D_FREIA = 0.28                                                  # s de filme até parar (só o peso dela)


class Sozinha:
    def __init__(self, f_pega):
        self.f_pega = f_pega
        self.pe_rel = (70.0, 20.0)

    def s(self, f):
        if f < self.f_pega:
            return V_DESCE * 0.9 * (f - self.f_pega)
        return 16.0 * e_out(clamp((f - self.f_pega) / D_FREIA))

    def pe(self, f):
        if f < self.f_pega:
            return self.s(f) + self.pe_rel[0], self.pe_rel[1]
        return self.pe_rel


def crianca_sentada(cv, sx_, pe_frente=None, lim=(S_INI, S_FIM)):
    """Criança sentada na calha com o quadril em (sx_, -20). `pe_frente`: pé da perna da frente (absoluto) por cima
    da borda; None = as duas pernas dentro da calha (descida segura)."""
    o = lambda x, y: (sx_ + x, y)
    hip, omb, cab = o(0, -24), o(-44, -108), o(-52, -148)
    membro(cv, [hip, o(58, -34), o(112, -24)], 20, lerpc(PELE, ESCURO, 0.35), PELE_LINHA)
    membro(cv, [hip, o(36, -30)], 26, lerpc(BERM_C, ESCURO, 0.35), BERM_C_LINHA)
    tronco(cv, hip, omb, 54, CAM_C, CAM_C_LINHA)
    cabeca(cv, cab[0], cab[1], 28, CABELO_C, PELE, PELE_LINHA, rabo=True)
    membro(cv, [o(-40, -96), o(-6, -66), o(34, -54)], 16, PELE, PELE_LINHA)   # mão no colo
    membro(cv, [o(-40, -96), o(-28, -84)], 22, CAM_C, CAM_C_LINHA)
    parede(cv, sx_ - 700, sx_ + 700, lim)
    if pe_frente is None:
        k, p = o(56, -40), o(108, -38)
        membro(cv, [hip, k, p], 20, PELE, PELE_LINHA)
        membro(cv, [hip, (lerp(hip[0], k[0], 0.62), lerp(hip[1], k[1], 0.62))], 27, BERM_C, BERM_C_LINHA)
        tenis(cv, p[0] - 4, p[1] + 2, -70, 1.0, 0.9)
        return dict(pe=p, hip=hip, omb=omb)
    px, py = pe_frente
    kx, ky = ik(hip[0], hip[1], px, py, 64, 62, frente=True)
    membro(cv, [hip, (kx, ky), (px, py)], 20, PELE, PELE_LINHA)
    membro(cv, [hip, (lerp(hip[0], kx, 0.62), lerp(hip[1], ky, 0.62))], 27, BERM_C, BERM_C_LINHA)
    tenis(cv, px - 4, py + 2, 0, 1.0)
    return dict(pe=(px, py), hip=hip, omb=omb, canela=((kx + px) / 2, (ky + py) / 2))


# ------------------------------------------------------------------ o escorregador
def fundo_calha(cv, s0, s1):
    """Fundo da calha (a parte de dentro, atrás das figuras)."""
    cv.drawRect(skia.Rect(s0, -46, s1, 0), paint(CALHA_ESC))
    cv.drawLine(s0, -46, s1, -46, paint(CALHA_CL, 200, "stroke", 5))


def parede(cv, s0, s1, lim=(S_INI, S_FIM)):
    s0, s1 = max(s0, lim[0]), min(s1, lim[1])
    r = skia.Rect(s0, LIP, s1, BASE_CALHA)
    cv.drawRect(r, paint(CALHA))
    cv.drawRect(skia.Rect(s0, LIP, s1, LIP + 9), paint(CALHA_CL))
    cv.drawRect(skia.Rect(s0, BASE_CALHA - 8, s1, BASE_CALHA), paint(CALHA_ESC))
    cv.drawLine(s0, LIP, s1, LIP, paint(CALHA_LINHA, 255, "stroke", 3))
    cv.drawLine(s0, BASE_CALHA, s1, BASE_CALHA, paint(CALHA_LINHA, 255, "stroke", 3))


def postes(cv, s0, s1):
    for k in range(-8, 4):
        s = k * 300.0
        if s < max(S_INI, s0) or s > min(S_FIM - 120, s1):
            continue
        x, y = calha_mundo(s, BASE_CALHA)
        cv.drawRect(skia.Rect(x - 11, y, x + 11, CHAO + 6), paint(POSTE))
        cv.drawRect(skia.Rect(x - 11, y, x - 4, CHAO + 6), paint("#C3CDD6"))
        cv.drawRect(skia.Rect(x - 11, y, x + 11, CHAO + 6), paint(POSTE_LINHA, 255, "stroke", 3))


def chao_parque(cv, x0, x1):
    cv.drawRect(skia.Rect(x0, CHAO, x1, CHAO + 900), paint(GRAMA))
    k = math.floor(x0 / 90)
    while k * 90 < x1:
        x = k * 90
        cv.drawLine(x, CHAO + 4, x + 6, CHAO - 10, paint(GRAMA_ESC, 255, "stroke", 4))
        cv.drawLine(x + 30, CHAO + 4, x + 33, CHAO - 7, paint(GRAMA_ESC, 255, "stroke", 4))
        k += 1
    cv.drawLine(x0, CHAO, x1, CHAO, paint("#6FA894", 170, "stroke", 3))


def arvores(cv, cam):
    """Árvores ao fundo (tela) com paralaxe lenta."""
    s, wx, wy, sx, sy = cam
    gy = sy + s * (CHAO - wy)
    off = (wx * 0.25) % 700
    for i in range(-1, 4):
        x = CENA.left() + i * 700 - off + 160
        for dx, dy, r in ((0, -250, 120), (-90, -190, 90), (95, -180, 95)):
            cv.drawCircle(x + dx, gy * 0.55 + 330 + dy, r, paint(ARV))
        cv.drawRect(skia.Rect(x - 16, gy * 0.55 + 300, x + 16, gy * 0.55 + 520), paint(ARV_ESC))


def mundo1(cv, f, D):
    sa = D.sA(f)
    x0, y0 = calha_mundo(sa, 0)
    chao_parque(cv, x0 - 1500, x0 + 1500)
    postes(cv, sa - 1200, sa + 1200)
    cv.save(); cv.rotate(TH)
    fundo_calha(cv, max(S_INI, sa - 900), min(S_FIM, sa + 900))
    J = desenha_dupla(cv, f, D)
    cv.restore()
    return J


def mundo2(cv, f, Z):
    s = Z.s(f)
    x0, _ = calha_mundo(s, 0)
    chao_parque(cv, x0 - 1500, x0 + 1500)
    postes(cv, s - 1200, s + 1200)
    cv.save(); cv.rotate(TH)
    fundo_calha(cv, max(S_INI, s - 900), min(S_FIM, s + 900))
    J = crianca_sentada(cv, s, Z.pe(f))
    cv.restore()
    return J


# ------------------------------------------------------------------ fita 3: escorregador baixo + adulto ao lado
P3 = (300.0, 760.0)                                             # topo da calha pequena (mundo da fita 3)
TH3, L3 = 30.0, 470.0
CHAO3 = P3[1] + L3 * math.sin(math.radians(TH3)) + 40


def adulto_em_pe(cv, x, chao, mao, a=255):
    """Adulto de pé, de frente para a calha (perfil para a esquerda), braço estendido até `mao`."""
    hip, omb, cab = (x, chao - 250), (x + 6, chao - 450), (x + 4, chao - 512)
    membro(cv, [hip, (x - 6, chao - 130), (x - 10, chao - 18)], 32, lerpc(JEANS, ESCURO, 0.4), JEANS_LINHA)
    membro(cv, [hip, (x + 14, chao - 130), (x + 18, chao - 18)], 34, JEANS, JEANS_LINHA)
    for xx in (x - 10, x + 18):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xx - 44, chao - 30, xx + 14, chao + 2), 12, 12), paint(SAP_A))
    tronco(cv, hip, omb, 86, CAM_A, CAM_A_LINHA)
    cabeca(cv, cab[0], cab[1], 38, CABELO_A, PELE_A, PELE_A_LINHA, curto=True)
    ex, ey = lerp(omb[0], mao[0], 0.45) + 10, lerp(omb[1], mao[1], 0.45) + 40
    membro(cv, [(omb[0] - 6, omb[1] + 14), (ex, ey), mao], 26, CAM_A_CL, CAM_A_LINHA)
    cv.drawCircle(mao[0], mao[1], 15, paint(PELE_A)); cv.drawCircle(mao[0], mao[1], 15, paint(PELE_A_LINHA, 255, "stroke", 3))


def mundo3(cv, f, T, t):
    cv.drawRect(skia.Rect(-400, CHAO3, 1500, CHAO3 + 900), paint(GRAMA))
    cv.drawLine(-400, CHAO3, 1500, CHAO3, paint("#6FA894", 170, "stroke", 3))
    u = e_inout(clamp((f - 0.2) / 3.0))                          # uma descida tranquila
    s = lerp(60, L3 - 110, u)
    # adulto atrás da calha, ao lado, com a mão perto (sem segurar)
    hx, hy = s + 20, -110                                         # perto do ombro dela, sem segurar
    th = math.radians(TH3)
    mx, my = P3[0] + hx * math.cos(th) - hy * math.sin(th), P3[1] + hx * math.sin(th) + hy * math.cos(th)
    XA = 690.0
    ox, oy = XA, CHAO3 - 436                                      # ombro do adulto
    d = math.hypot(mx - ox, my - oy)
    perto = clamp((330 - d) / 110)                               # longe: braço baixo, pronto; perto: a mão chega
    if d > 230:
        mx, my = ox + (mx - ox) * 230 / d, oy + (my - oy) * 230 / d
    mx, my = lerp(ox - 70, mx, perto), lerp(oy + 190, my, perto)
    adulto_em_pe(cv, XA, CHAO3, (mx, my))
    # escada e apoio
    cv.drawRect(skia.Rect(P3[0] - 70, P3[1] + 20, P3[0] - 54, CHAO3), paint(POSTE))
    cv.drawRect(skia.Rect(P3[0] - 6, P3[1] + 20, P3[0] + 10, CHAO3), paint(POSTE))
    for k in range(1, 5):
        yy = lerp(P3[1] + 40, CHAO3 - 20, k / 5)
        cv.drawLine(P3[0] - 62, yy, P3[0] + 2, yy, paint(POSTE, 255, "stroke", 8))
    cv.save(); cv.translate(*P3); cv.rotate(TH3)
    cv.drawRect(skia.Rect(-70, -46, L3 + 10, 0), paint(CALHA_ESC))
    crianca_sentada(cv, s, None, lim=(-70.0, L3 + 10))
    cv.restore()
    return (mx, my), s


# ------------------------------------------------------------------ o tempo do filme (3 fitas)
class Filme:
    """Fita 1: play (1×) -> volta -> lenta até "prende" -> congela -> lenta ("adulto" até a torção) -> congela.
    Fita 2 ("Sozinha", corte): lenta até parar -> congela. Fita 3 ("Melhor", corte): play até o fim."""

    def __init__(self, T):
        s = []
        t_vol = min(T["seguro"] + 0.35, T["camera"] - 0.4)
        a = V1 * t_vol
        self.f_tor = a - 0.35                                     # fim da torção (o 1× já passou por ela)
        f_pega = self.f_tor - D_TOR
        self.D = Dupla(f_pega)
        f_s = f_pega - VL * (T["encosta"] - T["camera"])
        f_pr = f_pega + VL * (T["prende1"] - T["encosta"]) * 0.6
        s.append((0.0, t_vol, "play", 0.0, a, None, 1))
        s.append((t_vol, T["camera"], "volta", a, f_s, "inout", 1))
        s.append((T["camera"], T["encosta"], "lenta", f_s, f_pega, None, 1))
        s.append((T["encosta"], T["prende1"], "lenta", f_pega, f_pr, "freia", 1))
        s.append((T["prende1"], T["adulto"], "congela", f_pr, f_pr, None, 1))
        t_tz = min(T["torce"] + 0.35, T["canela"])
        s.append((T["adulto"], t_tz, "lenta", f_pr, self.f_tor, None, 1))
        s.append((t_tz, T["sozinha1"], "congela", self.f_tor, self.f_tor, None, 1))
        # fita 2
        g_pega = 1.0
        g0 = g_pega - VL * (T["prende2"] - T["sozinha1"])
        g1 = g_pega + D_FREIA + 0.02
        t_g1 = min(T["prende2"] + (g1 - g_pega) / VL, T["peso2"])
        self.Z = Sozinha(g_pega)
        s.append((T["sozinha1"], T["prende2"], "lenta", g0, g_pega, None, 2))
        s.append((T["prende2"], t_g1, "lenta", g_pega, g1, "freia", 2))
        s.append((t_g1, T["melhor"], "congela", g1, g1, None, 2))
        fim = T["total"] + 2.0
        s.append((T["melhor"], fim, "play", 0.0, fim - T["melhor"], None, 3))
        self.segs = s
        self.t_vol, self.f_pega, self.t_tz, self.t_g1 = t_vol, f_pega, t_tz, t_g1

    def seg(self, t):
        for x in self.segs:
            if x[0] <= t < x[1]:
                return x
        return self.segs[-1] if t >= self.segs[-1][0] else self.segs[0]

    def tf(self, t):
        t0, t1, _, a, b, ease, _f = self.seg(t)
        k = prog(t, t0, t1)
        if ease == "inout":
            k = e_inout(k)
        elif ease == "freia":
            k = 2 * k - k * k
        return lerp(a, b, k)

    def tipo(self, t):
        return self.seg(t)[2]

    def fita(self, t):
        return self.seg(t)[6]

    def inicio_trecho(self, t):
        i = self.segs.index(self.seg(t))
        while i > 0 and self.segs[i - 1][2] == self.segs[i][2] and self.segs[i - 1][1] == self.segs[i][0]:
            i -= 1
        return self.segs[i][0]


def lento_k(t, T):
    return prog(t, T["camera"], T["camera"] + 0.18) * (1 - prog(t, T["melhor"] - 0.22, T["melhor"] - 0.02))


# ------------------------------------------------------------------ câmera (escala, x/y do mundo, x/y da tela)
def aplica(cv, cam):
    s, wx, wy, sx, sy = cam
    cv.translate(sx, sy); cv.scale(s, s); cv.translate(-wx, -wy)


def na_tela(cam, x, y):
    s, wx, wy, sx, sy = cam
    return sx + s * (x - wx), sy + s * (y - wy)


def _cm(sa, x, y):
    return calha_mundo(sa + x, y)


def camera(t, T, F):
    fita = F.fita(t)
    if fita == 3:
        return (1.05, 560.0, 900.0, 540.0, 800.0)
    if fita == 1:
        f = F.tf(t)
        sa = F.D.sA(f)
        gx, gy = _cm(sa, 60, -100)
        cam = (1.5, gx, gy, 520.0, 790.0)
        px, py = calha_mundo(*F.D.pe_crianca(f))
        pe_cam = (2.0, px, py, 540.0, 800.0)
        sa_t = F.D.sA(F.f_tor)
        k_ = _cm(sa_t, 110, -40)
        can_cam = (1.75, k_[0], k_[1], 540.0, 760.0)
        for t0, d, alvo, t_fim in ((T["olha"], 0.6, pe_cam, T["adulto"]), (T["torce"], 0.5, can_cam, 99.0)):
            k = e_inout(prog(t, t0, t0 + d)) * (1 - e_inout(prog(t, t_fim, t_fim + 0.5)))
            if k > 0:
                cam = _mist(cam, alvo, k)
        return cam
    f = F.tf(t)
    s = F.Z.s(f)
    gx, gy = _cm(s, 30, -80)
    cam = (1.7, gx, gy, 540.0, 800.0)
    px, py = calha_mundo(*F.Z.pe(f))
    k = e_inout(prog(t, T["prende2"] - 0.2, T["prende2"] + 0.4))
    return _mist(cam, (1.95, px - 30, py - 60, 540.0, 800.0), k) if k > 0 else cam


# ------------------------------------------------------------------ marcações
def seta_reta(cv, x0, y0, x1, y1, larg, cor, a):
    if a <= 0:
        return
    ang = math.atan2(y1 - y0, x1 - x0)
    ex, ey = x1 - math.cos(ang) * larg * 1.2, y1 - math.sin(ang) * larg * 1.2
    cv.drawLine(x0, y0, ex, ey, paint("#000000", int(110 * a), "stroke", larg + 8, blur=4))
    pt = paint(cor, int(255 * a), "stroke", larg); pt.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawLine(x0, y0, ex, ey, pt)
    ponta_seta(cv, x1 - math.cos(ang) * larg * 0.6, y1 - math.sin(ang) * larg * 0.6, ang, larg * 2.1, cor, a)


def seta_torcao(cv, cx, cy, rx, ry, k, a, t, giro=0.0):
    """Seta âmbar curva em volta da canela (um giro de ~300°, traçado até k), com o eixo maior girado `giro` graus
    (perpendicular à canela)."""
    if a <= 0 or k <= 0:
        return
    cv.save(); cv.translate(cx, cy); cv.rotate(giro); cx, cy = 0.0, 0.0
    p = skia.Path(); n = 40
    pts = []
    for i in range(n + 1):
        u = i / n
        ang = math.radians(200 + 290 * u)
        pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    cv.drawPath(p, _trim(paint("#000000", int(110 * a), "stroke", 16, blur=4), k))
    cv.drawPath(p, _trim(paint(AMBAR, int(255 * a), "stroke", 10), k))
    i = max(1, min(n, int(k * n)))
    (x0, y0), (x1, y1) = pts[i - 1], pts[i]
    ponta_seta(cv, x1, y1, math.atan2(y1 - y0, x1 - x0), 26, AMBAR, a)
    cv.restore()


def brilho_ambar(cv, x, y, r, a, t):
    if a <= 0:
        return
    pul = 0.8 + 0.2 * math.sin(t * 8)
    cv.drawCircle(x, y, r * pul, paint(AMBAR, int(120 * a), blur=18))


# ------------------------------------------------------------------ monitor
AMOSTRAS = {"play": (0.09, 4), "volta": (0.03, 3)}


def monitor(cv, t, T, F):
    tipo, fita = F.tipo(t), F.fita(t)
    cam = camera(t, T, F)
    if tipo == "volta":
        j = math.sin(t * 97) * 4 + math.sin(t * 41) * 3
        cam = (cam[0], cam[1], cam[2], cam[3] + j, cam[4])
    cv.save(); cv.clipRect(CENA, True)
    monitor_fundo(cv)
    if fita != 3:
        arvores(cv, cam)
    J = None
    if fita == 3:
        cv.save(); aplica(cv, cam)
        mao, s3 = mundo3(cv, F.tf(t), T, t)
        cv.restore()
    else:
        mundo = (lambda c, f: mundo1(c, f, F.D)) if fita == 1 else (lambda c, f: mundo2(c, f, F.Z))
        ams = [t]
        if tipo in AMOSTRAS and fita == 1:
            obt, n = AMOSTRAS[tipo]
            for i in range(1, n):
                tg = t - obt * i / (n - 1)
                if tg < 0 or F.tipo(tg) not in AMOSTRAS:
                    break
                ams.append(tg)
        for i, tg in enumerate(reversed(ams)):
            if i < len(ams) - 1:
                cv.saveLayer(CENA, _alfa(1.0 / (i + 2)))
            else:
                cv.save()
            aplica(cv, cam)
            J = mundo(cv, F.tf(tg))
            cv.restore()

    def tela(p):
        return na_tela(cam, *calha_mundo(*p))

    if fita == 1:
        f = F.tf(t)
        # "olha": bolinha dourada no tênis (a lenta o segue) até o congelamento
        a_pt = prog(t, T["olha"], T["olha"] + 0.2) * (1 - prog(t, T["prende1"] - 0.1, T["prende1"]))
        if a_pt > 0:
            x, y = tela((J["pe"][0] + 18, J["pe"][1]))
            ponto_ouro(cv, x, y, a_pt)
        k = t - T["encosta"]                                     # anel no toque do tênis na parede
        if 0 <= k < 0.9 and t < T["prende1"] + 0.3:
            x, y = tela((J["pe"][0] + 18, J["pe"][1]))
            r = lerp(18, 80, e_out(k / 0.9))
            cv.drawCircle(x, y, r, paint(OURO, int(255 * (1 - k / 0.9)), "stroke", 5))
        a_l = prog(t, T["lateral"] - 0.05, T["lateral"] + 0.2) * (1 - prog(t, T["adulto"] - 0.2, T["adulto"]))
        if a_l > 0:                                              # a face da parede acende perto do pé
            p0, p1 = tela((J["pe"][0] - 70, LIP + 4)), tela((J["pe"][0] + 110, LIP + 4))
            p2, p3 = tela((J["pe"][0] + 110, BASE_CALHA - 4)), tela((J["pe"][0] - 70, BASE_CALHA - 4))
            q = skia.Path(); q.moveTo(*p0); q.lineTo(*p1); q.lineTo(*p2); q.lineTo(*p3); q.close()
            cv.drawPath(q, paint(OURO, int(70 * a_l)))
            cv.drawPath(q, paint(OURO, int(255 * a_l), "stroke", 5))
        t0, t1 = T["prende1"] + 0.06, T["adulto"]                 # círculo no pé preso
        if t0 <= t < t1:
            x, y = tela((J["pe"][0] + 18, J["pe"][1]))
            circulo_mao(cv, x, y, 95, 80, prog(t, t0, t0 + 0.35), 1 - prog(t, t1 - 0.2, t1))
        a_p = prog(t, T["peso1"] - 0.1, T["peso1"] + 0.15) * (1 - prog(t, T["perninha"] - 0.2, T["perninha"]))
        if a_p > 0:                                              # todo o peso: seta grande nas costas do adulto
            cresce = e_back(prog(t, T["peso1"] - 0.1, T["peso1"] + 0.3))
            x0, y0 = tela((J["ombA"][0] - 60, -150))
            x1, y1 = tela((J["ombA"][0] - 60 + 300 * cresce, -150))
            seta_reta(cv, x0, y0, x1, y1, 26, OURO, a_p)
        a_t = prog(t, T["torce"] - 0.05, T["torce"] + 0.1) * (1 - prog(t, T["sozinha1"] - 0.2, T["sozinha1"]))
        if a_t > 0:                                              # a torção: seta âmbar curva em volta da canela
            cx, cy = tela(J["canela"])
            kx_, ky_ = tela(J["joelho"]); fx_, fy_ = tela(J["pe"])
            giro = math.degrees(math.atan2(fy_ - ky_, fx_ - kx_)) + 90
            brilho_ambar(cv, cx, cy, 60, 0.6 * a_t * prog(t, T["canela"] - 0.1, T["canela"] + 0.2), t)
            seta_torcao(cv, cx, cy, 56, 20, e_out(prog(t, T["torce"], T["torce"] + 0.5)), a_t, t, giro)
            a_c = prog(t, T["canela"] - 0.05, T["canela"] + 0.1)
            if a_c > 0:
                pt = paint(AMBAR, int(255 * a_c * (1 - prog(t, T["sozinha1"] - 0.2, T["sozinha1"]))), "stroke", 7)
                cv.drawCircle(cx, cy, 92, paint("#000000", int(90 * a_c), "stroke", 12, blur=4))
                cv.drawCircle(cx, cy, 92, pt)
    elif fita == 2:
        f = F.tf(t)
        k = t - T["prende2"]
        if 0 <= k < 0.9:
            x, y = tela((J["pe"][0] + 18, J["pe"][1]))
            r = lerp(18, 80, e_out(k / 0.9))
            cv.drawCircle(x, y, r, paint(OURO, int(255 * (1 - k / 0.9)), "stroke", 5))
        a_e = prog(t, T["empurra"] - 0.1, T["empurra"] + 0.15) * (1 - prog(t, T["melhor"] - 0.25, T["melhor"] - 0.05))
        if a_e > 0:                                              # só o peso dela: seta PEQUENA
            cresce = e_back(prog(t, T["empurra"] - 0.1, T["empurra"] + 0.3))
            x0, y0 = tela((J["omb"][0] - 50, -80))
            x1, y1 = tela((J["omb"][0] - 50 + 95 * cresce, -80))
            seta_reta(cv, x0, y0, x1, y1, 14, OURO, a_e)
    else:
        a_b = prog(t, T["brinquedo"] - 0.1, T["brinquedo"] + 0.2) * (1 - prog(t, T["voce"] - 0.2, T["voce"]))
        if a_b > 0:                                              # o escorregador da idade dela acende
            th = math.radians(TH3)
            def w(x, y):
                return na_tela(cam, P3[0] + x * math.cos(th) - y * math.sin(th), P3[1] + x * math.sin(th) + y * math.cos(th))
            q = skia.Path()
            for i, (x, y) in enumerate(((-70, -60), (L3 + 10, -60), (L3 + 10, BASE_CALHA + 8), (-70, BASE_CALHA + 8))):
                (q.moveTo if i == 0 else q.lineTo)(*w(x, y))
            q.close()
            cv.drawPath(q, paint(OURO, int(255 * a_b), "stroke", 7))
        a_v = prog(t, T["lado"] - 0.1, T["lado"] + 0.15) * (1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1))
        if a_v > 0:
            x, y = na_tela(cam, *mao)
            r = 40 + 8 * math.sin(t * 6)
            cv.drawCircle(x, y, r, paint(OURO, int(255 * a_v), "stroke", 6))
    if fita in (1, 2) and t >= T["perninha"] - 0.1:
        a_d = prog(t, T["perninha"] - 0.1, T["perninha"] + 0.2) * (1 - prog(t, T["melhor"] - 0.1, T["melhor"]))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CENA.left() + 18, CENA.bottom() - 64, CENA.left() + 362,
                                                     CENA.bottom() - 18), 12, 12), paint("#0B1824", int(190 * a_d)))
        texto(cv, "DESENHO ILUSTRATIVO", CENA.left() + 190, CENA.bottom() - 30, F_SEMI, 30, "#9CC0E0", int(230 * a_d))

    varredura(cv, t, lento_k(t, T))
    faixas_tracking(cv, t, 1.0 if tipo == "volta" else 0.0)
    if tipo == "volta":
        t0 = F.inicio_trecho(t)
        _setas(cv, 96, 410, (0.55 + 0.45 * (math.sin((t - t0) * 16) > -0.3)) * prog(t, t0, t0 + 0.06), 2.2, False)
    for t0, fo in ((T["prende1"], 1.0), (F.t_tz, 0.8), (F.t_g1, 0.6)):
        flash(cv, t, t0, fo)
    corte_fita(cv, t, T["sozinha1"])
    corte_fita(cv, t, T["melhor"])
    cv.restore()
    return cam


# ------------------------------------------------------------------ painel (relógio + velocidade)
HUD_X, HUD_Y = 786, 1166
POP_C = (CENA.right() - 175, CENA.top() + 100)


def _chip_hud_c(s):
    _, w, _ = chip_dim(s)
    return HUD_X + 50 + w / 2, HUD_Y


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
    if tipo == "congela":
        s = "0,25×" if lento_k(t, T) > 0 else "1×"
        chip_c(cv, s, *_chip_hud_c(s), a, dim=0.4)
        return
    s = "0,25×" if tipo == "lenta" else "1×"
    hx, hy = _chip_hud_c(s)
    k = t - t0
    if tipo == "lenta" and k < 0.75 and abs(t0 - T["camera"]) < 1e-6:
        cx, cy = POP_C
        if k < 0.32:
            chip_c(cv, s, cx, cy, a, esc=1.8 * e_back(clamp(k / 0.16)))
        else:
            v = e_inout(prog(k, 0.32, 0.75))
            chip_c(cv, s, lerp(cx, hx, v), lerp(cy, hy, v), a, esc=lerp(1.8, 1.0, v))
        return
    pop = 1 + 0.6 * (1 - e_out(prog(t, t0, t0 + 0.3))) if t0 > 0 else 1.0
    chip_c(cv, s, hx, hy, a, esc=pop)


# ------------------------------------------------------------------ quadro
Y_ROT = 312


def capa_ajustada(cv, t, t_sai, l1, l2):
    """capa() do cf_comum com a fonte reduzida quando a linha mais longa não cabe em 1000 px."""
    from .cf_alongamento import F_BLACK, larg_texto
    lmax = max(larg_texto(l1, F_BLACK, 78), larg_texto(l2, F_BLACK, 78))
    k = min(1.0, 990.0 / lmax)
    if k >= 1.0:
        return capa(cv, t, t_sai, l1, l2)
    cv.save(); cv.translate(540, 205); cv.scale(k, k); cv.translate(-540, -205)
    capa(cv, t, t_sai, l1, l2)
    cv.restore()


def quadro(cv, t, T, blocos, ep, F):
    fundo_cl(cv, t)
    monitor(cv, t, T, F)
    fim = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
    cantoneiras(cv, fim)
    painel(cv, t, T, F, fim)

    carimbo_ouro(cv, "PRENDEU", 540, Y_ROT, -3, T["prende1"], t, dur=T["adulto"] - T["prende1"] + 0.1)
    carimbo_ouro(cv, "TODO O PESO", 540, Y_ROT, -3, T["peso1"], t, dur=T["perninha"] - T["peso1"] + 0.1)
    carimbo_ouro(cv, "TORÇÃO NA CANELA", 540, Y_ROT, -3, T["canela"], t, dur=T["sozinha1"] - T["canela"] + 0.1)
    carimbo_ouro(cv, "SÓ O PESO DELA", 540, Y_ROT, -3, T["peso2"], t, dur=T["melhor"] - T["peso2"] + 0.1)
    carimbo_ouro(cv, "BRINQUEDO DA IDADE", 540, Y_ROT, -3, T["brinquedo"], t, dur=T["voce"] - T["brinquedo"] + 0.1)
    carimbo_ouro(cv, "VOCÊ DO LADO", 540, Y_ROT, -3, T["voce"], t, dur=T["manda"] - T["voce"])

    capa_ajustada(cv, t, F.t_vol - 0.1, ep["gancho"][0], ep["gancho"][1])
    selo_lenta(cv, lento_k(t, T) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE, nota=NOTA)


# ------------------------------------------------------------------ som
def sons(T, F):
    ev = [(0.05, "whoosh", 0.45), (1.2, "whoosh", 0.3), (2.4, "whoosh", 0.3),
          (F.t_vol, lambda: rebobinar(T["camera"] - F.t_vol), 0.9),
          (T["camera"], "pop", 0.55), (T["lenta"] + 0.05, "shimmer", 0.3), (T["olha"], "tick", 0.35),
          (T["encosta"], "tick", 0.55), (T["encosta"] + 0.04, "shimmer", 0.24), (T["lateral"], "ping", 0.3),
          (T["prende1"], congelar, 1.0),
          (T["adulto"], "whoosh", 0.4), (T["peso1"], "thump", 0.8),
          (T["torce"], "whoosh", 0.35), (F.t_tz, congelar, 0.8), (T["canela"], "thump", 0.5),
          (T["sozinha1"] - 0.02, chiado, 0.8), (T["prende2"], "tick", 0.5), (T["empurra"], "pop", 0.35),
          (T["peso2"], "thump", 0.5), (F.t_g1, congelar, 0.6),
          (T["melhor"] - 0.02, chiado, 0.8), (T["melhor"] + 0.4, "whoosh", 0.3),
          (T["brinquedo"], "shimmer", 0.4), (T["lado"], "ding", 0.45), (T["manda"] + 0.05, "whoosh", 0.5)]
    return [e for e in ev if e[0] < T["total"]]


def tempos_previa(T, F):
    return (0.0, 1.2, F.t_vol - 0.3, F.t_vol + 0.2, T["camera"] + 0.3, T["olha"] + 0.4, T["encosta"] + 0.2,
            T["lateral"] + 0.3, T["prende1"] + 0.4, T["adulto"] + 0.4, T["peso1"] + 0.4, T["torce"] + 0.3,
            T["canela"] + 0.4, T["quebrar"] + 0.3, T["sozinha1"] + 0.3, T["prende2"] + 0.3, T["empurra"] + 0.4,
            T["peso2"] + 0.4, T["melhor"] + 0.3, T["sozinha2"] + 0.3, T["brinquedo"] + 0.4, T["idade"] + 0.3,
            T["lado"] + 0.4, T["manda"] - 0.3, T["manda"] + 1.2, T["total"] - 1 / 30)


def render(ep, mp4, tmp, previa=False):
    roteiro = "\n".join(ep["roteiro"])
    voz_bruta, palavras = _voz.narrar(roteiro, _voz.RITMO_COMO_FUNCIONA, os.path.join(tmp, "voz"))
    voz_c, pal, tirado = comprimir(voz_bruta, palavras, respiro_cta=RESPIRO_CTA)
    pal = alinhar(pal, roteiro)
    T = ancoras(pal, ANCORAS)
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
