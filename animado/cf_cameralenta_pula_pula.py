# -*- coding: utf-8 -*-
"""CÂMERA LENTA — "DOIS NO PULA-PULA: / QUEM SE MACHUCA?" (duas crianças de tamanhos diferentes no pula-pula).

Mesma mecânica da série (cf_cameralenta_joelho_agacha, cf_cameralenta_osso_crianca): um REPLAY de TV. O lance passa
em 1×, a fita VOLTA e o MESMO lance é revisto em CÂMERA LENTA (0,25×), que CONGELA nos pontos que importam. Câmera de
lado, pula-pula de quintal em festa (bandeirinhas), rede de proteção ao fundo; duas crianças desenhadas como figuras
simples, vestidas (camiseta, bermuda, meia), SEM rosto: a grande (verde) à esquerda e a pequena (azul) à direita.
A lona é UMA só: o afundamento de quem cai se espalha até o outro lado (é isso que lança o pequeno).
  * "Dois no pula-pula: um GRANDE e um PEQUENO": 1× (os dois pulam; o lance inteiro passa rápido). Os rótulos GRANDE e
    PEQUENO entram em cima de cada criança na palavra. "AGORA": ◀◀ (a fita volta até antes de o grande cair).
    "CÂMERA": 0,25× (selo CÂMERA LENTA, moldura âmbar, "0,25×" grande que voa para o painel).
  * "O grande CAI": o grande toca a lona; "AFUNDA": a lona chega ao fundo e CONGELA (flash + tique), setas para baixo
    sob o grande e "A LONA AFUNDA".
  * "O PEQUENO chega bem na hora em que ela VOLTA": círculo à mão em volta do pequeno; ele desce e toca a lona
    enquanto ela SOBE; no "volta" congela com setas para cima sob os pés dele e "A LONA VOLTA".
  * "Ele é JOGADO para cima com uma FORÇA que não é DELE, e CAI TORTO": a lenta segue, o pequeno sobe bem mais alto
    que o próprio pulo (trilha de pontos dourados); no "força" uma seta dourada sai de baixo do grande, corre por
    baixo da lona e sobe ao lado do pequeno + "FORÇA QUE NÃO É DELE". Do alto ele cai inclinado, uma perna solta e
    o pé de apoio virado; congela no toque com um círculo ÂMBAR no tornozelo e "CAI TORTO". Sem lesão desenhada.
  * "Por isso, o MENOR é quem mais se MACHUCA": volta a 1× (o pequeno fica agachado, inclinado); no "menor" um
    círculo à mão em volta dele; no "machuca" o carimbo "QUEM MAIS SE MACHUCA".
  * "UM de cada VEZ é a REGRA": corte de fita (chiado) -> fita 2: UMA criança pulando sozinha, 1×; "UM DE CADA VEZ"
    entra no "vez" e fica.
  * "E, antes dos SEIS anos, a ACADEMIA Americana de Pediatria diz para NUNCA pular": a cena escurece; "ANTES DOS
    SEIS ANOS" no "seis", o ícone do pula-pula com uma criança pequena; "ACADEMIA AMERICANA DE PEDIATRIA" no
    "academia"; no "nunca" o anel com a barra (dourado, nunca vermelho) cruza o ícone e "NUNCA PULAR". Segura até a CTA.

Regras da série: selo CÂMERA LENTA só com a câmera lenta ligada (0,25× ou congelamento dentro dela); nada de ❚❚,
timecode ou dígitos (congelar = flash + tique + chip esmaecido); nenhum texto além do `tela`, do gancho e da
interface; sem vermelho (a queda usa âmbar). O tempo do FILME (`Filme.tf`) é separado do tempo do vídeo.

Peças por IMPORT: fundo, paleta, texto (cf_alongamento); comprimir/alinhar/âncoras/legenda/interface/capa/carimbo
(cf_comum); efeitos de replay, painel (relógio, chips, setas), círculo à mão, brilhos, selo da série e o mix com a
trilha em duas partes (cf_cameralenta_joelho_estala); tubo e rótulo (cf_cameralenta_joelho_agacha).
"""
import math
import os

import skia

from . import som, voz as _voz
from .base import FPS, codificar, previas as _previas
from .cf_alongamento import (BG_OUT, F_BLACK, F_SEMI, OURO, clamp, e_back, e_inout, e_out, lerp, paint, prog, texto)
from .cf_comum import alinhar, ancoras, capa, carimbo, comprimir, interface, montar_blocos
from .cf_cameralenta_joelho_estala import (AMBAR, CENA, FUNDO_CARTAO, HUD_X, HUD_Y, POP_C, POP_ESC, _blit, _c,
                                           _chip_hud_c, _img, _setas, brilhos_sobem, cantoneiras, chiado,
                                           chip_c, circulo_mao, congelar, corte_fita, faixas_tracking, flash,
                                           fundo_cl, mixar_cl, monitor_fundo, rebobinar, relogio, selo_lenta,
                                           varredura)
from .cf_cameralenta_joelho_agacha import rotulo, tubo

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "grande": ("grande", 1, False), "pequeno1": ("pequeno", 1, False), "agora": ("agora", 1, False),
    "camera": ("câmera", 1, False), "cai1": ("cai", 1, False), "afunda": ("afunda", 1, False),
    "pequeno2": ("pequeno", 2, False), "volta_l": ("volta", 1, False), "jogado": ("jogado", 1, False),
    "forca": ("força", 1, False), "dele": ("dele", 1, False), "cai2": ("cai", 2, False),
    "torto": ("torto", 1, False), "por": ("por", 1, False), "menor": ("menor", 1, False),
    "machuca": ("machuca", 1, False), "um3": ("um", 3, False), "vez": ("vez", 1, False),
    "regra": ("regra", 1, False), "seis": ("seis", 1, False), "academia": ("academia", 1, False),
    "nunca": ("nunca", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"grande", "pequeno", "afunda", "volta", "jogado", "força", "torto", "menor", "machuca", "vez",
            "regra", "seis", "anos", "nunca", "pular"}
RESPIRO_CTA = 1.6

T_GRANDE, T_PEQUENO = "GRANDE", "PEQUENO"
T_AFUNDA, T_VOLTA, T_FORCA, T_TORTO = "A LONA AFUNDA", "A LONA VOLTA", "FORÇA QUE NÃO É DELE", "CAI TORTO"
T_MACHUCA = "QUEM MAIS SE MACHUCA"
T_UM, T_SEIS, T_AAP, T_NUNCA = "UM DE CADA VEZ", "ANTES DOS SEIS ANOS", "ACADEMIA AMERICANA DE PEDIATRIA", "NUNCA PULAR"
T_DESENHO = "DESENHO ILUSTRATIVO"

# ------------------------------------------------------------------ paleta (sem vermelho, sem roxo)
PELE, PELE_LINHA = "#F0B49A", "#B9765E"
CABELO_G, CABELO_P = "#4A3426", "#6B4A2E"
CAMISA_G, CAMISA_G_LINHA = "#6FD3B5", "#2F8A6F"                  # a criança grande: verde-água
CAMISA_P, CAMISA_P_LINHA = "#7EC8E3", "#2F7FA0"                  # a pequena: azul-claro
BERMUDA, BERMUDA_LINHA = "#3A4A66", "#1F2A40"
MEIA, MEIA_LINHA = "#F4F7FA", "#9AA6B2"
ARMACAO, ARMACAO_CL = "#2A333D", "#4A5662"
PROTETOR, PROTETOR_LINHA = "#3E7CB1", "#24527A"                  # o protetor azul sobre as molas
LONA, LONA_CL = "#141B22", "#3B4856"
GRAMA, GRAMA_ESC = "#2C5F52", "#244E44"
BANDEIRAS = ("#F2C14E", "#7EC8E3", "#6FD3B5", "#F7EEDD")

# ------------------------------------------------------------------ o pula-pula (de lado, px de tela)
Y_LONA = 1000.0                                                  # lona em repouso
X_LONA0, X_LONA1 = 232.0, 848.0                                  # onde a lona se prende às molas
X_ARO0, X_ARO1 = 160.0, 920.0                                    # armação
Y_CHAO = 1176.0
XG, XP = 390.0, 690.0                                            # onde cada criança pula
S_G, S_P = 1.0, 0.62                                             # tamanho de cada uma

# ------------------------------------------------------------------ física de desenho (tempo do FILME, s)
G = 2600.0                                                        # px/s²
G_CT, G_H, D_G = 0.44, 190.0, 150.0                               # grande: contato, altura do pulo, quanto afunda
G_TH = math.sqrt(2 * G_H / G); G_AIR = 2 * G_TH; G_P = G_CT + G_AIR
P_CT, P_H, D_P = 0.30, 80.0, 45.0                                 # pequeno: o pulo dele é baixo
P_TH = math.sqrt(2 * P_H / G); P_AIR = 2 * P_TH; P_P = P_CT + P_AIR
TF_FUNDO = G_CT / 2                                               # a lona no fundo, sob o grande
TF_P_TOCA, TF_LANCA = 0.30, 0.42                                  # o pequeno toca a lona quando ela já está SUBINDO
TF_VOLTA = 0.36
L_H = 280.0                                                       # jogado: bem mais alto que o próprio pulo
L_TH = math.sqrt(2 * L_H / G)
TF_PICO = TF_LANCA + L_TH
TF_P_CAI = TF_LANCA + 2 * L_TH
X_DERIVA = 70.0                                                   # jogado um pouco para o lado
TF_FIM1 = TF_P_CAI + 0.45                                         # onde o 1× termina
TF_L0 = -0.30                                                     # a fita volta até aqui
TF_FITA2 = 10.0
S_F2, X_F2 = 0.85, 540.0                                          # fita 2: uma criança só, no meio


def sstep(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def fita(t, T):
    return 1 if t < T["um3"] else 2


def forma(x, xc):
    """Quanto a lona afunda em x quando o peso está em xc (1 no ponto, 0 nas molas; suave nas duas pontas)."""
    if x <= X_LONA0 or x >= X_LONA1:
        return 0.0
    u = (x - X_LONA0) / (xc - X_LONA0) if x < xc else (X_LONA1 - x) / (X_LONA1 - xc)
    return (1 - math.cos(math.pi * clamp(u))) / 2


# ------------------------------------------------------------------ estados das crianças
G2_TH = math.sqrt(2 * 60.0 / G)                                   # depois do lance o grande só quica baixo e para


def g_estado(tf):
    if tf < G_CT:
        k = math.floor(tf / G_P); u = tf - k * G_P
        return ("c", u / G_CT) if u < G_CT else ("a", u - G_CT)
    if tf < G_CT + 2 * G2_TH:
        return ("a2", tf - G_CT)
    u = tf - (G_CT + 2 * G2_TH)
    return ("c2", u / G_CT) if u < G_CT else ("s", u - G_CT)


def p_estado(tf):
    if tf < TF_P_TOCA:
        m = math.floor((tf - TF_P_TOCA) / P_P); u = tf - TF_P_TOCA - m * P_P
        return ("c", u / P_CT) if u < P_CT else ("a", u - P_CT)
    if tf < TF_LANCA:
        return ("ce", (tf - TF_P_TOCA) / (TF_LANCA - TF_P_TOCA))
    if tf < TF_P_CAI:
        return ("l", tf - TF_LANCA)
    return ("t", tf - TF_P_CAI)


def x_p(tf):
    return XP + X_DERIVA * sstep((tf - TF_LANCA) / (TF_P_CAI - TF_LANCA))


def afund(tf):
    """-> (afundamento sob o grande, afundamento sob o pequeno, x do pequeno)."""
    e, f = g_estado(tf)
    dg = D_G * math.sin(math.pi * f) if e == "c" else 0.35 * D_G * math.sin(math.pi * f) if e == "c2" else 0.0
    e2, f2 = p_estado(tf)
    if e2 == "c":
        dp = D_P * math.sin(math.pi * f2)
    elif e2 == "ce":
        dp = 0.8 * D_P * math.sin(math.pi * (0.5 + 0.5 * f2))       # já entra afundando um pouco e é empurrado
    elif e2 == "t" and f2 < 0.3:
        dp = 0.9 * D_P * math.sin(math.pi * f2 / 0.3)
    else:
        dp = 0.0
    return dg, dp, x_p(tf)


def lona_y(x, tf):
    dg, dp, xp = afund(tf)
    return Y_LONA + dg * forma(x, XG) + dp * forma(x, xp)


# ------------------------------------------------------------------ a figura (de frente, sem rosto)
COXA, CANELA, PE_H, QUAD_W = 82.0, 80.0, 14.0, 26.0
PERNA = COXA + CANELA + PE_H


def pose_g(tf):
    e, f = g_estado(tf)
    if e == "c":
        fy = lona_y(XG, tf); sq = math.sin(math.pi * f); br = 30.0
    elif e == "a":
        h = G * G_TH * f - G / 2 * f * f
        fy = Y_LONA - h; sq = 0.0; br = lerp(30, 150, 1 - abs(f - G_TH) / G_TH)
    elif e == "a2":
        h = G * G2_TH * f - G / 2 * f * f
        fy = Y_LONA - h; sq = 0.0; br = lerp(30, 70, 1 - abs(f - G2_TH) / G2_TH)
    elif e == "c2":
        fy = lona_y(XG, tf); sq = 0.4 * math.sin(math.pi * f) + 0.15 * f; br = 30.0
    else:
        fy = Y_LONA; sq = 0.15; br = 22.0
    return dict(x=XG, fy=fy, s=S_G, sq=sq, br=(br, br), rot=0.0, pes=None, cor=(CAMISA_G, CAMISA_G_LINHA),
                cab=CABELO_G)


def pose_p(tf):
    e, f = p_estado(tf)
    x = x_p(tf); rot = 0.0; pes = None
    if e == "c":
        fy = lona_y(XP, tf); sq = math.sin(math.pi * f); br = (30.0, 30.0)
    elif e == "a":
        h = G * P_TH * f - G / 2 * f * f
        fy = Y_LONA - h; sq = 0.0; b = lerp(30, 130, 1 - abs(f - P_TH) / P_TH); br = (b, b)
    elif e == "ce":
        fy = lona_y(XP, tf); sq = 0.9 * math.sin(math.pi * (0.35 + 0.65 * f)); br = (30.0, 30.0)
    elif e == "l":
        h = G * L_TH * f - G / 2 * f * f
        fy = Y_LONA - h
        tk = sstep((f - L_TH) / L_TH)                               # depois do alto: entorta
        sq = 0.0
        br = (lerp(150, 165, tk), lerp(150, 95, tk))
        rot = 24.0 * tk
        pes = (dict(dx=-8 * tk, dy=-46 * tk, ang=-12 * tk), dict(dx=10 * tk, dy=0.0, ang=42 * tk))
    else:
        k = sstep(f / 0.4)
        fy = lona_y(x, tf); sq = lerp(0.25, 0.75, k)
        br = (lerp(165, 70, k), lerp(95, 40, k))
        rot = lerp(24, 18, k)
        pes = (dict(dx=-8 + 4 * k, dy=lerp(-46, -10, k), ang=-12.0), dict(dx=10.0, dy=0.0, ang=lerp(42, 52, sstep(f / 0.15))))
    return dict(x=x, fy=fy, s=S_P, sq=sq, br=br, rot=rot, pes=pes, cor=(CAMISA_P, CAMISA_P_LINHA), cab=CABELO_P)


def pose_f2(tf):
    u = tf - TF_FITA2
    P = G_CT + 0.62
    k = u % P
    th = 0.31
    if k < G_CT:
        f = k / G_CT
        return dict(x=X_F2, fy=Y_LONA + 0.7 * D_G * math.sin(math.pi * f), s=S_F2, sq=math.sin(math.pi * f),
                    br=(30.0, 30.0), rot=0.0, pes=None, cor=(CAMISA_G, CAMISA_G_LINHA), cab=CABELO_G), 0.7 * D_G * math.sin(math.pi * f)
    a = k - G_CT
    h = G * th * a - G / 2 * a * a
    b = lerp(30, 150, 1 - abs(a - th) / th)
    return dict(x=X_F2, fy=Y_LONA - max(0.0, h), s=S_F2, sq=0.0, br=(b, b), rot=0.0, pes=None,
                cor=(CAMISA_G, CAMISA_G_LINHA), cab=CABELO_G), 0.0


def _rot(px, py, graus):
    a = math.radians(graus); c, s = math.cos(a), math.sin(a)
    return px * c - py * s, px * s + py * c


def ik(hx, hy, ax, ay, a, b, fora):
    dx, dy = ax - hx, ay - hy
    d = math.hypot(dx, dy) or 1.0
    ux, uy = dx / d, dy / d
    if d >= a + b - 0.5:
        return hx + ux * a * d / (a + b), hy + uy * a * d / (a + b)
    x = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(a * a - x * x, 0.0))
    nx, ny = -uy, ux
    if nx * fora < 0:
        nx, ny = -nx, -ny
    return hx + ux * x + nx * h, hy + uy * x + ny * h


def juntas(p):
    """Pontos do corpo em px de tela: quadril, juntas do quadril, joelhos, tornozelos, pés, ombros, mãos, cabeça."""
    s = p["s"]; rot = p["rot"]
    alt = s * (PE_H + (COXA + CANELA) * (1 - 0.24 * p["sq"]))
    hx, hy = p["x"], p["fy"] - alt
    J = dict(h=(hx, hy), rot=rot, s=s)
    pernas = []
    for i, sgn in enumerate((-1, 1)):
        qx, qy = _rot(sgn * QUAD_W * s, 0, rot)
        q = (hx + qx, hy + qy)
        pe = p["pes"][i] if p["pes"] else dict(dx=0.0, dy=0.0, ang=0.0)
        fx = q[0] + pe["dx"] * s
        fy = p["fy"] + pe["dy"] * s
        if p["pes"] and i == 1:                                    # o pé de apoio fica sob o quadril inclinado
            fy = p["fy"]
        ax, ay = fx, fy - PE_H * s
        j = ik(q[0], q[1], ax, ay, COXA * s, CANELA * s, sgn)
        pernas.append(dict(q=q, j=j, a=(ax, ay), f=(fx, fy), ang=pe["ang"], sgn=sgn))
    J["pernas"] = pernas

    def L(px, py):
        rx, ry = _rot(px * s, py * s, rot)
        return hx + rx, hy + ry
    J["L"] = L
    J["ombros"] = [L(-46, -108), L(46, -108)]
    J["cabeca"] = L(0, -170)
    maos = []
    for i, sgn in enumerate((-1, 1)):
        ox, oy = J["ombros"][i]
        ang = math.radians(p["br"][i]) * sgn + math.radians(rot)
        cx, cy = ox + math.sin(ang) * 56 * s, oy + math.cos(ang) * 56 * s
        ang2 = ang + 0.25 * sgn
        mx, my = cx + math.sin(ang2) * 54 * s, cy + math.cos(ang2) * 54 * s
        maos.append(((ox, oy), (cx, cy), (mx, my)))
    J["bracos"] = maos
    return J


def figura(cv, p):
    J = juntas(p); s = J["s"]; L = J["L"]
    camisa, camisa_l = p["cor"]
    pele = paint(PELE); linha = paint(PELE_LINHA, 230, "stroke", 2.4)
    # pernas
    for P_ in J["pernas"]:
        q, j, a = P_["q"], P_["j"], P_["a"]
        perna = tubo(q[0], q[1], 21 * s, j[0], j[1], 16 * s)
        can = tubo(j[0], j[1], 16 * s, a[0], a[1], 11 * s)
        for pth in (perna, can):
            cv.drawPath(pth, pele); cv.drawPath(pth, linha)
        fx, fy = P_["f"]
        cv.save(); cv.translate(fx, fy - 11 * s); cv.rotate(P_["ang"] * P_["sgn"])
        r = skia.RRect.MakeRectXY(skia.Rect(-22 * s, -13 * s, 22 * s, 11 * s), 11 * s, 11 * s)
        cv.drawRRect(r, paint(MEIA)); cv.drawRRect(r, paint(MEIA_LINHA, 255, "stroke", 2))
        cv.restore()
        cv.drawPath(tubo(a[0], a[1] - 6 * s, 12 * s, a[0], a[1] + 4 * s, 12 * s), paint(MEIA))
    # bermuda
    pts = [L(-50, -34), L(50, -34), L(54, 14), L(-54, 14)]
    b = skia.Path(); b.addPoly([skia.Point(*x) for x in pts], True)
    for P_ in J["pernas"]:
        q, j = P_["q"], P_["j"]
        bx, by = lerp(q[0], j[0], 0.42), lerp(q[1], j[1], 0.42)
        b = skia.Op(b, tubo(q[0], q[1], 27 * s, bx, by, 24 * s), skia.PathOp.kUnion_PathOp) or b
    pb = paint(BERMUDA); pb.setPathEffect(skia.CornerPathEffect.Make(10 * s))
    cv.drawPath(b, pb); cv.drawPath(b, paint(BERMUDA_LINHA, 255, "stroke", 2.4))
    # braços (atrás do tronco só o começo; desenhados antes da camiseta)
    for (o, c, m) in J["bracos"]:
        for pth in (tubo(o[0], o[1], 12 * s, c[0], c[1], 11 * s), tubo(c[0], c[1], 11 * s, m[0], m[1], 10 * s)):
            cv.drawPath(pth, pele); cv.drawPath(pth, linha)
        cv.drawCircle(m[0], m[1], 13 * s, pele); cv.drawCircle(m[0], m[1], 13 * s, linha)
        mg = tubo(o[0], o[1], 17 * s, lerp(o[0], c[0], 0.45), lerp(o[1], c[1], 0.45), 15 * s)
        cv.drawPath(mg, paint(camisa)); cv.drawPath(mg, paint(camisa_l, 255, "stroke", 2.4))
    # pescoço, camiseta
    n0, n1 = L(0, -112), L(0, -132)
    cv.drawPath(tubo(n0[0], n0[1], 13 * s, n1[0], n1[1], 13 * s), pele)
    pts = [L(-52, -116), L(52, -116), L(56, -24), L(-56, -24)]
    cm = skia.Path(); cm.addPoly([skia.Point(*x) for x in pts], True)
    pc = paint(camisa); pc.setPathEffect(skia.CornerPathEffect.Make(16 * s))
    cv.drawPath(cm, pc)
    pl = paint(camisa_l, 255, "stroke", 2.6); pl.setPathEffect(skia.CornerPathEffect.Make(16 * s))
    cv.drawPath(cm, pl)
    g0, g1 = L(-16, -116), L(16, -116)                            # gola
    gg = skia.Path(); gg.moveTo(*g0); gg.quadTo(*L(0, -100), *g1)
    cv.drawPath(gg, paint(camisa_l, 255, "stroke", 3))
    # cabeça: sem rosto (cabelo por cima, orelhas)
    cx, cy = J["cabeca"]; R = 44 * s
    cv.save(); cv.translate(cx, cy); cv.rotate(J["rot"])
    for sx in (-1, 1):
        cv.drawOval(skia.Rect(sx * R - 7 * s, -9 * s, sx * R + 7 * s, 11 * s), pele)
        cv.drawOval(skia.Rect(sx * R - 7 * s, -9 * s, sx * R + 7 * s, 11 * s), linha)
    cab = skia.Path(); cab.addCircle(0, 0, R)
    cv.drawPath(cab, pele); cv.drawPath(cab, paint(PELE_LINHA, 230, "stroke", 2.6))
    cap = skia.Path(); cap.moveTo(-R - 2 * s, 4 * s)
    cap.cubicTo(-R - 6 * s, -R * 1.25, R + 6 * s, -R * 1.25, R + 2 * s, 4 * s)
    cap.quadTo(R * 0.5, -R * 0.42, 0, -R * 0.5); cap.quadTo(-R * 0.5, -R * 0.42, -R - 2 * s, 4 * s); cap.close()
    cv.drawPath(cap, paint(p["cab"]))
    cv.restore()
    return J


def topo(J):
    cx, cy = J["cabeca"]
    return cx, cy - 44 * J["s"] - 8


# ------------------------------------------------------------------ cenário
def cenario(cv):
    def d(c):
        c.translate(-CENA.left(), -CENA.top())
        sh = skia.GradientShader.MakeLinear([skia.Point(0, CENA.top()), skia.Point(0, Y_CHAO)],
                                            [_c("#16324A"), _c("#24506A")])
        c.drawRect(CENA, paint("#16324A", shader=sh))
        # bandeirinhas de festa
        for fio, (y0, y1, n) in enumerate(((372.0, 430.0, 12), (395.0, 458.0, 11))):
            pts = []
            for i in range(n + 1):
                u = i / n; x = CENA.left() + u * CENA.width()
                pts.append((x, lerp(y0, y0, u) + (y1 - y0) * math.sin(math.pi * u)))
            p = skia.Path(); p.moveTo(*pts[0])
            for x, y in pts[1:]:
                p.lineTo(x, y)
            c.drawPath(p, paint("#C9D3DC", 120, "stroke", 2))
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[i + 1]
                if fio == 1 and i % 2 == 0:
                    continue
                b = skia.Path(); b.moveTo(xa + 8, ya); b.lineTo(xb - 8, yb); b.lineTo((xa + xb) / 2, (ya + yb) / 2 + 42); b.close()
                c.drawPath(b, paint(BANDEIRAS[(i + fio) % 4], 150))
        # grama
        c.drawRect(skia.Rect(CENA.left(), Y_CHAO - 40, CENA.right(), CENA.bottom()), paint(GRAMA))
        for i in range(70):
            x = CENA.left() + i * 14.5
            c.drawLine(x, Y_CHAO - 40, x + 5, Y_CHAO - 56, paint(GRAMA_ESC, 255, "stroke", 3))
        sh = skia.GradientShader.MakeLinear([skia.Point(0, Y_CHAO - 40), skia.Point(0, CENA.bottom())],
                                            [_c("#000000", 0), _c("#000000", 90)])
        c.drawRect(skia.Rect(CENA.left(), Y_CHAO - 40, CENA.right(), CENA.bottom()), paint("#000000", 255, shader=sh))
        # rede de proteção (ao fundo): postes, corda de cima e malha clarinha
        for x in (X_ARO0 + 6, X_ARO1 - 6):
            c.drawLine(x, Y_LONA + 6, x, 520, paint("#C9D3DC", 200, "stroke", 8))
            c.drawCircle(x, 520, 8, paint("#C9D3DC", 220))
        top = skia.Path(); top.moveTo(X_ARO0 + 6, 520); top.quadTo(540, 560, X_ARO1 - 6, 520)
        c.drawPath(top, paint("#C9D3DC", 150, "stroke", 4))
        for i in range(1, 26):
            x = X_ARO0 + 6 + i * (X_ARO1 - X_ARO0 - 12) / 26
            c.drawLine(x, 520 + 40 * math.sin(math.pi * i / 26), x, Y_LONA, paint("#FFFFFF", 22, "stroke", 2))
        # pernas da armação
        for x0 in (X_ARO0 + 30, X_ARO1 - 30):
            p = skia.Path(); p.moveTo(x0 - 48, Y_CHAO - 30); p.lineTo(x0 - 20, Y_LONA + 10)
            p.lineTo(x0 + 20, Y_LONA + 10); p.lineTo(x0 + 48, Y_CHAO - 30)
            c.drawPath(p, paint(ARMACAO, 255, "stroke", 12))
            c.drawOval(skia.Rect(x0 - 70, Y_CHAO - 38, x0 + 70, Y_CHAO - 22), paint("#000000", 70, blur=6))
    _blit(cv, _img("cenario_pulapula", CENA.width(), CENA.height(), d), CENA.left(), CENA.top())


def lona(cv, ys):
    """A lona (curva amostrada) e a armação com o protetor azul por cima das molas."""
    p = skia.Path(); p.moveTo(X_LONA0, Y_LONA)
    for x, y in ys:
        p.lineTo(x, y)
    p.lineTo(X_LONA1, Y_LONA)
    sh = skia.Path(p); sh.lineTo(X_LONA1, Y_LONA + 30); sh.lineTo(X_LONA0, Y_LONA + 30); sh.close()
    cv.drawPath(p, paint("#000000", 110, "stroke", 22, blur=6))
    cv.drawPath(p, paint("#8FA3B5", 255, "stroke", 19))
    cv.drawPath(p, paint(LONA, 255, "stroke", 14))
    cv.drawPath(p, paint("#5E7186", 255, "stroke", 3))
    for x, x1 in ((X_ARO0, X_LONA0), (X_LONA1, X_ARO1)):         # molas (zigue-zague curto)
        z = skia.Path(); n = 6
        for i in range(n + 1):
            xx = lerp(x, x1, i / n); yy = Y_LONA + (-6 if i % 2 else 6)
            (z.moveTo if i == 0 else z.lineTo)(xx, yy)
        cv.drawPath(z, paint("#9AA6B2", 255, "stroke", 3))
    cv.drawLine(X_ARO0, Y_LONA + 10, X_ARO1, Y_LONA + 10, paint(ARMACAO, 255, "stroke", 8))
    for x0, x1 in ((X_ARO0 - 10, X_LONA0 + 6), (X_LONA1 - 6, X_ARO1 + 10)):
        r = skia.RRect.MakeRectXY(skia.Rect(x0, Y_LONA - 12, x1, Y_LONA + 14), 12, 12)
        cv.drawRRect(r, paint(PROTETOR)); cv.drawRRect(r, paint(PROTETOR_LINHA, 255, "stroke", 2.5))
    cv.drawLine(X_ARO0 - 6, Y_LONA + 18, X_ARO1 + 6, Y_LONA + 18, paint(ARMACAO_CL, 120, "stroke", 3))


def amostras_lona(fn):
    return [(x, fn(x)) for x in [X_LONA0 + i * (X_LONA1 - X_LONA0) / 60 for i in range(61)]]


# ------------------------------------------------------------------ marcações
def setas_v(cv, x, y, a, para_baixo, puls=0.0):
    """Duas setas curtas verticais (para baixo = afunda; para cima = volta)."""
    if a <= 0:
        return
    for dx in ((-120, 120) if para_baixo else (-44, 44)):
        y0, y1 = (y, y + 100) if para_baixo else (y + 100, y)
        o = 10 * puls * (1 if para_baixo else -1)
        cv.drawLine(x + dx, y0 + o, x + dx, y1 + o, paint(FUNDO_CARTAO, int(200 * a), "stroke", 17))
        cv.drawLine(x + dx, y0 + o, x + dx, y1 + o, paint(OURO, int(255 * a), "stroke", 10))
        d = 1 if para_baixo else -1
        p = skia.Path(); p.moveTo(x + dx, y1 + o + d * 26); p.lineTo(x + dx - 21, y1 + o - d * 2); p.lineTo(x + dx + 21, y1 + o - d * 2); p.close()
        cv.drawPath(p, paint(OURO, int(255 * a)))


def seta_forca(cv, k, a, y_alvo):
    """Seta dourada: sai de baixo do grande, corre por baixo da lona e sobe ao lado do pequeno."""
    if a <= 0 or k <= 0:
        return
    xs = XP + 96
    p = skia.Path(); p.moveTo(XG, Y_LONA + 40)
    p.cubicTo(XG + 120, Y_LONA + 120, XP - 40, Y_LONA + 110, xs, Y_LONA + 30)
    p.lineTo(xs, y_alvo)
    m = skia.PathMeasure(p, False); L = m.getLength(); seg = skia.Path(); m.getSegment(0, L * e_out(k), seg, True)
    cv.drawPath(seg, paint("#000000", int(120 * a), "stroke", 18, blur=5))
    cv.drawPath(seg, paint(FUNDO_CARTAO, int(220 * a), "stroke", 15))
    cv.drawPath(seg, paint(OURO, int(255 * a), "stroke", 9))
    r = m.getPosTan(L * e_out(k))
    pos, tan = r[-2], r[-1]
    if pos is not None:
        ang = math.atan2(tan.y(), tan.x())
        h = skia.Path(); h.moveTo(pos.x() + 26 * math.cos(ang), pos.y() + 26 * math.sin(ang))
        h.lineTo(pos.x() + 18 * math.cos(ang + 2.3), pos.y() + 18 * math.sin(ang + 2.3))
        h.lineTo(pos.x() + 18 * math.cos(ang - 2.3), pos.y() + 18 * math.sin(ang - 2.3)); h.close()
        cv.drawPath(h, paint(OURO, int(255 * a)))


def trilha(cv, tf, a):
    """Pontos dourados no caminho do quadril do pequeno, desde o lançamento."""
    if a <= 0 or tf <= TF_LANCA:
        return
    n = 0; u = TF_LANCA
    while u < min(tf, TF_P_CAI):
        J = juntas(pose_p(u))
        cv.drawCircle(J["h"][0], J["h"][1] - 40, 6, paint(FUNDO_CARTAO, int(200 * a)))
        cv.drawCircle(J["h"][0], J["h"][1] - 40, 4.5, paint(OURO, int(255 * a)))
        u += 0.06; n += 1


def anel_ambar(cv, x, y, r, a, t):
    """O ponto da queda: círculo ÂMBAR (nada de lesão desenhada, nada de vermelho)."""
    if a <= 0:
        return
    pu = 1 + 0.06 * math.sin(t * 7)
    cv.drawCircle(x, y, r * pu, paint(AMBAR, int(110 * a), "stroke", 16, blur=8))
    cv.drawCircle(x, y, r * pu, paint(FUNDO_CARTAO, int(160 * a), "stroke", 10))
    cv.drawCircle(x, y, r * pu, paint(AMBAR, int(255 * a), "stroke", 6))


def icone_pulapula(cv, x, y, a, barra):
    """Ícone: pula-pula pequeno com uma criança pequena em cima; `barra` 0..1 desenha o anel com a barra (dourado)."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y)
    cv.drawCircle(0, 0, 150, paint("#000000", int(90 * a), blur=14))
    cv.drawCircle(0, 0, 146, paint(FUNDO_CARTAO, int(240 * a)))
    cv.drawCircle(0, 0, 146, paint("#FFFFFF", int(255 * a), "stroke", 4))
    pl = paint(ARMACAO_CL, int(255 * a), "stroke", 8)
    cv.drawLine(-96, 58, 96, 58, pl)
    for x0 in (-70, 70):
        cv.drawLine(x0, 58, x0 - 18, 100, pl); cv.drawLine(x0, 58, x0 + 18, 100, pl)
    cv.drawLine(-74, 54, 74, 54, paint(LONA_CL, int(255 * a), "stroke", 6))
    for x0 in (-96, 74):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, 48, x0 + 22, 62), 6, 6), paint(PROTETOR, int(255 * a)))
    cv.restore()
    p = dict(x=x, fy=y + 30, s=0.36, sq=0.0, br=(130.0, 130.0), rot=0.0, pes=None, cor=(CAMISA_P, CAMISA_P_LINHA),
             cab=CABELO_P)
    if a >= 0.99:
        figura(cv, p)
    else:
        cv.saveLayerAlpha(None, int(255 * a)); figura(cv, p); cv.restore()
    if barra > 0:
        cv.save(); cv.translate(x, y)
        k = e_out(barra)
        arco = skia.Path(); arco.addArc(skia.Rect(-128, -128, 128, 128), -135, 360 * k)
        cv.drawPath(arco, paint("#000000", int(110 * a), "stroke", 22, blur=5))
        cv.drawPath(arco, paint(OURO, int(255 * a), "stroke", 15))
        kb = prog(barra, 0.55, 1.0)
        if kb > 0:
            d = 128 * math.cos(math.radians(45))
            cv.drawLine(-d, -d, lerp(-d, d, kb), lerp(-d, d, kb), paint(OURO, int(255 * a), "stroke", 15))
        cv.restore()


# ------------------------------------------------------------------ o filme
class Filme:
    """Liga o tempo do VÍDEO ao do FILME por trechos presos às palavras-âncora (mesmo contrato do Filme do
    cf_cameralenta_joelho_agacha: tipo, tf, seg, inicio_trecho; o `mixar_cl` lê o tipo)."""

    def __init__(self, T):
        s = []
        tf0 = TF_FIM1 - T["agora"]                                # 1×: o lance inteiro termina no "agora"
        s.append((0.0, T["agora"], "play", tf0, TF_FIM1, None))
        s.append((T["agora"], T["camera"], "volta", TF_FIM1, TF_L0, "inout"))
        s.append((T["camera"], T["cai1"], "lenta", TF_L0, 0.0, None))
        s.append((T["cai1"], T["afunda"], "lenta", 0.0, TF_FUNDO, None))
        s.append((T["afunda"], T["pequeno2"], "congela", TF_FUNDO, TF_FUNDO, None))
        s.append((T["pequeno2"], T["volta_l"], "lenta", TF_FUNDO, TF_VOLTA, None))
        s.append((T["volta_l"], T["jogado"], "congela", TF_VOLTA, TF_VOLTA, None))
        s.append((T["jogado"], T["dele"], "lenta", TF_VOLTA, TF_PICO, None))
        self.t_pousa = min(T["torto"] + 0.35, T["por"] - 0.08)
        s.append((T["dele"], self.t_pousa, "lenta", TF_PICO, TF_P_CAI, None))
        s.append((self.t_pousa, T["por"], "congela", TF_P_CAI, TF_P_CAI, None))
        s.append((T["por"], T["um3"], "play", TF_P_CAI, TF_P_CAI + (T["um3"] - T["por"]), None))
        s.append((T["um3"], T["total"] + 2.0, "play", TF_FITA2, TF_FITA2 + (T["total"] + 2.0 - T["um3"]), None))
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
    """0..1: câmera lenta LIGADA (selo e âmbar) do 'câmera' ao 'Por'."""
    return prog(t, T["camera"], T["camera"] + 0.18) * (1 - prog(t, T["por"] - 0.2, T["por"] - 0.02))


# ------------------------------------------------------------------ painel do replay (como no cf_cameralenta_joelho_agacha)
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
    if tipo == "lenta" and k < 0.75 and t0 == T["camera"]:
        cx, cy = POP_C
        if k < 0.32:
            chip_c(cv, s, cx, cy, a, esc=POP_ESC * e_back(clamp(k / 0.16)))
        else:
            v = e_inout(prog(k, 0.32, 0.75))
            chip_c(cv, s, lerp(cx, hx, v), lerp(cy, hy, v), a, esc=lerp(POP_ESC, 1.0, v))
        return
    pop = 1 + 0.6 * (1 - e_out(prog(t, t0, t0 + 0.3))) if t0 > 0 and tipo != "lenta" else 1.0
    chip_c(cv, s, hx, hy, a, esc=pop)


# ------------------------------------------------------------------ o monitor
def cena(cv, t, T, F):
    tipo = F.tipo(t)
    tf = F.tf(t)
    f = fita(t, T)
    jit = 0.0
    if tipo == "volta":
        jit = math.sin(t * 97) * 4 + math.sin(t * 41) * 3
    if 0 <= t - T["um3"] < 0.18:
        jit = 30 * math.sin((t - T["um3"]) * 140) * (1 - (t - T["um3"]) / 0.18)
    cv.save(); cv.clipRect(CENA, True)
    monitor_fundo(cv)
    cv.save(); cv.translate(0, jit)
    cenario(cv)
    if f == 1:
        pg, pp = pose_g(tf), pose_p(tf)
        lona(cv, amostras_lona(lambda x: lona_y(x, tf)))
        # marcações por baixo das crianças
        a_tr = prog(t, T["jogado"], T["jogado"] + 0.2) * (1 - prog(t, T["por"], T["por"] + 0.4))
        trilha(cv, tf, a_tr)
        Jg = figura(cv, pg)
        Jp = figura(cv, pp)
        a_af = prog(t, T["afunda"], T["afunda"] + 0.15) * (1 - prog(t, T["pequeno2"], T["pequeno2"] + 0.3))
        setas_v(cv, XG, lona_y(XG, tf) - 150, a_af, True, 0.5 + 0.5 * math.sin((t - T["afunda"]) * 9))
        a_vo = prog(t, T["volta_l"], T["volta_l"] + 0.15) * (1 - prog(t, T["jogado"] + 0.2, T["jogado"] + 0.5))
        setas_v(cv, XP, lona_y(XP, tf) + 22, a_vo, False, 0.5 + 0.5 * math.sin((t - T["volta_l"]) * 9))
        if T["forca"] <= t:
            a_f = 1 - prog(t, T["cai2"], T["cai2"] + 0.3)
            seta_forca(cv, prog(t, T["forca"], T["forca"] + 0.5), a_f, Jp["h"][1] + 20)
        # "pequeno" (2ª) e "menor": círculo à mão em volta do pequeno
        for t0, t1 in ((T["pequeno2"], T["volta_l"]), (T["menor"], T["um3"] - 0.1)):
            if t0 <= t < t1 + 0.3:
                hx, hy = Jp["h"]
                circulo_mao(cv, hx, hy - 60, 118, 170, prog(t, t0, t0 + 0.35), 1 - prog(t, t1, t1 + 0.3))
        # "torto": anel âmbar no tornozelo do pé de apoio
        if t >= F.t_pousa - 0.02:
            ax, ay = Jp["pernas"][1]["a"]
            anel_ambar(cv, ax + 2, ay - 2, 40, prog(t, F.t_pousa, F.t_pousa + 0.2) * (1 - prog(t, T["um3"] - 0.3, T["um3"] - 0.05)), t)
        if T["volta_l"] <= t < T["volta_l"] + 0.8:
            brilhos_sobem(cv, XP, lona_y(XP, tf) - 10, t, T["volta_l"] + 0.05, n=6, raio=60)
        rot_g = prog(t, T["grande"], T["grande"] + 0.12) * (1 - prog(t, T["agora"] - 0.3, T["agora"]))
        rot_p = prog(t, T["pequeno1"], T["pequeno1"] + 0.12) * (1 - prog(t, T["agora"] - 0.3, T["agora"]))
        x, y = topo(Jg)
        rotulo(cv, T_GRANDE, x, y - 10, "#FFFFFF", rot_g, tam=38, esc=max(0.01, e_back(prog(t, T["grande"], T["grande"] + 0.3))))
        x, y = topo(Jp)
        rotulo(cv, T_PEQUENO, x, y - 10, "#FFFFFF", rot_p, tam=38, esc=max(0.01, e_back(prog(t, T["pequeno1"], T["pequeno1"] + 0.3))))
    else:
        pf, dp = pose_f2(tf)
        lona(cv, amostras_lona(lambda x: Y_LONA + dp * forma(x, X_F2)))
        figura(cv, pf)
    texto(cv, T_DESENHO, CENA.left() + 24, CENA.bottom() - 18, F_SEMI, 22, "#FFFFFF", 150, centro=False)
    cv.restore()

    varredura(cv, t, lento_k(t, T))
    faixas_tracking(cv, t, 1.0 if tipo == "volta" else 0.0)
    if tipo == "volta":
        t0 = F.inicio_trecho(t)
        _setas(cv, 96, 410, (0.55 + 0.45 * (math.sin((t - t0) * 16) > -0.3)) * prog(t, t0, t0 + 0.06), 2.2, False)
    for t0, fo in ((T["afunda"], 1.0), (T["volta_l"], 0.9), (F.t_pousa, 1.0)):
        flash(cv, t, t0, fo)
    corte_fita(cv, t, T["um3"] - 0.02)
    cv.restore()


def regras_finais(cv, t, T):
    """'antes dos seis anos ... nunca pular': escurece, ícone do pula-pula, rótulos. Segura até a CTA."""
    if t < T["seis"] - 0.05:
        return
    cta = max(0.12, 1 - prog(t, T["manda"] - 0.3, T["manda"] + 0.2))
    cv.save(); cv.clipRect(CENA, True)
    img = _img("escurece_pulapula", CENA.width(), CENA.height(), lambda c: c.clear(_c(BG_OUT, 255)))
    _blit(cv, img, CENA.left(), CENA.top(), 0.9 * prog(t, T["seis"] - 0.05, T["seis"] + 0.25))
    a_i = prog(t, T["seis"] + 0.15, T["seis"] + 0.35) * cta
    icone_pulapula(cv, 540, 800, a_i, prog(t, T["nunca"], T["nunca"] + 0.5))
    a_s = prog(t, T["seis"], T["seis"] + 0.15) * cta
    rotulo(cv, T_SEIS, 540, 600, "#FFFFFF", a_s, tam=50, esc=max(0.01, e_back(prog(t, T["seis"], T["seis"] + 0.3))))
    a_n = prog(t, T["nunca"], T["nunca"] + 0.15) * cta
    rotulo(cv, T_NUNCA, 540, 1050, OURO, a_n, tam=60, esc=max(0.01, e_back(prog(t, T["nunca"], T["nunca"] + 0.3))))
    a_a = prog(t, T["academia"], T["academia"] + 0.25) * cta
    texto(cv, T_AAP, 540, 1140, F_BLACK, 32, "#9CC9FF", int(255 * a_a))
    cv.restore()


def rotulos(cv, t, T, F):
    """Os rótulos do `tela`, no alto da caixa, um por vez."""
    a = prog(t, T["afunda"], T["afunda"] + 0.12) * (1 - prog(t, T["pequeno2"] + 0.1, T["pequeno2"] + 0.4))
    rotulo(cv, T_AFUNDA, 540, 505, OURO, a, esc=max(0.01, e_back(prog(t, T["afunda"], T["afunda"] + 0.3))))
    a = prog(t, T["volta_l"], T["volta_l"] + 0.12) * (1 - prog(t, T["jogado"] + 0.2, T["jogado"] + 0.5))
    rotulo(cv, T_VOLTA, 540, 505, OURO, a, esc=max(0.01, e_back(prog(t, T["volta_l"], T["volta_l"] + 0.3))))
    a = prog(t, T["forca"], T["forca"] + 0.12) * (1 - prog(t, T["cai2"], T["cai2"] + 0.25))
    rotulo(cv, T_FORCA, 370, 505, OURO, a, tam=40, esc=max(0.01, e_back(prog(t, T["forca"], T["forca"] + 0.3))))
    a = prog(t, F.t_pousa, F.t_pousa + 0.12) * (1 - prog(t, T["menor"] - 0.1, T["menor"] + 0.2))
    rotulo(cv, T_TORTO, 540, 505, AMBAR, a, esc=max(0.01, e_back(prog(t, F.t_pousa, F.t_pousa + 0.3))))
    carimbo(cv, T_MACHUCA, 540, 530, -3, T["machuca"], t, dur=max(0.8, T["um3"] - T["machuca"] - 0.05), tam=52)
    a = prog(t, T["vez"], T["vez"] + 0.12) * (1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1))
    rotulo(cv, T_UM, 540, 470, OURO, a, tam=50, esc=max(0.01, e_back(prog(t, T["vez"], T["vez"] + 0.3))))


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep, F):
    fundo_cl(cv, t)
    cena(cv, t, T, F)
    regras_finais(cv, t, T)
    fim = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)
    cantoneiras(cv, fim)
    painel(cv, t, T, F, fim * (1 - prog(t, T["seis"] - 0.1, T["seis"] + 0.2)))
    rotulos(cv, t, T, F)
    capa(cv, t, T["agora"], ep["gancho"][0], ep["gancho"][1])
    selo_lenta(cv, lento_k(t, T) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    if t >= 0.5 / FPS:                                          # quadro 0 (capa): o gancho é o ÚNICO texto grande
        interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som
def _contatos(tf, f):
    if f == 2:
        return {"f2"} if (tf - TF_FITA2) % (G_CT + 0.62) < G_CT else set()
    out = set()
    if g_estado(tf)[0] in ("c", "c2"):
        out.add("g")
    if p_estado(tf)[0] in ("c", "ce") or (p_estado(tf)[0] == "t" and p_estado(tf)[1] < 0.3):
        out.add("p")
    return out


def batidas(T, F):
    """Instantes (vídeo) em que uma criança toca a lona com o filme andando para a frente."""
    out = []; x = 0.0; ant = None
    while x < T["seis"]:
        tp = F.tipo(x); tf = F.tf(x); f = fita(x, T)
        c = _contatos(tf, f)
        if ant is not None and tp in ("play", "lenta") and ant[0] == tp and ant[2] == f and 0 < tf - ant[1] < 0.2:
            for k in c - ant[3]:
                g = 0.25 if k != "p" else 0.18
                out.append((x, "tick" if tp == "lenta" else "thump", 0.35 if tp == "lenta" else g))
        ant = (tp, tf, f, c); x += 1 / 240
    return out


def sons(T, F):
    ev = batidas(T, F)
    ev += [(T["agora"], lambda: rebobinar(T["camera"] - T["agora"]), 0.9),
           (T["camera"], "pop", 0.55),
           (T["grande"], "pop", 0.35), (T["pequeno1"], "pop", 0.35),
           (T["afunda"], congelar, 1.0),
           (T["pequeno2"], lambda: som.whoosh(0.22, 11), 0.3),
           (T["volta_l"], congelar, 0.9), (T["volta_l"] + 0.05, "shimmer", 0.35),
           (T["jogado"], lambda: som.whoosh(0.5, 12), 0.45),
           (T["forca"], "shimmer", 0.45),
           (F.t_pousa, congelar, 1.0), (F.t_pousa + 0.06, "thump", 0.5),
           (T["menor"], lambda: som.whoosh(0.22, 13), 0.3),
           (T["machuca"], "thump", 0.6),
           (T["um3"] - 0.04, chiado, 0.7),
           (T["vez"], "pop", 0.55),
           (T["seis"], lambda: som.whoosh(0.3, 14), 0.35),
           (T["academia"], "tick", 0.3),
           (T["nunca"], "pop", 0.5), (T["nunca"] + 0.3, "ding", 0.45),
           (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T, F):
    return (0.0, 0.6, T["grande"] + 0.3, T["pequeno1"] + 0.3, T["agora"] + 0.25, T["camera"] + 0.15,
            T["camera"] + 0.6, T["cai1"] + 0.1, T["afunda"] + 0.3, T["pequeno2"] + 0.3, T["volta_l"] - 0.1,
            T["volta_l"] + 0.3, T["jogado"] + 0.4, T["forca"] + 0.4, T["dele"] + 0.1, T["cai2"] + 0.1,
            F.t_pousa + 0.25, T["por"] + 0.2, T["menor"] + 0.4, T["machuca"] + 0.3, T["um3"] + 0.3,
            T["vez"] + 0.4, T["regra"] + 0.2, T["seis"] + 0.4, T["academia"] + 0.4, T["nunca"] + 0.6,
            T["manda"] - 0.6, T["manda"] + 1.2, T["total"] - 1 / 30)


# ------------------------------------------------------------------ entrada (réplica do cf_comum.fazer_render, com Filme e mix próprio)
def render(ep, mp4, tmp, previa=False):
    roteiro = "\n".join(ep["roteiro"])
    voz_bruta, palavras = _voz.narrar(roteiro, _voz.RITMO_COMO_FUNCIONA, os.path.join(tmp, "voz"))
    voz_c, pal, tirado = comprimir(voz_bruta, palavras, respiro_cta=RESPIRO_CTA)
    pal = alinhar(pal, roteiro)
    T = ancoras(pal, ANCORAS)
    ordem = ("grande", "pequeno1", "agora", "camera", "cai1", "afunda", "pequeno2", "volta_l", "jogado", "forca",
             "dele", "cai2", "torto", "por", "menor", "machuca", "um3", "vez", "regra", "seis", "academia", "nunca",
             "manda")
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
