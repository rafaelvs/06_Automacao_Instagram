# -*- coding: utf-8 -*-
"""CÂMERA LENTA — "DEPOIS DO FUTEBOL: / OLHA O PASSO." (doença de Sever).

Mesma mecânica de replay da série (cf_cameralenta_ponta_pes): o passo passa em 1× (borrado), a fita VOLTA, é
revista em CÂMERA LENTA e CONGELA no detalhe. Aqui o personagem é um menino MAIOR (8 a 13 anos): pernas mais
longas, short de futebol, meião listrado até o joelho e chuteira de travas, saindo do gramado (faixas de grama
cortada, linha branca, bola).
  * 1×: ele sai do treino pisando na ponta (borrado). "De novo": ◀◀. "Câmera lenta": 0,25×, o pé pousa pela
    PONTA e a luz acende no vão sob o calcanhar (ele evita apoiar); congela no "calcanhar" -> "EVITA O
    CALCANHAR".
  * "Entre os oito e os treze anos": o passo volta a 1× e o carimbo "8 A 13 ANOS".
  * "placa de crescimento do calcanhar inflamada": o monitor vira um ESQUEMA de raio-x (desenho, não exame:
    "ESQUEMA ILUSTRATIVO" no canto): canela, tálus, calcâneo e o núcleo de trás do calcâneo; a placa de
    crescimento entre eles é traçada em dourado no "crescimento", pulsa em âmbar no "inflamada" (sem vermelho)
    e o tendão de Aquiles, que puxa ali, acende de leve. Carimbo "DOENÇA DE SEVER".
  * "ajuste do treino, alongamento e calçado adequado": 3 cartões sem texto, um por palavra (cone + mostrador
    que baixa; perna alongando a panturrilha na parede; chuteira com o apoio do calcanhar aceso).
  * "Não precisa parar tudo": o replay volta a 1× com a bola rolando junto (ele segue com a bola) e o carimbo
    "AJUSTE, NÃO PARADA". "dor que piora ou não passa": brilho âmbar no calcanhar que cresce e o calendário
    virando; "avaliação": estetoscópio.
Regras da série: selo e moldura âmbar SÓ com a lentidão ligada; nada de ❚❚/barra/"PAUSA"/dígitos; sem vermelho;
pele lisa e opaca; sem rosto; nenhum texto além de `tela`, gancho e interface. Sem antes e depois: o menino segue
na ponta até o fim (o vídeo não promete melhora).

Maquinaria IMPORTADA do piloto (efeitos de replay, relógio, chips, calendário, estetoscópio, sons de fita, mix
próprio) e a bola do cf_osgood_sever. As pernas do menino maior são desenhadas aqui.
"""
import math
import os

import numpy as np
import skia

from . import som, voz as _voz
from .base import FPS, codificar, previas as _previas
from .cf_alongamento import (BG_OUT, F_BLACK, F_SEMI, OURO, clamp, e_back, e_inout, e_out, lerp, lerpc, paint,
                             prog, texto)
from .cf_comum import ancoras, capa, interface
from .cf_fratura_cola import alinhar, carimbo_ouro, comprimir, montar_blocos
from .cf_cameralenta_ponta_pes import (
    AMBAR, CENA, FUNDO_CARTAO, _alfa, _blit, _c, _img, _setas, _uniao, calendario, cantoneiras, chip_c, chip_dim,
    circulo_mao, congelar, estetoscopio, faixas_tracking, flash, fundo_cl, mixar_cl, monitor_fundo, ponta_seta,
    profundidade, rebobinar, relogio, rot, selo_lenta, sstep, varredura, _mist, ponto_ouro)
from .cf_osgood_sever import bola

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "saiu": ("saiu", 1, False), "treino1": ("treino", 1, False), "pisando": ("pisando", 1, False),
    "ponta": ("ponta", 1, False), "novo": ("novo", 1, False), "camera": ("câmera", 1, False),
    "lenta": ("lenta", 1, False), "repara": ("repara", 1, False), "evita": ("evita", 1, False),
    "apoiar": ("apoiar", 1, False), "calcanhar1": ("calcanhar", 1, False), "entre": ("entre", 1, False),
    "oito": ("oito", 1, False), "treze": ("treze", 1, False), "comum": ("comum", 1, False),
    "placa": ("placa", 1, False), "crescimento": ("crescimento", 1, False),
    "calcanhar2": ("calcanhar", 2, False), "inflamada": ("inflamada", 1, False), "doenca": ("doença", 1, False),
    "sever": ("sever", 1, False), "costuma": ("costuma", 1, False), "ajuste": ("ajuste", 1, False),
    "alongamento": ("alongamento", 1, False), "calcado": ("calçado", 1, False), "nao1": ("não", 1, False),
    "parar": ("parar", 1, False), "tudo": ("tudo", 1, False), "dor": ("dor", 1, False),
    "piora": ("piora", 1, False), "passa": ("passa", 1, False), "avaliacao": ("avaliação", 1, False),
    "manda": ("manda", 1, False),
}
DESTAQUE = {"ponta", "evita", "calcanhar", "oito", "treze", "placa", "crescimento", "inflamada", "sever",
            "ajuste", "alongamento", "calçado", "parar", "piora", "passa", "avaliação"}
RESPIRO_CTA = 1.6

# ------------------------------------------------------------------ paleta (sem vermelho)
PELE, PELE_LINHA = "#E2A585", "#A8664D"
SHORT, SHORT_CL, SHORT_LINHA = "#24508A", "#3B6FB5", "#132C4D"
MEIAO, MEIAO_LISTRA, MEIAO_LINHA = "#F2F5F8", "#2E9C92", "#8D9CAB"
CHUT, CHUT_CL, CHUT_LINHA, TRAVA = "#1E2733", "#36475C", "#0C1118", "#AEB8C3"
GRAMA = ("#3F8F4B", "#367F42")
GRAMA_ESC = "#2A6534"

# ------------------------------------------------------------------ mundo: menino de 8 a 13 anos
Y_CHAO, HX0 = 1000, 540
Y_TELA_CHAO = 1110
L1, L2 = 188, 184
R_QUAD, R_JOE, R_TOR = 38, 27, 18
BOJO = 9.0
BOLA = (64.0, 48.0)                                              # ponto de apoio da frente da chuteira (ref. tornozelo)
CALC = (-24.0, 48.0)
P_CICLO, SD, FR, LIFT = 1.0, 0.6, 92.0, 46.0
VEL = 2 * FR / (SD * P_CICLO)
V1, VL, VR = 1.0, 0.25, 3.0


def _passo(fi, s0):
    """Passo na ponta (cópia adaptada do piloto, com pt = 1): -> (x da bola rel. ao quadril, altura, inclinação,
    no chão?)."""
    u = (fi - s0) % 1.0
    if u < SD:
        k = u / SD
        inc = lerp(34, 28, e_inout(k / 0.5)) if k < 0.5 else lerp(28, 52, ((k - 0.5) / 0.5) ** 2)
        return FR - 2 * FR * k, 0.0, inc, True
    w = (u - SD) / (1 - SD)
    inc = lerp(52, 22, e_inout(w / 0.5)) if w < 0.5 else lerp(22, 34, e_inout((w - 0.5) / 0.5))
    return lerp(-FR, FR, e_inout(w)), -LIFT * math.sin(math.pi * w), inc, False


class Pe:
    __slots__ = ("ax", "ay", "inc", "chao")

    def __init__(self, ax, ay, inc, chao):
        self.ax, self.ay, self.inc, self.chao = ax, ay, inc, chao

    def ponto(self, p):
        r = rot(p, self.inc)
        return self.ax + r[0], self.ay + r[1]

    def calcanhar(self):
        return self.ponto(CALC)

    def bola(self):
        return self.ponto(BOLA)


def pose(tf):
    pes = []
    for s0 in (0.0, 0.5):
        bx, by, inc, ch = _passo(tf / P_CICLO, s0)
        r = rot(BOLA, inc)
        pes.append(Pe(HX0 + bx - r[0], Y_CHAO + by - r[1], inc, ch))
    hy = Y_CHAO - 440
    for p in pes:
        dx = p.ax - HX0; lmax = L1 + L2 - 2
        if abs(dx) < lmax:
            hy = max(hy, p.ay - math.sqrt(lmax * lmax - dx * dx))
    return (HX0, hy), pes[0], pes[1]


# ------------------------------------------------------------------ desenho da perna (menino maior)
def joelho(hx, hy, ax, ay):
    dx, dy = ax - hx, ay - hy
    d = max(1.0, min(math.hypot(dx, dy), L1 + L2 - 0.5))
    fi = math.atan2(dy, dx)
    al = math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1.0, 1.0))
    return hx + L1 * math.cos(fi - al), hy + L1 * math.sin(fi - al)


def tubo(x0, y0, r0, x1, y1, r1):
    L = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    p = skia.Path()
    p.moveTo(x0 + nx * r0, y0 + ny * r0); p.lineTo(x1 + nx * r1, y1 + ny * r1)
    p.lineTo(x1 - nx * r1, y1 - ny * r1); p.lineTo(x0 - nx * r0, y0 - ny * r0); p.close()
    c0 = skia.Path(); c0.addCircle(x0, y0, r0)
    c1 = skia.Path(); c1.addCircle(x1, y1, r1)
    return _uniao(_uniao(p, c0), c1)


def _eixo(kx, ky, ax, ay):
    L = math.hypot(ax - kx, ay - ky) or 1.0
    ux, uy = (ax - kx) / L, (ay - ky) / L
    return L, ux, uy, uy, -ux


def canela(kx, ky, ax, ay):
    """Canela de menino: frente reta, panturrilha marcada atrás (lado -n)."""
    L, ux, uy, nx, ny = _eixo(kx, ky, ax, ay)

    def P(a, b):
        return kx + ux * a + nx * b, ky + uy * a + ny * b
    p = skia.Path()
    p.moveTo(*P(0, R_JOE))
    p.cubicTo(*P(0.4 * L, R_JOE * 0.85), *P(0.75 * L, R_TOR * 1.05), *P(L, R_TOR))
    p.lineTo(*P(L, -R_TOR))
    p.cubicTo(*P(0.78 * L, -R_TOR * 1.05), *P(0.5 * L, -(R_JOE + BOJO)), *P(0.3 * L, -(R_JOE + BOJO)))
    p.cubicTo(*P(0.14 * L, -(R_JOE + BOJO)), *P(0.03 * L, -R_JOE), *P(0, -R_JOE))
    p.close()
    c0 = skia.Path(); c0.addCircle(kx, ky, R_JOE)
    c1 = skia.Path(); c1.addCircle(ax, ay, R_TOR)
    return _uniao(_uniao(p, c0), c1), P, L


def _chuteira():
    """Chuteira de perfil (origem = tornozelo, x para a frente, y para baixo), sem marca."""
    p = skia.Path()
    p.moveTo(-20, -30)
    p.cubicTo(-34, -22, -38, 8, -34, 34)
    p.cubicTo(-33, 40, -28, 43, -22, 43)
    p.lineTo(72, 43)
    p.cubicTo(88, 43, 98, 38, 97, 28)
    p.cubicTo(95, 17, 72, 6, 44, -4)
    p.cubicTo(30, -10, 22, -22, 18, -32)
    p.cubicTo(6, -38, -10, -36, -20, -30)
    p.close()
    return p


CHUTEIRA = _chuteira()
TRAVAS = (-22, -6, 28, 50, 70)


def _mat(x, y, graus, esc=1.0):
    m = skia.Matrix(); m.setScale(esc, esc); m.postRotate(graus); m.postTranslate(x, y)
    return m


def chuteira(cv, pe, s, esc_cor=lambda c: c, a=1.0):
    m = _mat(pe.ax, pe.ay, pe.inc)
    cv.save(); cv.concat(m)
    al = int(255 * a)
    for x in TRAVAS:                                             # travas por baixo da sola
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 5, 40, x + 5, 50), 2.5, 2.5), paint(esc_cor(TRAVA), al))
    cv.drawPath(CHUTEIRA, paint(esc_cor(CHUT), al))
    cv.save(); cv.clipPath(CHUTEIRA, skia.ClipOp.kIntersect, True)
    cv.drawRect(skia.Rect(-60, 33, 110, 46), paint(esc_cor(CHUT_CL), al))                  # sola
    cv.drawLine(-8, -6, 40, 22, paint(esc_cor(MEIAO_LISTRA), al, "stroke", 7))             # faixa lateral (sem marca)
    cv.drawLine(46, 0, 70, 12, paint(esc_cor("#5A6B80"), al, "stroke", 3))                 # cadarço
    cv.drawLine(36, -4, 58, 8, paint(esc_cor("#5A6B80"), al, "stroke", 3))
    cv.restore()
    cv.drawPath(CHUTEIRA, paint(CHUT_LINHA, al, "stroke", 4.0 / s))
    cv.restore()


def sola_vao(pe):
    """Pontos da sola (da trava de trás à da frente), no mundo."""
    return [pe.ponto((x, 50.0)) for x in (-28, -10, 10, 30, 50, 66)]


def perna(cv, hip, pe, s, longe=False):
    hx, hy = hip
    kx, ky = joelho(hx, hy, pe.ax, pe.ay)
    can, P, L = canela(kx, ky, pe.ax, pe.ay)
    corpo = _uniao(tubo(hx, hy, R_QUAD, kx, ky, R_JOE), can)
    esc = (lambda c: lerpc(c, "#1B1512", 0.34)) if longe else (lambda c: c)
    cv.save(); cv.clipPath(corpo, skia.ClipOp.kIntersect, True)
    cv.drawPath(corpo, paint(esc(PELE)))
    for larg, cor in ((30, "#D99A7B"), (14, "#CC8C6E")):
        cv.drawPath(corpo, paint(esc(cor), 255, "stroke", larg))
    cv.drawLine(*P(0.12 * L, R_JOE * 0.5), *P(0.5 * L, R_JOE * 0.45), paint(esc("#EDBDA2"), 255, "stroke", 11))
    # meião: do tornozelo até logo abaixo do joelho
    mei = skia.Path()
    q = [P(0.22 * L, 80), P(L + 40, 80), P(L + 40, -80), P(0.22 * L, -80)]
    mei.moveTo(*q[0]); [mei.lineTo(*x) for x in q[1:]]; mei.close()
    cv.save(); cv.clipPath(mei, skia.ClipOp.kIntersect, True)
    cv.drawPath(corpo, paint(esc(MEIAO)))
    cv.drawPath(corpo, paint(esc("#D5DDE5"), 255, "stroke", 16))
    for u0, u1 in ((0.22, 0.27), (0.31, 0.35)):                  # duas listras no alto do meião
        b = skia.Path(); r = [P(u0 * L, 80), P(u1 * L, 80), P(u1 * L, -80), P(u0 * L, -80)]
        b.moveTo(*r[0]); [b.lineTo(*x) for x in r[1:]]; b.close()
        cv.drawPath(b, paint(esc(MEIAO_LISTRA)))
    cv.restore()
    cv.drawLine(*P(0.22 * L, 60), *P(0.22 * L, -60), paint(esc(MEIAO_LINHA), 255, "stroke", 3))
    cv.restore()
    cv.drawPath(corpo, paint(PELE_LINHA if not longe else "#5E3E30", 230, "stroke", 4.5 / s))
    chuteira(cv, pe, s, esc)
    return kx, ky


def manga(hip, joe):
    hx, hy = hip; kx, ky = joe
    L = math.hypot(kx - hx, ky - hy) or 1.0
    ux, uy = (kx - hx) / L, (ky - hy) / L; nx, ny = -uy, ux
    ex, ey = hx + ux * 96, hy + uy * 96
    p = skia.Path()
    p.moveTo(hx + nx * 52, hy + ny * 52); p.lineTo(ex + nx * 50, ey + ny * 50)
    p.lineTo(ex - nx * 50, ey - ny * 50); p.lineTo(hx - nx * 52, hy - ny * 52); p.close()
    c = skia.Path(); c.addCircle(hx, hy, 52)
    return _uniao(p, c), (ex, ey, ux, uy, nx, ny)


def pernas(cv, hip, perto, longe, s):
    hx, hy = hip
    kl = perna(cv, hip, longe, s, longe=True)
    m_l, _ = manga(hip, kl)
    cv.drawPath(m_l, paint(lerpc(SHORT, "#0A1520", 0.35)))
    cv.drawPath(m_l, paint(SHORT_LINHA, 230, "stroke", 4.0 / s))
    kp = perna(cv, hip, perto, s)
    m_p, (ex, ey, ux, uy, nx, ny) = manga(hip, kp)
    cint = skia.Path(); cint.addRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 70, hy - 90, hx + 62, hy + 30), 26, 26))
    sh = _uniao(cint, m_p)
    cv.drawPath(sh, paint("#000000", 50, blur=8))
    cv.drawPath(sh, paint(SHORT))
    cv.save(); cv.clipPath(sh, skia.ClipOp.kIntersect, True)
    cv.drawLine(hx - 4, hy - 90, ex - ux * 4, ey - uy * 4, paint("#FFFFFF", 235, "stroke", 9))   # friso lateral
    cv.drawLine(ex + nx * 60 - ux * 7, ey + ny * 60 - uy * 7, ex - nx * 60 - ux * 7, ey - ny * 60 - uy * 7,
                paint(SHORT_CL, 255, "stroke", 12))
    cv.drawRect(skia.Rect(hx - 80, hy - 92, hx + 80, hy - 70), paint(SHORT_CL))
    cv.restore()
    cv.drawPath(sh, paint(SHORT_LINHA, 230, "stroke", 4.4 / s))
    return kp


# ------------------------------------------------------------------ o tempo do filme
class Filme:
    """play (1×) -> volta ("De novo") -> lenta (0,25×; freia até parar no "calcanhar") -> congela -> play
    ("Entre") -> congela no esquema ("placa") -> play (cartões e o fim)."""

    def __init__(self, T):
        s = []
        t_toque = T["evita"] + 0.05                               # o pé de perto pousa pela ponta no "evita"
        a = V1 * T["novo"]
        s.append((0.0, T["novo"], "play", 0.0, a, None))
        voo = VL * (t_toque - T["camera"])
        n = round(a - 2.5 + voo)
        if n - voo < 0.3:
            n += 1
        tf_s = n - voo
        s.append((T["novo"], T["camera"], "volta", a, tf_s, "inout"))
        s.append((T["camera"], t_toque, "lenta", tf_s, n, None))
        tf_fz = n + VL * (T["calcanhar1"] - t_toque) / 2
        s.append((t_toque, T["calcanhar1"], "lenta", n, tf_fz, "freia"))
        s.append((T["calcanhar1"], T["entre"], "congela", tf_fz, tf_fz, None))
        tf_p = tf_fz + V1 * (T["placa"] - T["entre"])
        s.append((T["entre"], T["placa"], "play", tf_fz, tf_p, None))
        s.append((T["placa"], T["costuma"], "congela", tf_p, tf_p, None))
        fim = T["total"] + 2.0
        s.append((T["costuma"], fim, "play", tf_p, tf_p + V1 * (fim - T["costuma"]), None))
        self.segs = s
        self.t_toque, self.n_pouso, self.tf_fz = t_toque, n, tf_fz

    def seg(self, t):
        for x in self.segs:
            if x[0] <= t < x[1]:
                return x
        return self.segs[-1] if t >= self.segs[-1][0] else self.segs[0]

    def tf(self, t):
        t0, t1, _, a, b, ease = self.seg(t)
        k = prog(t, t0, t1)
        if ease == "inout":
            k = e_inout(k)
        elif ease == "freia":
            k = 2 * k - k * k
        return lerp(a, b, k)

    def tipo(self, t):
        return self.seg(t)[2]

    def inicio_trecho(self, t):
        i = self.segs.index(self.seg(t))
        while i > 0 and self.segs[i - 1][2] == self.segs[i][2] and self.segs[i - 1][1] == self.segs[i][0]:
            i -= 1
        return self.segs[i][0]


def lento_k(t, T):
    return prog(t, T["camera"], T["camera"] + 0.18) * (1 - prog(t, T["entre"] - 0.22, T["entre"] - 0.02))


# ------------------------------------------------------------------ câmera
BASE = (1.3, HX0 + 20, Y_CHAO, 540, Y_TELA_CHAO)
FIM = (1.22, HX0 + 70, Y_CHAO, 500, Y_TELA_CHAO)


def camera(t, T, F):
    cam = BASE
    hz = pose(F.tf_fz)[1].calcanhar()
    passos = ((T["camera"], 0.8, (1.75, HX0 + 40, Y_CHAO - 30, 540, Y_TELA_CHAO - 50)),
              (T["calcanhar1"], 0.13, (2.5, hz[0] + 20, (hz[1] + Y_CHAO) / 2, 540, 900)),
              (T["entre"], 0.5, BASE),
              (T["nao1"] - 0.3, 0.02, FIM))
    for t0, d, alvo in passos:
        k = e_inout(prog(t, t0, t0 + d))
        if k > 0:
            cam = _mist(cam, alvo, k)
    return cam


def aplica(cv, cam):
    s, wx, wy, sx, sy = cam
    cv.translate(sx, sy); cv.scale(s, s); cv.translate(-wx, -wy)


def na_tela(cam, x, y):
    s, wx, wy, sx, sy = cam
    return sx + s * (x - wx), sy + s * (y - wy)


# ------------------------------------------------------------------ gramado, bola, luz no vão
def gramado(cv, tf, s):
    G = VEL * tf
    x0, x1 = HX0 - 900, HX0 + 900
    larg = 150
    j = math.floor((x0 + G) / larg)
    while True:
        x = j * larg - G
        if x > x1:
            break
        cv.drawRect(skia.Rect(x, Y_CHAO, x + larg, Y_CHAO + 500), paint(GRAMA[j % 2]))
        j += 1
    cv.drawRect(skia.Rect(x0, Y_CHAO + 64, x1, Y_CHAO + 74), paint("#F2F5F8", 230))            # linha do campo
    tufos = skia.Path()                                          # tufinhos de grama na borda (correm com o chão)
    passo = 23.0
    x = x0 - (G % passo)
    i = 0
    while x < x1:
        h = 10 + 6 * ((i * 7) % 3)
        tufos.moveTo(x, Y_CHAO + 2); tufos.lineTo(x + 3, Y_CHAO - h)
        tufos.moveTo(x + 8, Y_CHAO + 2); tufos.lineTo(x + 12, Y_CHAO - h * 0.7)
        x += passo; i += 1
    cv.drawPath(tufos, paint(GRAMA_ESC, 255, "stroke", 3.2 / s))
    cv.drawLine(x0, Y_CHAO, x1, Y_CHAO, paint("#8FD39A", 160, "stroke", 3.0 / s))


def gol_fundo(cv, tf, gy):
    """Trave ao fundo (tela, com paralaxe lenta): só contorno claro e rede de linhas finas."""
    x = 260 - (VEL * tf * 0.25) % 1500
    if x < -400:
        x += 1500
    a = 70
    y0, y1 = gy - 470, gy - 40
    pt = paint("#DDE6EE", a, "stroke", 9)
    cv.drawLine(x, y1, x, y0, pt); cv.drawLine(x, y0, x + 330, y0, pt); cv.drawLine(x + 330, y0, x + 330, y1, pt)
    rede = skia.Path()
    for k in range(1, 9):
        rede.moveTo(x + 330 * k / 9, y0); rede.lineTo(x + 330 * k / 9, y1)
    for k in range(1, 8):
        yy = lerp(y0, y1, k / 8)
        rede.moveTo(x, yy); rede.lineTo(x + 330, yy)
    cv.drawPath(rede, paint("#DDE6EE", 28, "stroke", 2))


def sombra(cv, pe):
    xb, xc = pe.bola()[0], pe.calcanhar()[0]
    baixo = max(pe.ponto(p)[1] for p in (CALC, BOLA))
    a = clamp(1 - (Y_CHAO - baixo) / 80)
    if a <= 0:
        return
    cv.drawOval(skia.Rect(min(xb, xc) - 10, Y_CHAO - 6, max(xb, xc) + 30, Y_CHAO + 8), paint("#000000", int(90 * a), blur=6))


def luz(cv, t, pe, a, s):
    """Luz dourada no vão entre o calcanhar e o chão (desenhada ANTES da perna de perto; a chuteira cobre a sobra)."""
    if a <= 0 or not pe.chao:
        return
    if Y_CHAO - pe.calcanhar()[1] < 8:
        return
    pts = sola_vao(pe)
    p = skia.Path(); p.moveTo(pts[0][0], Y_CHAO)
    for x, y in pts:
        p.lineTo(x, min(y, Y_CHAO))
    p.lineTo(pts[-1][0], Y_CHAO); p.close()
    x0, x1 = pts[0][0], pts[-1][0]
    aa = a * (0.9 + 0.1 * math.sin(t * 7))

    def scr(pt):
        pt.setBlendMode(skia.BlendMode.kScreen)
        return pt
    cv.drawOval(skia.Rect(x0 - 10, Y_CHAO - 14, x1 + 10, Y_CHAO + 18), scr(paint(OURO, int(190 * aa), blur=10.0 / s)))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, pe.calcanhar()[1]), skia.Point(0, Y_CHAO)],
                                        [_c(OURO, int(50 * aa)), _c("#FFF3C4", int(255 * aa))])
    cv.drawPath(p, scr(paint(OURO, 255, blur=3.0 / s, shader=sh)))
    cv.drawLine(x0 - 10, Y_CHAO, x1 + 4, Y_CHAO, scr(paint("#FFF8E2", int(255 * aa), "stroke", 5.0 / s, blur=1.5 / s)))


def a_luz(t, T, F):
    return prog(t, F.t_toque, F.t_toque + 0.2) * (1 - prog(t, T["entre"] - 0.25, T["entre"]))


OBT = {"play": 0.09, "volta": 0.03}
CAIXA = skia.Rect(HX0 - 520, Y_CHAO - 700, HX0 + 520, Y_CHAO + 120)


def pernas_borradas(cv, t, F, s):
    obt = OBT[F.tipo(t)]
    ams = [t]
    for i in range(1, 6):
        tg = t - obt * i / 5
        if tg < 0 or F.tipo(tg) not in OBT:
            break
        ams.append(tg)
    cv.saveLayer(CAIXA, None)
    for k, tg in enumerate(reversed(ams)):
        hip, perto, longe = pose(F.tf(tg))
        if k == 0:
            pernas(cv, hip, perto, longe, s)
        else:
            cv.saveLayer(CAIXA, _alfa(1.0 / (k + 1)))
            pernas(cv, hip, perto, longe, s)
            cv.restore()
    cv.restore()


def bola_mundo(t, T, F):
    """-> (x, y, raio, giro) da bola no mundo. Início: parada no gramado, ficando para trás. Fim ("Não precisa
    parar"): rola à frente do pé de perto, acompanhando o menino."""
    tf = F.tf(t)
    r = 46.0
    if t < T["nao1"] - 0.3:
        x = HX0 + 330 - VEL * tf
        return x, Y_CHAO - r, r, -(x / r)
    tf0 = F.tf(T["nao1"] - 0.3)
    k = e_out(prog(t, T["nao1"] - 0.3, T["nao1"] + 0.3))
    x = lerp(HX0 + 900, HX0 + 190 + 18 * math.sin(tf * math.pi * 2), k)
    return x, Y_CHAO - r, r, (tf - tf0) * VEL / r


def mundo(cv, t, T, F, cam):
    tf = F.tf(t)
    s = cam[0]
    gramado(cv, tf, s)
    hip, perto, longe = pose(tf)
    sombra(cv, longe); sombra(cv, perto)
    bx, by, br, giro = bola_mundo(t, T, F)
    cv.drawOval(skia.Rect(bx - br, Y_CHAO - 6, bx + br, Y_CHAO + 8), paint("#000000", 80, blur=6))
    bola_cheia(cv, bx, by, br, giro)
    if F.tipo(t) in OBT:
        pernas_borradas(cv, t, F, s)
    else:
        al = a_luz(t, T, F)
        if al <= 0:
            pernas(cv, hip, perto, longe, s)
        else:
            _pernas_com_luz(cv, t, hip, perto, longe, s, al)
    # dor que piora: brilho âmbar no calcanhar de perto (sem vermelho), crescendo no "piora"
    ad = prog(t, T["dor"] - 0.05, T["dor"] + 0.2) * (1 - prog(t, T["manda"] - 0.5, T["manda"] - 0.2))
    if ad > 0:
        hx, hy = perto.ponto((-26.0, 26.0))
        cresce = 1 + 0.6 * e_out(prog(t, T["piora"], T["piora"] + 0.5))
        pul = 0.85 + 0.15 * math.sin(t * 8)
        cv.drawCircle(hx, hy, 34 * cresce * pul, paint(AMBAR, int(150 * ad), blur=16 / s))
        cv.drawCircle(hx, hy, 15 * cresce, paint("#FFE2A8", int(200 * ad), blur=5 / s))
    return hip, perto, longe


def _pernas_com_luz(cv, t, hip, perto, longe, s, al):
    """pernas() com a luz no vão desenhada entre a perna de trás e a da frente."""
    hx, hy = hip
    kl = perna(cv, hip, longe, s, longe=True)
    m_l, _ = manga(hip, kl)
    cv.drawPath(m_l, paint(lerpc(SHORT, "#0A1520", 0.35)))
    cv.drawPath(m_l, paint(SHORT_LINHA, 230, "stroke", 4.0 / s))
    luz(cv, t, perto, al, s)
    kp = perna(cv, hip, perto, s)
    m_p, (ex, ey, ux, uy, nx, ny) = manga(hip, kp)
    cint = skia.Path(); cint.addRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 70, hy - 90, hx + 62, hy + 30), 26, 26))
    sh = _uniao(cint, m_p)
    cv.drawPath(sh, paint(SHORT))
    cv.save(); cv.clipPath(sh, skia.ClipOp.kIntersect, True)
    cv.drawLine(hx - 4, hy - 90, ex - ux * 4, ey - uy * 4, paint("#FFFFFF", 235, "stroke", 9))
    cv.drawLine(ex + nx * 60 - ux * 7, ey + ny * 60 - uy * 7, ex - nx * 60 - ux * 7, ey - ny * 60 - uy * 7,
                paint(SHORT_CL, 255, "stroke", 12))
    cv.drawRect(skia.Rect(hx - 80, hy - 92, hx + 80, hy - 70), paint(SHORT_CL))
    cv.restore()
    cv.drawPath(sh, paint(SHORT_LINHA, 230, "stroke", 4.4 / s))


def bola_cheia(cv, x, y, r, giro):
    """Bola de futebol branca (a do cf_osgood_sever, sobre um disco branco)."""
    cv.drawCircle(x, y, r, paint("#F4F7FA"))
    cv.save(); cv.translate(x, y); cv.rotate(math.degrees(giro)); cv.translate(-x, -y)
    bola(cv, x, y, r, 1.0, larg=5)
    cv.restore()
    cv.drawCircle(x - r * 0.3, y - r * 0.35, r * 0.25, paint("#FFFFFF", 90, blur=6))


# ------------------------------------------------------------------ o esquema de raio-x (desenho, não exame)
def _ossos():
    """Pé de perfil, voltado para a direita, em coordenadas de TELA (dentro da CENA)."""
    tib = skia.Path()                                            # tíbia (frente) e fíbula (atrás), descendo
    tib.moveTo(470, 330); tib.lineTo(590, 330); tib.lineTo(596, 700)
    tib.cubicTo(600, 760, 560, 790, 520, 786); tib.cubicTo(478, 782, 452, 752, 458, 700); tib.close()
    fib = skia.Path()
    fib.moveTo(410, 330); fib.lineTo(446, 330); fib.lineTo(452, 760)
    fib.cubicTo(452, 800, 412, 806, 410, 770); fib.close()
    tal = skia.Path()                                            # tálus: a cúpula sob a tíbia
    tal.moveTo(452, 830); tal.cubicTo(452, 780, 520, 772, 590, 790)
    tal.cubicTo(640, 800, 680, 830, 676, 862); tal.cubicTo(640, 884, 520, 886, 452, 870); tal.close()
    cal = skia.Path()                                            # calcâneo (corpo), sem o núcleo de trás
    cal.moveTo(318, 900); cal.cubicTo(360, 870, 440, 872, 500, 880)
    cal.cubicTo(560, 886, 640, 890, 672, 920); cal.cubicTo(690, 960, 660, 1000, 600, 1004)
    cal.cubicTo(520, 1010, 420, 1030, 336, 1034); cal.cubicTo(330, 990, 322, 940, 318, 900); cal.close()
    apo = skia.Path()                                            # núcleo de trás do calcâneo (apófise)
    apo.moveTo(302, 900); apo.cubicTo(262, 902, 244, 960, 256, 1006)
    apo.cubicTo(264, 1032, 296, 1042, 322, 1034); apo.cubicTo(316, 990, 310, 940, 302, 900); apo.close()
    med = skia.Path()                                            # navicular/cuboide e metatarsos
    for x0, y0, x1, y1 in ((686, 860, 760, 920), (690, 930, 770, 990)):
        med.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 16, 16))
    mets = []
    for i, (y0, y1) in enumerate(((880, 1010), (910, 1030), (950, 1046))):
        m = skia.Path(); m.moveTo(780, y0); m.lineTo(930, y1); m.lineTo(924, y1 + 18); m.lineTo(776, y0 + 26); m.close()
        mets.append(m)
    ded = skia.Path()
    for y in (1012, 1034, 1050):
        ded.addRRect(skia.RRect.MakeRectXY(skia.Rect(940, y, 1000, y + 16), 8, 8))
    pele = skia.Path()                                           # contorno da pele (bem apagado)
    pele.moveTo(380, 330); pele.lineTo(380, 760); pele.cubicTo(330, 820, 220, 880, 228, 1000)
    pele.cubicTo(232, 1056, 300, 1072, 380, 1070); pele.lineTo(1010, 1072); pele.cubicTo(1032, 1066, 1030, 1030, 1000, 1004)
    pele.cubicTo(900, 940, 760, 860, 680, 780); pele.lineTo(640, 330)
    return tib, fib, tal, cal, apo, med, mets, ded, pele


OSSOS = _ossos()
PLACA = ((304, 896), (312, 940), (318, 990), (324, 1036))      # entre o núcleo de trás e o corpo do calcâneo


def esquema(cv, t, T):
    a = prog(t, T["placa"] - 0.1, T["placa"] + 0.25) * (1 - prog(t, T["costuma"] - 0.2, T["costuma"] + 0.1))
    if a <= 0:
        return
    tib, fib, tal, cal, apo, med, mets, ded, pele = OSSOS
    cv.save(); cv.clipRect(CENA, True)
    cv.saveLayer(CENA, _alfa(a))
    img = _img("filme_rx", CENA.width(), CENA.height(), lambda c: (
        c.drawRect(skia.Rect(0, 0, CENA.width(), CENA.height()), paint("#0A1A28", 255, shader=skia.GradientShader.MakeRadial(
            skia.Point(CENA.width() / 2, CENA.height() / 2), 700, [_c("#163248"), _c("#07121C")])))))
    _blit(cv, img, CENA.left(), CENA.top())
    cv.drawPath(pele, paint("#6E92B4", 60))
    cv.drawPath(pele, paint("#9CC0E0", 70, "stroke", 4))
    osso = "#D6E8F6"
    # tendão de Aquiles: faixa clara e larga atrás da canela, prendendo no núcleo de trás
    acende = prog(t, T["calcanhar2"], T["calcanhar2"] + 0.3)
    ten = skia.Path(); ten.moveTo(400, 340); ten.cubicTo(398, 600, 350, 800, 285, 930)   # dentro da pele, na borda de trás
    cv.drawPath(ten, paint("#9CC0E0", int(80 + 90 * acende), "stroke", 34))
    cv.drawPath(ten, paint(OURO, int(120 * acende), "stroke", 8))
    for pth in (fib, tib, tal, cal, apo, med, *mets, ded):
        cv.drawPath(pth, paint(osso, 70, blur=10))
        cv.drawPath(pth, paint(osso, 215))
        cv.drawPath(pth, paint("#FFFFFF", 150, "stroke", 3))
    # placa de crescimento: o vão escuro entre o núcleo e o corpo; traçada em dourado no "crescimento"
    pl = skia.Path(); pl.moveTo(*PLACA[0])
    pl.cubicTo(*PLACA[1], *PLACA[2], *PLACA[3])
    cv.drawPath(pl, paint("#0A1A28", 255, "stroke", 12))
    k = e_out(prog(t, T["crescimento"] - 0.05, T["crescimento"] + 0.45))
    if k > 0:
        pt = paint(OURO, 255, "stroke", 8)
        pe_ = skia.TrimPathEffect.Make(0.0, max(0.002, k)) if k < 0.999 else None
        if pe_ is not None:
            pt.setPathEffect(pe_)
        cv.drawPath(pl, pt)
    inf = prog(t, T["inflamada"] - 0.05, T["inflamada"] + 0.3)
    if inf > 0:                                                  # inflamada: halo âmbar que pulsa (sem vermelho)
        pul = 0.75 + 0.25 * math.sin((t - T["inflamada"]) * 7)
        cv.drawOval(skia.Rect(250, 880, 370, 1050), paint(AMBAR, int(150 * inf * pul), blur=26))
        cv.drawPath(pl, paint("#FFE9B0", int(255 * inf), "stroke", 10))
        for i in range(3):
            r = 40 + 50 * (((t - T["inflamada"]) * 0.9 + i / 3) % 1)
            cv.drawCircle(312, 966, r, paint(AMBAR, int(120 * inf * (1 - (r - 40) / 50)), "stroke", 4))
    texto(cv, "ESQUEMA ILUSTRATIVO", CENA.right() - 200, CENA.bottom() - 30, F_SEMI, 30, "#9CC0E0", 230)
    cv.restore()
    cv.restore()


# ------------------------------------------------------------------ os 3 cartões (o que ajuda), sem texto
CW, CH = 292, 300


def _cartao(cv, i, ti, t, fim, desenha):
    k = prog(t, ti, ti + 0.32)
    esc = max(0.01, e_back(k))
    a = prog(t, ti, ti + 0.06) * fim
    if a <= 0:
        return
    cx, cy, giro = 540 + (i - 1) * 322, 800 + (1 - e_out(k)) * 50, (-3.5, 2.0, -2.0)[i]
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


def icone_treino(c, t, t0):
    """Cone de treino + mostrador cuja agulha BAIXA do alto para o meio (menos carga, não zero)."""
    cone = skia.Path(); cone.moveTo(-88, 104); cone.lineTo(-40, -6); cone.lineTo(-24, -6); cone.lineTo(24, 104); cone.close()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-110, 100, 46, 118), 6, 6), paint("#E79A2E"))
    c.drawPath(cone, paint("#F2A63A"))
    c.save(); c.clipPath(cone, skia.ClipOp.kIntersect, True)
    c.drawRect(skia.Rect(-120, 30, 60, 50), paint("#FFFFFF", 235)); c.drawRect(skia.Rect(-120, 70, 60, 86), paint("#FFFFFF", 235))
    c.restore()
    cx, cy, r = 62, -30, 74                                      # mostrador
    arco = skia.Path(); arco.addArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), 180, 180)
    c.drawPath(arco, paint("#2A4A63", 255, "stroke", 18))
    a2 = skia.Path(); a2.addArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), 180, 120)
    c.drawPath(a2, paint(OURO, 255, "stroke", 18))
    ang = math.radians(lerp(-20, -95, e_inout(prog(t, t0 + 0.15, t0 + 0.8))))    # de quase no máximo ao meio
    c.drawLine(cx, cy, cx + (r - 14) * math.cos(ang), cy + (r - 14) * math.sin(ang), paint("#FFFFFF", 255, "stroke", 8))
    c.drawCircle(cx, cy, 11, paint("#FFFFFF"))
    seta = e_out(prog(t, t0 + 0.15, t0 + 0.8))
    if seta > 0:
        c.drawLine(cx + 96, cy - 50, cx + 96, cy + 4, paint(OURO, int(255 * seta), "stroke", 7))
        ponta_seta(c, cx + 96, cy + 10, math.pi / 2, 20, OURO, seta)


def icone_alongar(c, t, t0):
    """Alongamento da panturrilha na parede: a perna de trás estica com o calcanhar no chão (seta dupla)."""
    c.drawRect(skia.Rect(96, -150, 150, 150), paint("#2A4A63"))
    c.drawLine(96, -150, 96, 150, paint("#9CC0E0", 200, "stroke", 4))
    c.drawRect(skia.Rect(-150, 112, 150, 150), paint("#24465E"))
    k = e_inout(prog(t, t0 + 0.1, t0 + 0.7))
    esc = 0.56
    OX = HX0 - 60
    c.save(); c.translate(20, 112); c.scale(esc, esc); c.translate(-OX, -Y_CHAO)
    hip = (HX0 + lerp(0, 40, k), Y_CHAO - 360 + lerp(0, 18, k))
    tras = Pe(HX0 - 250, Y_CHAO - 48, 0.0, True)                 # pé de trás: sola inteira
    frente = Pe(HX0 + 70, Y_CHAO - 48, 0.0, True)
    for p in (tras, frente):
        dx = p.ax - hip[0]; lmax = L1 + L2 - 2
        if math.hypot(dx, p.ay - hip[1]) > lmax:
            hip = (hip[0], p.ay - math.sqrt(max(1.0, lmax * lmax - dx * dx)))
    pernas(c, hip, frente, tras, esc)
    kx, ky = joelho(hip[0], hip[1], tras.ax, tras.ay)
    c.restore()
    # seta dupla dourada ao longo da panturrilha de trás (estica)
    def T_(x, y):
        return (x - OX) * esc + 20, (y - Y_CHAO) * esc + 112
    p0 = T_(lerp(kx, tras.ax, 0.15) - 40, lerp(ky, tras.ay, 0.15) - 10)
    p1 = T_(tras.ax - 40, tras.ay - 10)
    a_ = prog(t, t0 + 0.2, t0 + 0.5)
    if a_ > 0:
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        c.drawLine(*p0, *p1, paint(OURO, int(255 * a_), "stroke", 7))
        ponta_seta(c, p1[0], p1[1], ang, 18, OURO, a_)
        ponta_seta(c, p0[0], p0[1], ang + math.pi, 18, OURO, a_)


def icone_calcado(c, t, t0):
    """Chuteira grande com o apoio do calcanhar aceso."""
    c.drawRect(skia.Rect(-150, 96, 150, 150), paint("#24465E"))
    pe = Pe(-30, 12, 0.0, True)
    c.save(); c.scale(1.9, 1.9)
    chuteira(c, pe, 1.9)
    c.restore()
    a_ = prog(t, t0 + 0.1, t0 + 0.4)
    pul = 0.8 + 0.2 * math.sin(t * 8)
    hx, hy = -1.9 * 52, 1.9 * 46
    c.drawOval(skia.Rect(hx - 50, hy - 40, hx + 60, hy + 20), paint(OURO, int(170 * a_ * pul), blur=14))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(hx - 30, hy - 18, hx + 44, hy + 2), 9, 9), paint(OURO, int(255 * a_)))


def cartoes(cv, t, T):
    if t < T["ajuste"] - 0.1:
        return
    fim = 1 - prog(t, T["nao1"] - 0.35, T["nao1"] - 0.05)
    if fim <= 0:
        return
    cv.save(); cv.clipRect(CENA, True)
    img = _img("escurece", CENA.width(), CENA.height(), lambda c: c.clear(_c(BG_OUT, 255)))
    _blit(cv, img, CENA.left(), CENA.top(), 0.8 * prog(t, T["ajuste"] - 0.1, T["ajuste"] + 0.2) * fim)
    for i, (ti, fn) in enumerate(((T["ajuste"], icone_treino), (T["alongamento"], icone_alongar),
                                  (T["calcado"], icone_calcado))):
        if t >= ti:
            _cartao(cv, i, ti, t, fim, lambda c, fn=fn, ti=ti: fn(c, t, ti))
    cv.restore()


# ------------------------------------------------------------------ monitor
def monitor(cv, t, T, F):
    tipo = F.tipo(t)
    cam = camera(t, T, F)
    if tipo == "volta":
        j = math.sin(t * 97) * 4 + math.sin(t * 41) * 3
        cam = (cam[0], cam[1], cam[2], cam[3] + j, cam[4])
    _, gy = na_tela(cam, 0, Y_CHAO)
    cv.save(); cv.clipRect(CENA, True)
    monitor_fundo(cv)
    gol_fundo(cv, F.tf(t), gy)
    cv.save(); aplica(cv, cam)
    hip, perto, longe = mundo(cv, t, T, F, cam)
    cv.restore()
    profundidade(cv, gy)

    a_pt = prog(t, T["camera"] + 0.2, T["camera"] + 0.4) * (1 - prog(t, T["entre"] - 0.25, T["entre"] - 0.02))
    if a_pt > 0:                                                 # bolinha dourada no calcanhar (a lenta o segue)
        hx, hy = na_tela(cam, *perto.calcanhar())
        ponto_ouro(cv, hx, hy, a_pt)
    k = t - F.t_toque                                            # pousa pela ponta: anel no toque
    if 0 <= k < 0.9 and t < T["calcanhar1"]:
        bx, by = na_tela(cam, perto.bola()[0] + 10, Y_CHAO)
        rx = lerp(20, 95, e_out(k / 0.9))
        cv.drawOval(skia.Rect(bx - rx, by - rx * 0.2, bx + rx, by + rx * 0.2), paint(OURO, int(255 * (1 - k / 0.9)), "stroke", 5))
    t0, t1 = T["calcanhar1"] + 0.08, T["entre"]                  # círculo no vão do calcanhar, no congelamento
    if t0 <= t < t1:
        hx, hy = na_tela(cam, *perto.calcanhar())
        circulo_mao(cv, hx + 30, (hy + gy) / 2, 80, (gy - hy) / 2 + 34, prog(t, t0, t0 + 0.35), 1 - prog(t, t1 - 0.25, t1 - 0.02))
    a_s = prog(t, T["apoiar"] - 0.05, T["apoiar"] + 0.1) * (1 - prog(t, T["entre"] - 0.25, T["entre"] - 0.02))
    if a_s > 0:                                                  # "apoiar": a seta tenta descer e volta
        hx, hy = na_tela(cam, *perto.calcanhar())
        kk = t - T["apoiar"]
        ida = e_out(clamp(kk / 0.3)); volta = 0.45 * sstep((kk - 0.35) / 0.3)
        xa, ya = hx + 18, hy - 160                                # no vão do calcanhar de PERTO (centro do círculo)
        y1 = ya + 60 + (gy - 18 - ya - 60) * (ida - volta)
        pt = paint("#FFFFFF", int(255 * a_s), "stroke", 9); pt.setPathEffect(skia.DashPathEffect.Make([20, 12], -t * 40))
        cv.drawLine(xa, ya, xa, y1 - 14, paint("#000000", int(90 * a_s), "stroke", 15, blur=3))
        cv.drawLine(xa, ya, xa, y1 - 14, pt)
        ponta_seta(cv, xa, y1, math.pi / 2, 34, "#FFFFFF", a_s)

    # dor que não passa: calendário virando, no canto de cima
    a_c = prog(t, T["passa"] - 0.1, T["passa"] + 0.1) * (1 - prog(t, T["manda"] - 0.45, T["manda"] - 0.15))
    calendario(cv, 110, 380, t, T["passa"], a_c, esc=1.7, t_para=T["avaliacao"])
    a_e = prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.1) * (1 - prog(t, T["manda"] - 0.45, T["manda"] - 0.15))
    if a_e > 0:
        estetoscopio(cv, 880, 470, 1.25 * e_back(prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.2)), a_e)

    varredura(cv, t, lento_k(t, T))
    faixas_tracking(cv, t, 1.0 if tipo == "volta" else 0.0)
    if tipo == "volta":
        t0 = F.inicio_trecho(t)
        _setas(cv, 96, 410, (0.55 + 0.45 * (math.sin((t - t0) * 16) > -0.3)) * prog(t, t0, t0 + 0.06), 2.2, False)
    for t0, fo in ((T["calcanhar1"], 1.0), (T["placa"], 0.6)):
        flash(cv, t, t0, fo)
    cv.restore()
    return cam, gy


# ------------------------------------------------------------------ painel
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
    if tipo == "lenta" and k < 0.75:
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


def quadro(cv, t, T, blocos, ep, F):
    fundo_cl(cv, t)
    monitor(cv, t, T, F)
    esquema(cv, t, T)
    cartoes(cv, t, T)
    fim = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
    cantoneiras(cv, fim)
    vel = fim * (1 - prog(t, T["placa"] - 0.1, T["placa"] + 0.15) * (1 - prog(t, T["costuma"], T["costuma"] + 0.2))) \
        * (1 - prog(t, T["ajuste"] - 0.1, T["ajuste"] + 0.15) * (1 - prog(t, T["nao1"] - 0.3, T["nao1"])))
    painel(cv, t, T, F, vel)

    carimbo_ouro(cv, "EVITA O CALCANHAR", 540, Y_ROT, -3, T["evita"], t, dur=T["entre"] - T["evita"])
    carimbo_ouro(cv, "8 A 13 ANOS", 540, Y_ROT, -4, T["treze"], t, dur=T["placa"] - T["treze"])
    carimbo_ouro(cv, "DOENÇA DE SEVER", 540, Y_ROT, -3, T["doenca"], t, dur=T["costuma"] - T["doenca"] + 0.1)
    carimbo_ouro(cv, "AJUSTE, NÃO PARADA", 540, Y_ROT, -3, T["parar"], t, dur=T["dor"] - T["parar"] + 0.1)

    capa(cv, t, T["novo"] - 0.1, ep["gancho"][0], ep["gancho"][1])
    selo_lenta(cv, lento_k(t, T) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som
def pisadas(T, F):
    out, ant, x = [], None, 0.0
    while x < T["manda"] - 0.2:
        tipo = F.tipo(x); tf = F.tf(x)
        ok = (T["ajuste"] - 0.1 > x or x > T["nao1"])
        if ant is not None and tipo in ("play", "lenta") and ant[0] in ("play", "lenta") and 0 < tf - ant[1] < 0.2 and ok \
                and not (T["placa"] <= x < T["costuma"]):
            for s0, g in ((0.0, 1.0), (0.5, 0.7)):
                if math.floor(tf - s0) > math.floor(ant[1] - s0):
                    out.append((x, "tick" if tipo == "lenta" else "click", (0.6 if tipo == "lenta" else 0.5) * g))
        ant = (tipo, tf); x += 1 / 240
    return out


def sons(T, F):
    ev = pisadas(T, F)
    ev += [(T["novo"], lambda: rebobinar(T["camera"] - T["novo"]), 0.9),
           (T["camera"], "pop", 0.55), (T["lenta"] + 0.05, "shimmer", 0.3),
           (F.t_toque, "tick", 0.5), (F.t_toque + 0.04, "shimmer", 0.24), (T["evita"] + 0.02, "thump", 0.6),
           (T["apoiar"], "whoosh", 0.3), (T["calcanhar1"], congelar, 1.0),
           (T["entre"], "pop", 0.45), (T["treze"], "thump", 0.8),
           (T["placa"] - 0.1, "whoosh", 0.5), (T["placa"] + 0.1, "pop", 0.5),
           (T["crescimento"], "shimmer", 0.5), (T["calcanhar2"], "tick", 0.35),
           (T["inflamada"], "ping", 0.4), (T["inflamada"] + 0.25, "thump", 0.4), (T["inflamada"] + 1.1, "thump", 0.3),
           (T["doenca"], "thump", 0.8),
           (T["ajuste"] - 0.1, "whoosh", 0.4)]
    ev += [(ti, "tick", 0.55) for ti in (T["ajuste"], T["alongamento"], T["calcado"])]
    ev += [(ti + 0.02, "pop", 0.4) for ti in (T["ajuste"], T["alongamento"], T["calcado"])]
    ev += [(T["nao1"] - 0.3, "whoosh", 0.45), (T["parar"], "thump", 0.75), (T["dor"], "ping", 0.35),
           (T["piora"], "whoosh", 0.3)]
    ev += [(T["passa"] + 0.1 * i, "tick", 0.22) for i in range(int((T["avaliacao"] - T["passa"]) / 0.1))]
    ev += [(T["avaliacao"], "ding", 0.45), (T["manda"] + 0.05, "whoosh", 0.5)]
    return [e for e in ev if e[0] < T["total"]]


def tempos_previa(T, F):
    return (0.0, 0.6, T["pisando"] + 0.2, T["novo"] + 0.3, T["camera"] + 0.2, T["camera"] + 0.6,
            T["repara"] + 0.3, F.t_toque + 0.15, T["apoiar"] + 0.3, T["calcanhar1"] + 0.5, T["entre"] + 0.3,
            T["treze"] + 0.3, T["comum"] + 0.2, T["placa"] + 0.3, T["crescimento"] + 0.5, T["inflamada"] + 0.5,
            T["sever"] + 0.3, T["ajuste"] + 0.5, T["alongamento"] + 0.6, T["calcado"] + 0.6, T["nao1"] + 0.3,
            T["parar"] + 0.3, T["dor"] + 0.3, T["piora"] + 0.5, T["passa"] + 0.4, T["avaliacao"] + 0.4,
            T["manda"] - 0.3, T["manda"] + 1.2, T["total"] - 1 / 30)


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
