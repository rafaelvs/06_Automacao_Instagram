# -*- coding: utf-8 -*-
"""CÂMERA LENTA — parte 2 da ponta dos pés: "CALCANHAR NO CHÃO: / ENCOSTA OU NÃO?".

Continuação do piloto (cf_cameralenta_ponta_pes): o MESMO mundo (monitor de replay, pernas de criança pequena,
short de bolinhas, chão de estúdio / madeira / EVA, luz no vão sob o calcanhar, painel com cronômetro e
velocidade, selo CÂMERA LENTA só com a lentidão ligada). A diferença é a encenação: na parte 1 a criança
ANDAVA; aqui o teste é com ela PARADA, de pé e descalça.
  * fita 1 (estúdio): o passo na ponta passa em 1×, borrado ("Andou na ponta dos pés?").
  * corte de fita -> fita 2 (piso de madeira): a criança PARADA, na ponta; em câmera lenta o calcanhar desce
    devagar e a luz no vão vai diminuindo até SUMIR no "chão" (a luz some = encostou). Congela no "Encostou".
    A 1×, ela sobe na ponta e volta "de vez em quando" (duas subidas rápidas); bolo com 3 velas e o carimbo
    "ATÉ UNS 3 ANOS: COSTUMA SER FASE".
  * corte de fita -> fita 3 (tapete de EVA): parada, na ponta. Em câmera lenta o calcanhar TENTA descer (a seta
    desce e volta) e não desce: a luz no vão continua acesa; carimbo "NÃO DESCE PARADO" e congela.
    "Esse é o sinal": zoom na panturrilha; uma faixa dourada POR FORA, colada ao contorno de trás da perna
    (da panturrilha ao calcanhar), marca o tendão de forma ilustrativa; no "curto" ela se contrai (as
    setinhas apontam uma para a outra) e o calcanhar dá um puxãozinho para cima. Carimbo "SINAL".
  * "Depois dos três anos, só de um lado, ou se piorou": a cena escurece e entram 3 cartões, um por batida,
    sem texto (bolo com 3 velas; um pé na ponta com luz sob o calcanhar e o outro de sola inteira; o calcendário
    virando com o calcanhar subindo mais). "Leve para avaliação": estetoscópio e o carimbo.
Regras da série mantidas: selo e moldura âmbar só com a lentidão ligada; nada de ❚❚/barra/"PAUSA"/dígitos;
sem vermelho; pele lisa e OPACA (nada por dentro da perna: a faixa do tendão é desenhada POR FORA); sem rosto;
o pé que encosta não ganha cor de "certo" (a luz só some); nenhum texto além de `tela`, gancho e interface.

Maquinaria IMPORTADA do piloto (pernas, chão, efeitos de replay, relógio, chips, bolo, estetoscópio,
calendário, luz no vão, trilha e sons de fita, mix próprio). O tempo do filme (`Filme.tf`) só move o passo da
fita 1 e o ponteiro do cronômetro; nas fitas 2 e 3 a pose é presa às palavras-âncora. A narração nunca para.
"""
import math
import os

import numpy as np
import skia

from . import som, voz as _voz
from .base import FPS, codificar, previas as _previas
from .cf_alongamento import BG_OUT, CX, F_BLACK, OURO, clamp, e_back, e_inout, e_out, lerp, paint, prog
from .cf_comum import ancoras, capa, interface
from .cf_fratura_cola import alinhar, carimbo_ouro, comprimir, montar_blocos
from .cf_cameralenta_ponta_pes import (
    AMBAR, BOLA, CALC, CENA, FUNDO_CARTAO, HX0, L1, L2, OBTURADOR, P_CICLO, Pe, VEL, Y_CHAO, Y_TELA_CHAO,
    _alfa, _blit, _c, _img, _passo, _setas, _tornozelo, aplica, bolo, calendario, cantoneiras, chao, chip_c,
    chip_dim, chiado, circulo_mao, congelar, corte_fita, estetoscopio, faixa_chao, faixas_tracking, flash,
    fundo_cl, luz_vao, mixar_cl, monitor_fundo, na_tela, pernas, ponta_seta, profundidade, relogio, rot,
    selo_lenta, sombra_pe, sstep, varredura, _mist)
from .cf_cameralenta_ponta_pes import CAIXA_PERNAS, R_JOE, R_TOR, BOJO, joelho, _eixo

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "andou": ("andou", 1, False), "ponta1": ("ponta", 1, False), "faz": ("faz", 1, False),
    "teste": ("teste", 1, False), "parado1": ("parado", 1, False), "camera": ("câmera", 1, False),
    "lenta": ("lenta", 1, False), "descalco": ("descalço", 1, False), "calcanhar1": ("calcanhar", 1, False),
    "encosta": ("encosta", 1, False), "chao": ("chão", 1, False), "encostou": ("encostou", 1, False),
    "so1": ("só", 1, False), "ponta2": ("ponta", 2, False), "vez": ("vez", 1, False),
    "quando": ("quando", 1, False), "ate": ("até", 1, False), "tres1": ("três", 1, False),
    "costuma": ("costuma", 1, False), "fase": ("fase", 1, False), "agora": ("agora", 1, False),
    "repara": ("repara", 1, False), "calcanhar2": ("calcanhar", 2, False), "desce": ("desce", 1, False),
    "parado2": ("parado", 2, False), "esse": ("esse", 1, False), "sinal": ("sinal", 1, False),
    "tendao": ("tendão", 1, False), "curto": ("curto", 1, False), "depois": ("depois", 1, False),
    "tres2": ("três", 2, False), "lado": ("lado", 1, False), "piorou": ("piorou", 1, False),
    "leve": ("leve", 1, False), "avaliacao": ("avaliação", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"parado", "calcanhar", "encosta", "encostou", "fase", "desce", "sinal", "tendão", "curto",
            "lado", "piorou", "avaliação"}
RESPIRO_CTA = 1.6

V1 = 1.35                                                        # 1×: cadência de criança pequena (a do piloto)
T_ANDA = {"mas": -1.0, "fica": 1e9}                              # (não usado; mantido p/ leitura do piloto)
INC_PONTA = 30.0                                                 # pé na ponta, parado (graus)
INC_PONTA3 = 33.0


# ------------------------------------------------------------------ fitas e o tempo do filme
def fita(t, T):
    """1 = estúdio, andando; 2 = madeira, parada (encosta); 3 = EVA, parada (não desce)."""
    return 1 if t < T["faz"] else (2 if t < T["agora"] else 3)


class Filme:
    """Trechos do tempo do VÍDEO -> tipo (play / lenta / congela) e tempo do filme (cronômetro e passo).
    Fita 2: 1× parada -> 0,25× do "câmera" ao "encostou" (o calcanhar desce) -> congela -> 1× ("de vez em
    quando"). Fita 3: 1× -> 0,25× do "repara" ao "parado" -> congela até o "depois" -> 1×."""

    def __init__(self, T):
        VL = 0.25 * V1
        s = []
        a = 0.0
        def add(t0, t1, tipo, v):
            nonlocal a
            b = a + v * (t1 - t0)
            s.append((t0, t1, tipo, a, b)); a = b
        add(0.0, T["faz"], "play", V1)
        add(T["faz"], T["camera"], "play", V1)
        add(T["camera"], T["encostou"], "lenta", VL)
        add(T["encostou"], T["so1"], "congela", 0)
        add(T["so1"], T["agora"], "play", V1)
        add(T["agora"], T["repara"], "play", V1)
        add(T["repara"], T["parado2"] + 0.15, "lenta", VL)
        add(T["parado2"] + 0.15, T["depois"], "congela", 0)
        add(T["depois"], T["total"] + 2.0, "play", V1)
        self.segs = s

    def seg(self, t):
        for x in self.segs:
            if x[0] <= t < x[1]:
                return x
        return self.segs[-1] if t >= self.segs[-1][0] else self.segs[0]

    def tf(self, t):
        t0, t1, _, a, b = self.seg(t)
        return lerp(a, b, prog(t, t0, t1))

    def tipo(self, t):
        return self.seg(t)[2]

    def inicio_trecho(self, t):
        i = self.segs.index(self.seg(t))
        while i > 0 and self.segs[i - 1][2] == self.segs[i][2] and self.segs[i - 1][1] == self.segs[i][0]:
            i -= 1
        return self.segs[i][0]


def lento_k(t, T):
    """Selo e moldura âmbar: só da desaceleração até o fim do congelamento que fecha cada câmera lenta."""
    return max(prog(t, T["camera"], T["camera"] + 0.18) * (1 - prog(t, T["so1"] - 0.22, T["so1"] - 0.02)),
               prog(t, T["repara"], T["repara"] + 0.18) * (1 - prog(t, T["depois"] - 0.22, T["depois"] - 0.02)))


# ------------------------------------------------------------------ poses
def pose_anda(tf):
    """Fita 1: o passo do piloto, na ponta (os dois pés)."""
    pes = []
    for s0 in (0.0, 0.5):
        bx, by, inc, dedos, ch, k = _passo(tf / P_CICLO, s0, 1.0)
        ax, ay = _tornozelo(bx, by, inc)
        pes.append(Pe(ax, ay, inc, dedos, ch, k))
    return _quadril(pes)


def _quadril(pes):
    hy = Y_CHAO - 330
    for p in pes:
        dx = p.ax - HX0; lmax = L1 + L2 - 2
        if abs(dx) < lmax:
            hy = max(hy, p.ay - math.sqrt(lmax * lmax - dx * dx))
    return (HX0, hy), pes[0], pes[1]


XB_PERTO, XB_LONGE = HX0 + 16 + BOLA[0], HX0 - 30 + BOLA[0]     # bola do pé (no chão), parada
XB_LONGE3 = HX0 + 95 + BOLA[0]                                   # fita 3: o outro pé um passo À FRENTE (a borda de trás da perna de perto fica livre)


def pe_parado(xb, inc):
    """Pé com a bola PARADA no chão em `xb` e o calcanhar erguido `inc` graus (0 = sola inteira)."""
    r = rot(BOLA, inc)
    return Pe(xb - r[0], Y_CHAO - r[1], inc, 0.0, True, 0.3)


def inc_parado(t, T):
    """Inclinação do pé (os dois iguais) com a criança parada, presa às palavras."""
    f = fita(t, T)
    if f == 2:
        # na ponta até o "descalço"; desce devagar até encostar no "chão" (câmera lenta)
        v = INC_PONTA * (1 - sstep(prog(t, T["descalco"] - 0.1, T["chao"] + 0.12)))
        # "de vez em quando": sobe na ponta e volta, duas vezes, rápido (1×)
        for t0 in (T["ponta2"] - 0.05, T["quando"] - 0.05):
            k = t - t0
            if 0 <= k < 0.62:
                v = max(v, INC_PONTA * 0.95 * math.sin(math.pi * k / 0.62) ** 0.7)
        return v
    v = INC_PONTA3
    k = t - T["desce"]                                           # "desce": tenta descer, não desce
    if 0 <= k < 1.1:
        v -= 9.0 * math.sin(math.pi * clamp(k / 0.55)) * (1 if k < 0.55 else 0)
        if k >= 0.55:
            v += 2.5 * math.exp(-(k - 0.55) / 0.12) * math.sin((k - 0.55) * 40)
    k = t - T["curto"]                                           # "curto": a faixa contrai e puxa o calcanhar
    if k >= 0:
        v += 4.0 * e_out(clamp(k / 0.25)) * (1 - prog(t, T["depois"] - 0.3, T["depois"]))
    return v


def pose_parado(t, T, inc=None, inc_longe=None):
    i = inc_parado(t, T) if inc is None else inc
    il = i if inc_longe is None else inc_longe
    xl = XB_LONGE3 if fita(t, T) == 3 else XB_LONGE
    return _quadril([pe_parado(XB_PERTO, i), pe_parado(xl, il)])


def pose(t, T, F):
    if fita(t, T) == 1:
        return pose_anda(F.tf(t))
    return pose_parado(t, T)


# ------------------------------------------------------------------ câmera
BASE = (1.95, HX0 + 10, Y_CHAO, 540, Y_TELA_CHAO)
PARADA = (1.62, HX0 + 5, Y_CHAO, 540, Y_TELA_CHAO - 10)          # criança inteira (cintura a pés)
PES = (2.7, HX0 + 30, Y_CHAO - 40, 540, 940)                     # zoom nos pés (luz no vão)
PANT = (2.1, HX0 + 10, Y_CHAO - 125, 560, 820)                   # panturrilha + calcanhar (tendão)


def camera(t, T):
    cam = BASE
    passos = ((T["faz"], 0.02, PARADA), (T["camera"], 0.7, PES), (T["so1"], 0.5, PARADA),
              (T["agora"], 0.02, PARADA), (T["repara"], 0.6, PES), (T["esse"], 0.6, PANT),
              (T["depois"] - 0.1, 0.5, PARADA))
    for t0, d, alvo in passos:
        k = e_inout(prog(t, t0, t0 + d))
        if k > 0:
            cam = _mist(cam, alvo, k)
    return cam


# ------------------------------------------------------------------ desenho
N_AMOSTRAS = 6


def pernas_borradas(cv, t, T, F, s):
    """1× da fita 1: média das poses dentro do obturador (o mesmo borrão do piloto)."""
    obt = OBTURADOR["play"]
    ams = [t]
    for i in range(1, N_AMOSTRAS):
        tg = t - obt * i / (N_AMOSTRAS - 1)
        if tg < 0 or fita(tg, T) != 1:
            break
        ams.append(tg)
    if len(ams) == 1:
        hip, perto, longe = pose_anda(F.tf(t))
        pernas(cv, hip, perto, longe, s)
        return
    cv.saveLayer(CAIXA_PERNAS, None)
    for k, tg in enumerate(reversed(ams)):
        hip, perto, longe = pose_anda(F.tf(tg))
        if k == 0:
            pernas(cv, hip, perto, longe, s)
        else:
            cv.saveLayer(CAIXA_PERNAS, _alfa(1.0 / (k + 1)))
            pernas(cv, hip, perto, longe, s)
            cv.restore()
    cv.restore()


def a_luz(t, T):
    """Luz no vão: fita 2 acesa até o calcanhar encostar (some com a altura do vão); fita 3 acesa na lenta."""
    f = fita(t, T)
    if f == 2:
        return prog(t, T["camera"], T["camera"] + 0.25) * (1 - prog(t, T["chao"] - 0.05, T["chao"] + 0.12))
    if f == 3:
        return prog(t, T["repara"], T["repara"] + 0.25) * (1 - prog(t, T["esse"] + 0.2, T["esse"] + 0.5))
    return 0.0


def tendao_pts(hip, pe):
    """Contorno de trás da perna, da panturrilha ao calcanhar (por FORA da pele: a faixa cola na borda)."""
    kx, ky = joelho(hip[0], hip[1], pe.ax, pe.ay)
    L, ux, uy, nx, ny = _eixo(kx, ky, pe.ax, pe.ay)
    pts = []
    for u in (0.42, 0.53, 0.64, 0.75, 0.86, 0.96):
        w = lerp(R_JOE + BOJO + 1, R_TOR * 1.05, sstep((u - 0.42) / 0.54)) + 1
        pts.append((kx + ux * u * L - nx * w, ky + uy * u * L - ny * w))
    pts.append(pe.ponto((-30.0, 4.0)))
    pts.append(pe.ponto((-32.0, 14.0)))
    return pts


def _curva(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        p.quadTo(pts[i][0], pts[i][1], mx, my)
    p.lineTo(*pts[-1])
    return p


def faixa_tendao(cv, t, T, hip, pe, s):
    """Faixa dourada por FORA, colada ao contorno de trás (panturrilha -> calcanhar): marcação ilustrativa
    do tendão. No "curto" ela pulsa e duas setas sobre ela apontam uma para a outra (encurta)."""
    a = prog(t, T["sinal"] - 0.1, T["sinal"] + 0.2) * (1 - prog(t, T["depois"] - 0.3, T["depois"] - 0.05))
    if a <= 0:
        return
    pts = tendao_pts(hip, pe)
    k = e_out(prog(t, T["sinal"] - 0.1, T["sinal"] + 0.45))
    p = _curva(pts)
    cont = clamp((t - T["curto"]) / 0.25) * (1 - prog(t, T["depois"] - 0.3, T["depois"]))
    pulso = 0.8 + 0.2 * math.sin(t * 9) if t >= T["curto"] else 1.0

    def tr(pt):
        if k < 0.999:
            pe_ = skia.TrimPathEffect.Make(0.0, max(0.002, k))
            if pe_ is not None:
                pt.setPathEffect(pe_)
        return pt
    cv.drawPath(p, tr(paint(OURO, int(120 * a * pulso), "stroke", 34.0 / s, blur=10.0 / s)))
    cv.drawPath(p, tr(paint("#0B1824", int(210 * a), "stroke", 19.0 / s)))
    cv.drawPath(p, tr(paint(OURO, int(255 * a), "stroke", 12.0 / s)))
    cv.drawPath(p, tr(paint("#FFF1C2", int(210 * a), "stroke", 3.0 / s)))
    if cont <= 0:
        return
    # "curto": duas setas SOBRE a faixa, uma em cada ponta, apontando para o meio (a faixa encurta)
    mx, my = pts[len(pts) // 2]
    vai = 0.08 * (0.5 + 0.5 * math.sin((t - T["curto"]) * 9)) * cont
    for ex, ey in (pts[0], pts[-1]):
        u = 0.1 + vai
        x, y = lerp(ex, mx, u), lerp(ey, my, u)
        ang = math.atan2(my - ey, mx - ex)
        cv.save(); cv.translate(x, y); cv.scale(1 / s, 1 / s)
        ponta_seta(cv, 0, 0, ang, 36, "#0B1824", a * cont)
        ponta_seta(cv, 0, 0, ang, 27, "#FFF1C2", a * cont)
        cv.restore()


def mundo(cv, t, T, F, cam):
    f = fita(t, T)
    s = cam[0]
    tf = F.tf(t)
    chao(cv, tf if f == 1 else 0.0, s, f)
    if f == 1:
        hip, perto, longe = pose_anda(tf)
        sombra_pe(cv, longe); sombra_pe(cv, perto)
        pernas_borradas(cv, t, T, F, s)
        return hip, perto, longe
    hip, perto, longe = pose_parado(t, T)
    sombra_pe(cv, longe); sombra_pe(cv, perto)
    al = a_luz(t, T)
    vao = clamp((Y_CHAO - perto.calcanhar()[1] - 6) / 18)       # a luz encolhe com o vão
    pernas(cv, hip, perto, longe, s, entre=(lambda: luz_vao(cv, t, T, perto, al * vao, s)) if al * vao > 0 else None)
    faixa_tendao(cv, t, T, hip, perto, s)
    return hip, perto, longe


def monitor(cv, t, T, F, limpo=False):
    tipo = F.tipo(t)
    f = fita(t, T)
    cam = camera(t, T)
    for tc in (T["faz"], T["agora"]):
        if 0 <= t - tc < 0.18 and not limpo:
            j = 40 * math.sin((t - tc) * 140) * (1 - (t - tc) / 0.18)
            cam = (cam[0], cam[1], cam[2], cam[3] + j, cam[4] - j * 0.3)
    _, gy = na_tela(cam, 0, Y_CHAO)
    cv.save(); cv.clipRect(CENA, True)
    monitor_fundo(cv)
    if f == 1:
        faixa_chao(cv, gy)
    cv.save(); aplica(cv, cam)
    hip, perto, longe = mundo(cv, t, T, F, cam)
    cv.restore()
    if f != 1:
        profundidade(cv, gy)

    # "encosta?": o círculo do comentarista no vão do calcanhar, até ele encostar
    for t0, t1 in ((T["calcanhar1"], T["encostou"] + 0.4), (T["calcanhar2"], T["esse"] + 0.1)):
        if t0 <= t < t1:
            hx, hy = na_tela(cam, *perto.calcanhar())
            ry = max(26, (gy - hy) / 2 + 30)
            circulo_mao(cv, hx + 40, (hy + gy) / 2, 82, ry, prog(t, t0, t0 + 0.35), 1 - prog(t, t1 - 0.25, t1 - 0.02))

    # "encostou": anel BRANCO e neutro no chão sob o calcanhar (contato; sem cor de "certo")
    k = t - T["chao"] - 0.1
    if 0 <= k < 0.7:
        hx, _ = na_tela(cam, *perto.calcanhar())
        rx = lerp(16, 80, e_out(k / 0.7))
        cv.drawOval(skia.Rect(hx - rx + 10, gy - rx * 0.18, hx + rx + 10, gy + rx * 0.18),
                    paint("#FFFFFF", int(200 * (1 - k / 0.7)), "stroke", 4))

    # "desce": a seta tenta descer e volta (o calcanhar não desce)
    a_s = prog(t, T["desce"] - 0.05, T["desce"] + 0.1) * (1 - prog(t, T["esse"] - 0.25, T["esse"] - 0.02))
    if a_s > 0:
        hx, hy = na_tela(cam, *perto.calcanhar())
        kk = t - T["desce"]
        ida = e_out(clamp(kk / 0.3)); volta = 0.45 * sstep((kk - 0.35) / 0.3)
        xa, ya = hx - 58, hy - 170
        y1 = ya + 60 + (gy - 18 - ya - 60) * (ida - volta)
        pt = paint("#FFFFFF", int(255 * a_s), "stroke", 9); pt.setPathEffect(skia.DashPathEffect.Make([20, 12], -t * 40))
        cv.drawLine(xa, ya, xa, y1 - 14, paint("#000000", int(90 * a_s), "stroke", 15, blur=3))
        cv.drawLine(xa, ya, xa, y1 - 14, pt)
        ponta_seta(cv, xa, y1, math.pi / 2, 34, "#FFFFFF", a_s)

    # bolo (fita 2, "até uns três anos"): preso à tela, as 3 velas acendem juntas no "três"
    a_b = prog(t, T["ate"] - 0.1, T["ate"] + 0.1) * (1 - prog(t, T["agora"] - 0.25, T["agora"] - 0.02))
    if a_b > 0:
        velas = [prog(t, T["tres1"] - 0.06 + 0.03 * i, T["tres1"] + 0.14 + 0.03 * i) for i in range(3)]
        chamas = [prog(t, T["tres1"] + 0.14 + 0.08 * i, T["tres1"] + 0.32 + 0.08 * i) for i in range(3)]
        x_b = 860 + 300 * (1 - e_out(prog(t, T["ate"] - 0.1, T["ate"] + 0.35)))
        bolo(cv, x_b, gy - 10, a_b, velas, chamas, t, esc=1.1)

    varredura(cv, t, lento_k(t, T), limpo)
    if not limpo:
        for t0, fo in ((T["encostou"], 1.0), (T["parado2"] + 0.15, 0.8), (T["depois"], 0.45)):
            flash(cv, t, t0, fo)
        corte_fita(cv, t, T["faz"]); corte_fita(cv, t, T["agora"])
    cv.restore()
    return cam, gy, hip, perto


# ------------------------------------------------------------------ painel (cronômetro + velocidade)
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
    if tipo == "congela":
        s = "0,25×" if lento_k(t, T) > 0 else "1×"
        chip_c(cv, s, *_chip_hud_c(s), a, dim=0.4)
        return
    s = "0,25×" if tipo == "lenta" else "1×"
    hx, hy = _chip_hud_c(s)
    k = t - t0
    if tipo == "lenta" and k < 0.75:                             # "0,25×" grande no canto, que desce ao painel
        cx, cy = POP_C
        if k < 0.32:
            chip_c(cv, s, cx, cy, a, esc=1.8 * e_back(clamp(k / 0.16)))
        else:
            v = e_inout(prog(k, 0.32, 0.75))
            chip_c(cv, s, lerp(cx, hx, v), lerp(cy, hy, v), a, esc=lerp(1.8, 1.0, v))
        return
    pop = 1 + 0.6 * (1 - e_out(prog(t, t0, t0 + 0.3))) if t0 > 0 else 1.0
    chip_c(cv, s, hx, hy, a, esc=pop)


# ------------------------------------------------------------------ cartões dos sinais (sem texto)
CW, CH = 292, 300


def _cartao(cv, i, ti, t, fim, desenha):
    k = prog(t, ti, ti + 0.32)
    esc = max(0.01, e_back(k))
    a = prog(t, ti, ti + 0.06) * fim
    if a <= 0:
        return
    cx, cy, giro = 540 + (i - 1) * 322, 820 + (1 - e_out(k)) * 50, (-3.5, 2.0, -2.0)[i]
    cv.save(); cv.translate(cx, cy); cv.rotate(giro * e_out(k)); cv.scale(esc, esc)
    borda = skia.RRect.MakeRectXY(skia.Rect(-CW / 2 - 9, -CH / 2 - 9, CW / 2 + 9, CH / 2 + 9), 14, 14)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-CW / 2 - 3, -CH / 2 + 1, CW / 2 + 15, CH / 2 + 19), 14, 14),
                 paint("#000000", int(110 * a), blur=12))
    cv.drawRRect(borda, paint("#F4F7FA", int(255 * a)))
    dentro = skia.RRect.MakeRectXY(skia.Rect(-CW / 2, -CH / 2, CW / 2, CH / 2), 8, 8)
    cv.save(); cv.clipRRect(dentro, True)
    cv.saveLayer(skia.Rect(-CW / 2, -CH / 2, CW / 2, CH / 2), _alfa(a))
    cv.drawRect(skia.Rect(-CW / 2, -CH / 2, CW / 2, CH / 2), paint("#17384C"))
    desenha(cv)
    cv.restore()
    cv.restore()
    brilho = 1 - prog(t, ti + 0.1, ti + 0.6)
    if brilho > 0:
        cv.drawRRect(borda, paint(OURO, int(255 * a * brilho), "stroke", 6))
    cv.restore()


def _mini_pernas(cv, t, inc_p, inc_l, luz_p, esc=0.78, dy=0.0):
    """Pernas paradas em miniatura (joelhos a pés), pés afastados, no referencial do cartão."""
    hip, perto, longe = _quadril([pe_parado(HX0 + 50 + BOLA[0], inc_p), pe_parado(HX0 - 75 + BOLA[0], inc_l)])
    cv.save(); cv.translate(0, CH / 2 - 52 + dy); cv.scale(esc, esc); cv.translate(-(HX0 + 30), -Y_CHAO)
    cv.drawRect(skia.Rect(HX0 - 400, Y_CHAO, HX0 + 400, Y_CHAO + 200), paint("#24465E"))
    cv.drawLine(HX0 - 400, Y_CHAO, HX0 + 400, Y_CHAO, paint("#CFE3F5", 220, "stroke", 5.0 / esc))
    sombra_pe(cv, longe); sombra_pe(cv, perto)
    pernas(cv, hip, perto, longe, esc, entre=(lambda: luz_vao(cv, t, None, perto, luz_p, esc)) if luz_p > 0 else None,
           claro=0.7)
    cv.restore()
    return hip, perto, longe


def cartoes(cv, t, T):
    if t < T["depois"] - 0.05:
        return
    fim = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
    if fim <= 0:
        return
    cv.save(); cv.clipRect(CENA, True)
    img = _img("escurece", CENA.width(), CENA.height(), lambda c: c.clear(_c(BG_OUT, 255)))
    _blit(cv, img, CENA.left(), CENA.top(), 0.8 * prog(t, T["depois"] - 0.05, T["depois"] + 0.25) * fim)

    def c_bolo(c):                                               # depois dos três anos
        bolo(c, 0, 92, 1.0, [1, 1, 1], [1, 1, 1], t, esc=1.25)

    def c_lado(c):                                               # só de um lado: um calcanhar erguido, o outro no chão
        # a perna de trás apoia a sola inteira; a da frente na ponta, com a luz no vão
        _mini_pernas(c, t, INC_PONTA3, 0.0, 1.0)

    def c_piorou(c):                                             # se piorou: o calendário vira e o calcanhar sobe mais
        kk = prog(t, T["piorou"], T["piorou"] + 1.0)
        inc = lerp(14, 40, sstep(kk))
        _mini_pernas(c, t, inc, inc, 0.9)
        calendario(c, -132, -CH / 2 + 14, t, T["piorou"], 1.0, esc=0.95, t_para=T["piorou"] + 1.0)
        a_ = clamp(kk * 3)
        c.drawLine(110, 40, 110, -60, paint(OURO, int(255 * a_), "stroke", 8))
        ponta_seta(c, 110, -64, -math.pi / 2, 26, OURO, a_)

    for i, (ti, fn) in enumerate(((T["tres2"], c_bolo), (T["lado"], c_lado), (T["piorou"], c_piorou))):
        if t >= ti:
            _cartao(cv, i, ti, t, fim, fn)
    a_e = prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.1) * fim
    if a_e > 0:
        estetoscopio(cv, 540, 1090, 1.2 * e_back(prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.2)), a_e)
    cv.restore()


# ------------------------------------------------------------------ quadro
Y_ROT = 312                                                      # rótulos ACIMA do monitor (sob o selo): não cobrem a perna


def quadro(cv, t, T, blocos, ep, F):
    fundo_cl(cv, t)
    cam, gy, hip, perto = monitor(cv, t, T, F)
    cartoes(cv, t, T)
    fim = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
    cantoneiras(cv, fim)
    painel(cv, t, T, F, fim)

    # rótulos (carimbos dourados, um por acontecimento)
    carimbo_ouro(cv, "ENCOSTA?", 540, Y_ROT, -4, T["encosta"], t, dur=T["encostou"] - T["encosta"] + 0.2)
    cv.save(); cv.translate(540, Y_ROT); cv.scale(0.8, 0.8)          # rótulo longo: 80% para caber no quadro
    carimbo_ouro(cv, "ATÉ UNS 3 ANOS: COSTUMA SER FASE", 0, 0, -3, T["tres1"] + 0.2, t, dur=T["agora"] - T["tres1"] - 0.2)
    cv.restore()
    carimbo_ouro(cv, "NÃO DESCE PARADO", 540, Y_ROT, -3, T["parado2"], t, dur=T["esse"] - T["parado2"] + 0.1)
    carimbo_ouro(cv, "SINAL", 540, Y_ROT, -5, T["sinal"], t, dur=T["depois"] - T["sinal"])
    carimbo_ouro(cv, "LEVE PARA AVALIAÇÃO", 540, Y_ROT, -3, T["leve"], t, dur=T["manda"] - T["leve"] - 0.1)

    capa(cv, t, T["faz"], ep["gancho"][0], ep["gancho"][1])
    selo_lenta(cv, lento_k(t, T) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som
def pisadas(T, F):
    out, ant, x = [], None, 0.0
    while x < T["faz"]:
        tf = F.tf(x)
        if ant is not None:
            for s0, g in ((0.0, 1.0), (0.5, 0.7)):
                if math.floor(tf - s0) > math.floor(ant - s0):
                    out.append((x, "click", 0.5 * g))
        ant = tf; x += 1 / 240
    return out


def sons(T, F):
    ev = pisadas(T, F)
    ev += [(T["faz"] - 0.02, chiado, 0.7), (T["faz"] + 0.06, "whoosh", 0.4),
           (T["camera"], "pop", 0.55), (T["lenta"] + 0.05, "shimmer", 0.3),
           (T["encosta"], "pop", 0.5), (T["chao"] + 0.1, "thump", 0.45),
           (T["encostou"], congelar, 1.0),
           (T["ponta2"], "tick", 0.4), (T["quando"], "tick", 0.4),
           (T["ate"], "whoosh", 0.35)]
    ev += [(T["tres1"] - 0.06 + 0.03 * i, "pop", 0.45) for i in range(3)]
    ev += [(T["tres1"] + 0.2, "thump", 0.8),
           (T["agora"] - 0.02, chiado, 0.7), (T["repara"], "pop", 0.55), (T["repara"] + 0.05, "shimmer", 0.3),
           (T["desce"], "whoosh", 0.3), (T["desce"] + 0.55, "thump", 0.35),
           (T["parado2"], "thump", 0.8), (T["parado2"] + 0.15, congelar, 0.85),
           (T["esse"], "whoosh", 0.35), (T["sinal"], "thump", 0.7), (T["sinal"] + 0.05, "shimmer", 0.3),
           (T["curto"], "tick", 0.5),
           (T["depois"], "whoosh", 0.4)]
    ev += [(ti, "tick", 0.55) for ti in (T["tres2"], T["lado"], T["piorou"])]
    ev += [(ti + 0.02, "pop", 0.35) for ti in (T["tres2"], T["lado"], T["piorou"])]
    ev += [(T["piorou"] + 0.1 * i, "tick", 0.2) for i in range(8)]
    ev += [(T["leve"], "thump", 0.7), (T["avaliacao"], "ding", 0.45), (T["manda"] + 0.05, "whoosh", 0.5)]
    return [e for e in ev if e[0] < T["total"]]


def tempos_previa(T, F):
    return (0.0, 0.6, T["ponta1"] + 0.2, T["faz"] + 0.1, T["parado1"] + 0.2, T["camera"] + 0.2,
            T["camera"] + 0.6, T["descalco"] + 0.3, T["encosta"] + 0.2, T["chao"] + 0.05, T["chao"] + 0.3,
            T["encostou"] + 0.2, T["ponta2"] + 0.25, T["quando"] + 0.3, T["tres1"] + 0.5, T["fase"] + 0.2,
            T["agora"] + 0.1, T["repara"] + 0.4, T["desce"] + 0.25, T["desce"] + 0.7, T["parado2"] + 0.3,
            T["esse"] + 0.4, T["sinal"] + 0.4, T["curto"] + 0.3, T["depois"] + 0.3, T["tres2"] + 0.4,
            T["lado"] + 0.3, T["piorou"] + 0.6, T["leve"] + 0.3, T["avaliacao"] + 0.4, T["manda"] - 0.3,
            T["manda"] + 1.2, T["total"] - 1 / 30)


# ------------------------------------------------------------------ entrada única (mix próprio, como no piloto)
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
