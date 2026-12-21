# -*- coding: utf-8 -*-
"""COMO FUNCIONA — "FIO FINO SEGURA / O PESO DO CORPO?" (fios tensionados do fixador circular).

Mesmo estilo e mesmas peças das cenas aprovadas (fundo azul-petróleo com partículas, tíbia marfim do
cf_alongamento, anel/haste/porca do fixador, osso novo dourado do desenha_regenerado, brilhos,
etiquetas e prancheta do cf_fixador_circular, legenda karaokê, selo e CTA com aviãozinho do cf_comum).
Só osso e aparelho, em desenho esquemático: NENHUMA perna/pele desenhada (nada de pele perfurada nem
ponto de entrada do fio), nada de sangue, nenhum vermelho (o foco da fratura é âmbar), nenhum número.

Quatro quadros, cada acontecimento disparado pela palavra falada (ANCORAS):
  * capa (vista de lado): a tíbia com dois anéis, cada um com dois fios finos CRUZADOS atravessando o
    osso, hastes entre os anéis e uma seta grande de cima para baixo (o peso). "fio": os fios do anel
    de cima brilham — FIO FINO; "peso": a seta empurra, os fios cedem um tiquinho e voltam — PESO DO
    CORPO.
  * "roda": a cena vira uma roda de bicicleta (pneu, aro, cubo e raios finos) — RODA DE BICICLETA;
    "raio": os raios aparecem frouxos, ondulando — RAIO FINO; "esticado": todos ficam retos de uma
    vez, com ping e brilho — carimbo ESTICADO.
  * "fixador": a roda vira o anel do fixador visto de cima (aro → anel de aço com furos, cubo → corte
    do osso, raios somem) — FIXADOR CIRCULAR; "fios"/"atravessam": dois fios crescem de um lado ao
    outro do anel passando pelo osso — FIO; "osso": OSSO; "esticados": setinhas puxam as pontas para
    fora e os fios, antes frouxos, ficam retos — ESTICADOS NO ANEL; "anel": o anel brilha;
    "cruzados": acende o ângulo entre os dois fios — CRUZADOS; "seguram": setas empurram o osso de
    vários lados e ele não sai do lugar — SEGURAM O OSSO NO LUGAR.
  * "ainda": volta a vista de lado. A cada passo (ciclos da seta de cima), os fios do anel de cima
    cedem como uma cama elástica e o pedaço de cima desce um tiquinho NO EIXO do osso (micromovimento
    axial), fechando e abrindo o foco âmbar — SE MEXE / UM POUQUINHO, A CADA PASSO; "estimula":
    o foco se enche de osso novo dourado e brilha em "colar" — ESTIMULA A COLAR.
  * "quanto"/"quando"/"depende": o fundo escurece; QUANTO PESO?, QUANDO? e o cartão com prancheta
    DEPENDE DO PLANO DE CADA CASO (os passos param).
O deslocamento é ESQUEMÁTICO e exagerado para ser visível; não vai número para a tela.
Cena PRESA ao roteiro pelas palavras-âncora (roteiro sem elas = KeyError, não vídeo torto).
Todo texto desenhado está em ep["tela"] (o render recusa o vídeo se não estiver).
"""
import math

import skia

from .cf_alongamento import (ACO, ACO_ESC, ACO_HL, CX, F_BLACK, F_SEMI, HASTE, NOVO_G, OSSO_B, OSSO_C, OSSO_L,
                             OURO, RX, RY, Y_BASE, Y_TOPO, C, anel, brilhos, clamp, desenha_regenerado, e_back,
                             e_inout, e_out, fundo, haste, larg_texto, lerp, lerpc, paint, path_osso_inf,
                             path_osso_sup, porca, prog, sombra_osso, texto)
from .cf_comum import capa, carimbo, fazer_render, interface, selo_como_funciona
from .cf_fixador_circular import cartao, etiqueta, prancheta

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "fio": ("fio", 1, False), "fino": ("fino", 1, False), "peso": ("peso", 1, False), "corpo": ("corpo", 1, False),
    "roda": ("roda", 1, False), "raio": ("raio", 1, False), "fino2": ("fino", 2, False),
    "esticado": ("esticado", 1, False), "fixador": ("fixador", 1, False), "fios": ("fios", 1, False),
    "atravessam": ("atravessam", 1, False), "osso": ("osso", 1, False), "esticados": ("esticados", 1, False),
    "anel": ("anel", 1, False), "cruzados": ("cruzados", 1, False), "seguram": ("seguram", 1, False),
    "lugar": ("lugar", 1, False), "ainda": ("ainda", 1, False), "mexer": ("mexer", 1, False),
    "pouquinho": ("pouquinho", 1, False), "passo": ("passo", 1, False), "estimula": ("estimula", 1, False),
    "colar": ("colar", 1, False), "quanto": ("quanto", 1, False), "quando": ("quando", 1, False),
    "depende": ("depende", 1, False), "caso": ("caso", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"fio", "fino", "peso", "corpo", "roda", "bicicleta", "raio", "esticado", "fixador", "fios",
            "atravessam", "esticados", "anel", "cruzados", "seguram", "lugar", "mexer", "pouquinho", "passo",
            "estimula", "colar", "quanto", "quando", "depende", "plano", "caso"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
T_FIO_FINO, T_PESO = "FIO FINO", "PESO DO CORPO"
T_RODA, T_RAIO, T_ESTICADO = "RODA DE BICICLETA", "RAIO FINO", "ESTICADO"
T_FIX, T_FIO, T_OSSO = "FIXADOR CIRCULAR", "FIO", "OSSO"
T_NO_ANEL, T_CRUZ, T_SEGURA = "ESTICADOS NO ANEL", "CRUZADOS", "SEGURAM O OSSO NO LUGAR"
T_MEXE = ("SE MEXE", "UM POUQUINHO")
T_PASSO, T_COLAR = "A CADA PASSO", "ESTIMULA A COLAR"
T_QPESO, T_QUANDO, T_PLANO = "QUANTO PESO?", "QUANDO?", "DEPENDE DO PLANO DE CADA CASO"
T_ILUS = "desenho ilustrativo"

AZUL = "#9CC9FF"
AMBAR = "#7A5420"
AMBAR_CL = "#FFC46B"
FIO_C = "#E4ECF3"
FUNDO_CARTAO = "#0B1824"

# ------------------------------------------------------------------ geometria: vista de lado (mundo)
FOCO = 743
Y_C, GAP = 742, 18                    # foco da fratura (âmbar) entre os dois anéis
Y_AN = (520, 965)                     # anel de cima (pedaço de cima) e anel de baixo (pedaço de baixo)
X_HASTE = 204
D_MAX = 10.0                          # o "tiquinho" do micromovimento (esquemático; não vai para a tela)
CAM_LADO = (400, 810, 0.78)           # (x do eixo na tela, y do FOCO na tela, escala)

# ------------------------------------------------------------------ geometria: roda e anel (tela)
RC = (540, 770)                       # centro da roda / do anel
R_RODA, R_ANEL = 300, 262
N_RAIOS = 20
# os dois fios do anel visto de cima: (ângulo em graus, deslocamento do ponto de passagem no osso)
FIOS_TOPO = ((16, (5, -7)), (-44, (-5, 5)))


# ------------------------------------------------------------------ utilidades
def jan(t, a, b, f=0.25):
    return prog(t, a, a + f) * (1 - prog(t, b - f, b))


def pulso_em(t, t0, dur=0.5):
    k = t - t0
    return 0.0 if k < 0 or k > dur else math.sin(math.pi * k / dur)


def ciclo_passo(t, T):
    """Micromovimento a cada passo: 0..1 (desce e volta) entre "mexer" e "quanto"."""
    t0, t1, per = T["mexer"] - 0.15, T["quanto"] - 0.2, 0.62
    if not t0 <= t < t1:
        return 0.0
    f = ((t - t0) % per) / per
    return math.sin(math.pi * f / 0.5) if f < 0.5 else 0.0


def inicios_passo(T):
    t0, t1, per = T["mexer"] - 0.15, T["quanto"] - 0.2, 0.62
    out, k = [], 0
    while t0 + k * per < t1 - 0.1:
        out.append(t0 + k * per); k += 1
    return out


def na_lado(x, y):
    sx, sy, s = CAM_LADO
    return sx + (x - CX) * s, sy + (y - FOCO) * s


def peca(cv, pth, a=1.0):
    cv.drawPath(pth, paint("#000000", int(70 * a), blur=14))
    cv.drawPath(pth, paint(OSSO_C, int(255 * a), shader=sombra_osso()))
    cv.drawPath(pth, paint(OSSO_L, int(150 * a), "stroke", 2.5))


def seta_baixo(cv, x, y_ponta, comp, a, larg=40):
    if a <= 0:
        return
    p = skia.Path()
    p.moveTo(x - larg / 2, y_ponta - comp); p.lineTo(x + larg / 2, y_ponta - comp)
    p.lineTo(x + larg / 2, y_ponta - 46); p.lineTo(x + larg + 8, y_ponta - 46); p.lineTo(x, y_ponta)
    p.lineTo(x - larg - 8, y_ponta - 46); p.lineTo(x - larg / 2, y_ponta - 46); p.close()
    cv.drawPath(p, paint(NOVO_G, int(90 * a), blur=14))
    cv.drawPath(p, paint(OURO, int(255 * a)))
    cv.drawPath(p, paint("#8A6512", int(255 * a), "stroke", 3))


# ------------------------------------------------------------------ vista de lado
def fio_lado(cv, y, d, a, brilho=0.0):
    """Os dois fios cruzados de um anel (em perspectiva), presos nas bordas do anel; no meio passam
    pelo osso e cedem `d` junto com ele (curva suave: cama elástica)."""
    if a <= 0:
        return
    for s in (-1, 1):
        x0, y0 = CX - RX + 18, y - 14 * s
        x1, y1 = CX + RX - 18, y + 14 * s
        p = skia.Path(); p.moveTo(x0, y0); p.quadTo(CX, y + 2 * d, x1, y1)
        if brilho > 0:
            cv.drawPath(p, paint(NOVO_G, int(220 * brilho * a), "stroke", 18, blur=8))
        cv.drawPath(p, paint("#000000", int(80 * a), "stroke", 9, blur=3))
        cv.drawPath(p, paint(lerpc(FIO_C, "#FFF4D0", brilho), int(255 * a), "stroke", 5))
        for xx, yy in ((x0, y0), (x1, y1)):                       # presilhas no anel
            cv.drawCircle(xx, yy, 7, paint(ACO_ESC, int(255 * a)))
            cv.drawCircle(xx, yy, 7, paint(OURO, int(220 * a), "stroke", 2))


def cena_lado(cv, t, T, a, d, brilho_fio=0.0, dens=0.0, brilho_foco=0.0):
    if a <= 0:
        return
    sx, sy, s = CAM_LADO
    cv.saveLayerAlpha(None, int(255 * a)) if a < 1 else cv.save()
    cv.translate(sx, sy); cv.scale(s, s); cv.translate(-CX, -FOCO)
    for y in Y_AN:
        anel(cv, y, 0, 1.0, "tras")
    # osso: pedaço de cima (desce d junto com os fios de cima) e pedaço de baixo (parado)
    cv.save(); cv.translate(0, d)
    peca(cv, path_osso_sup(Y_TOPO, Y_C))
    cv.drawRect(skia.Rect(CX - 16, Y_TOPO + 250, CX + 16, Y_C), paint(OSSO_B, 60, blur=6))
    cv.restore()
    peca(cv, path_osso_inf(Y_C + GAP, Y_BASE))
    cv.drawRect(skia.Rect(CX - 16, Y_C + GAP, CX + 16, Y_BASE - 190), paint(OSSO_B, 60, blur=6))
    # o foco da fratura: âmbar (nunca vermelho), e o osso novo dourado quando "estimula"
    y0, y1 = Y_C + d, Y_C + GAP
    h = HASTE / 2 - 2
    if y1 - y0 > 1:
        cv.drawRect(skia.Rect(CX - h, y0, CX + h, y1), paint(AMBAR, int(255 * clamp(0.55 + 0.45 * (1 - dens)))))
        if dens > 0:
            desenha_regenerado(cv, y0, y1, dens, brilho_foco, 0.0, t)
    if brilho_foco > 0:
        cv.drawRect(skia.Rect(CX - h - 24, Y_C - 16, CX + h + 24, Y_C + GAP + 16),
                    paint(NOVO_G, int(130 * brilho_foco), blur=22))
    # hastes e porcas entre os dois anéis
    for sxh in (-1, 1):
        x = CX + sxh * X_HASTE
        haste(cv, x, Y_AN[0] - 60, Y_AN[0], 1.0)
        haste(cv, x, Y_AN[0], Y_AN[1], 1.0, rosca=True)
        haste(cv, x, Y_AN[1], Y_AN[1] + 60, 1.0)
        porca(cv, x, Y_AN[0] + 22, sxh * 15, 1.0)
        porca(cv, x, Y_AN[1] - 22, -sxh * 15, 1.0)
    fio_lado(cv, Y_AN[0], d, 1.0, brilho_fio)
    fio_lado(cv, Y_AN[1], 0.0, 1.0, 0.0)
    for y in Y_AN:
        anel(cv, y, 0, 1.0, "frente")
    cv.restore()


# ------------------------------------------------------------------ roda de bicicleta / anel visto de cima
def ponto_aro(ang, r):
    a = math.radians(ang)
    return RC[0] + r * math.cos(a), RC[1] + r * math.sin(a)


def osso_corte(cv, cx, cy, esc, a, brilho=0.0):
    """Corte do osso visto de cima (triângulo arredondado da tíbia, com o canal): esquemático."""
    if a <= 0:
        return
    pts = [(0, -66), (62, 42), (-58, 46)]
    p = skia.Path()
    mid = lambda i: ((pts[i][0] + pts[(i + 1) % 3][0]) / 2, (pts[i][1] + pts[(i + 1) % 3][1]) / 2)
    m0 = mid(2); p.moveTo(cx + m0[0] * esc, cy + m0[1] * esc)
    for i in range(3):
        mi = mid(i)
        p.quadTo(cx + pts[i][0] * esc, cy + pts[i][1] * esc, cx + mi[0] * esc, cy + mi[1] * esc)
    p.close()
    if brilho > 0:
        cv.drawPath(p, paint(NOVO_G, int(170 * brilho * a), "stroke", 26, blur=16))
    sh = skia.GradientShader.MakeRadial(skia.Point(cx - 10 * esc, cy - 12 * esc), 80 * esc, [C(OSSO_C), C(OSSO_B)])
    cv.drawPath(p, paint("#000000", int(80 * a), blur=12))
    cv.drawPath(p, paint(OSSO_C, int(255 * a), shader=sh))
    cv.drawPath(p, paint(OSSO_L, int(200 * a), "stroke", 3))
    cv.drawCircle(cx + 2 * esc, cy + 6 * esc, 17 * esc, paint("#C9B48D", int(255 * a)))
    cv.drawCircle(cx + 2 * esc, cy + 6 * esc, 17 * esc, paint(OSSO_L, int(160 * a), "stroke", 2))


def roda(cv, t, T, a, m, k_tens):
    """Roda de bicicleta; `m` 0..1 a transforma no anel do fixador visto de cima (pneu e raios somem,
    o aro vira o anel de aço com furos, o cubo vira o corte do osso). `k_tens`: raios esticados."""
    if a <= 0:
        return
    cx, cy = RC
    R = lerp(R_RODA, R_ANEL, e_inout(m))
    cv.saveLayerAlpha(None, int(255 * a)) if a < 1 else cv.save()
    # pneu
    a_pn = 1 - m
    if a_pn > 0:
        cv.drawCircle(cx, cy, R + 14, paint("#000000", int(90 * a_pn), "stroke", 34, blur=10))
        cv.drawCircle(cx, cy, R + 14, paint("#28333D", int(255 * a_pn), "stroke", 30))
        cv.drawCircle(cx, cy, R + 24, paint("#3A4754", int(255 * a_pn), "stroke", 4))
    # raios (finos): frouxos ondulam; esticados ficam retos
    a_r = 1 - clamp(m * 1.6)
    if a_r > 0:
        folga = 18 * (1 - k_tens)
        bril = pulso_em(t, T["esticado"], 0.7)
        for i in range(N_RAIOS):
            ang = i * 360 / N_RAIOS
            hx, hy = ponto_aro(ang + (13 if i % 2 else -13), 30)
            ex, ey = ponto_aro(ang, R - 10)
            mx, my = (hx + ex) / 2, (hy + ey) / 2
            nx, ny = -(ey - hy), (ex - hx)
            nl = math.hypot(nx, ny) or 1
            sag = folga * (1 if i % 2 else -1) * (0.75 + 0.25 * math.sin(t * 6 + i))
            p = skia.Path(); p.moveTo(hx, hy); p.quadTo(mx + nx / nl * 2 * sag, my + ny / nl * 2 * sag, ex, ey)
            if bril > 0:
                cv.drawPath(p, paint(NOVO_G, int(150 * bril * a_r), "stroke", 10, blur=7))
            cv.drawPath(p, paint(FIO_C, int(235 * a_r), "stroke", 3))
    # aro -> anel
    cor = lerpc("#C4D0DC", ACO, m)
    cv.drawCircle(cx, cy, R, paint("#000000", 80, "stroke", 26, blur=8))
    cv.drawCircle(cx, cy, R, paint(cor, 255, "stroke", lerp(16, 24, m)))
    cv.drawCircle(cx, cy, R - 6, paint(ACO_HL, 150, "stroke", 3))
    if m > 0:
        for i in range(24):                                          # furos do anel
            x, y = ponto_aro(i * 15 + 7.5, R)
            cv.drawCircle(x, y, 4, paint(ACO_ESC, int(255 * m)))
    # cubo -> osso
    a_cubo = 1 - clamp(m * 2)
    if a_cubo > 0:
        cv.drawCircle(cx, cy, 40, paint("#8FA3B8", int(255 * a_cubo)))
        cv.drawCircle(cx, cy, 40, paint(ACO_ESC, int(255 * a_cubo), "stroke", 3))
        cv.drawCircle(cx, cy, 14, paint(ACO_ESC, int(255 * a_cubo)))
    cv.restore()


def fio_topo(ang, desloc):
    """Pontas (no anel) e direção de um fio que passa por RC + desloc com o ângulo dado."""
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ox, oy = desloc
    b = ox * ux + oy * uy
    c = ox * ox + oy * oy - R_ANEL ** 2
    s = math.sqrt(b * b - c)
    p0 = (RC[0] + ox + (-b - s) * ux, RC[1] + oy + (-b - s) * uy)
    p1 = (RC[0] + ox + (-b + s) * ux, RC[1] + oy + (-b + s) * uy)
    return p0, p1, (ux, uy)


def fios_topo(cv, t, T, a, salto=(0.0, 0.0)):
    """Os dois fios do anel visto de cima: crescem ("atravessam"), frouxos, e ficam retos ("esticados")."""
    if a <= 0:
        return
    tens = e_back(prog(t, T["esticados"], T["esticados"] + 0.35))
    bril = max(pulso_em(t, T["esticados"] + 0.05, 0.8), pulso_em(t, T["cruzados"], 0.9))
    for k, (ang, desl) in enumerate(FIOS_TOPO):
        p0, p1, (ux, uy) = fio_topo(ang, desl)
        g = e_out(prog(t, T["atravessam"] - 0.1 + 0.25 * k, T["atravessam"] + 0.4 + 0.25 * k))
        if t < T["fios"] - 0.1:
            g = 0.0
        if g <= 0:
            continue
        mx, my = (p0[0] + p1[0]) / 2 + salto[0], (p0[1] + p1[1]) / 2 + salto[1]
        sag = 26 * (1 - tens) * (1 if k == 0 else -1)
        cx_, cy_ = 2 * mx - (p0[0] + p1[0]) / 2 - uy * 2 * sag, 2 * my - (p0[1] + p1[1]) / 2 + ux * 2 * sag
        n = 40
        pts = []
        for i in range(int(n * g) + 1):
            u = i / n
            pts.append(((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * cx_ + u * u * p1[0],
                        (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * cy_ + u * u * p1[1]))
        if len(pts) < 2:
            continue
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        if bril > 0:
            cv.drawPath(p, paint(NOVO_G, int(190 * bril * a), "stroke", 14, blur=8))
        cv.drawPath(p, paint("#000000", int(70 * a), "stroke", 7, blur=3))
        cv.drawPath(p, paint(FIO_C, int(255 * a), "stroke", 4))
        for q in (p0,) + ((p1,) if g > 0.98 else ()):                 # presilhas no anel
            cv.drawCircle(q[0], q[1], 12, paint(ACO_ESC, int(255 * a)))
            cv.drawCircle(q[0], q[1], 12, paint(OURO, int(255 * a), "stroke", 3))
        # setinhas puxando as pontas para fora ("esticados")
        ks = t - T["esticados"]
        if 0 <= ks < 0.9 and g > 0.98:
            aa = a * math.sin(math.pi * ks / 0.9)
            for q, sg in ((p0, -1), (p1, 1)):
                dx, dy = ux * sg, uy * sg
                b0 = 26 + 30 * e_out(clamp(ks / 0.5))
                xa, ya = q[0] + dx * b0, q[1] + dy * b0
                xb, yb = q[0] + dx * (b0 + 34), q[1] + dy * (b0 + 34)
                cv.drawLine(xa, ya, xb, yb, paint(OURO, int(255 * aa), "stroke", 6))
                pa = skia.Path(); pa.moveTo(xb + dx * 12, yb + dy * 12)
                pa.lineTo(xb - dy * 11, yb + dx * 11); pa.lineTo(xb + dy * 11, yb - dx * 11); pa.close()
                cv.drawPath(pa, paint(OURO, int(255 * aa)))


def angulo_cruz(cv, t, T, a):
    """Arco dourado entre os dois fios no cruzamento ("cruzados")."""
    if a <= 0:
        return
    r = 112
    a0, a1 = FIOS_TOPO[1][0], FIOS_TOPO[0][0]                        # -44° .. 16°
    pr = e_out(prog(t, T["cruzados"], T["cruzados"] + 0.4))
    rect = skia.Rect(RC[0] - r, RC[1] - r, RC[0] + r, RC[1] + r)
    cv.drawArc(rect, a0, (a1 - a0) * pr, False, paint(NOVO_G, int(140 * a), "stroke", 16, blur=8))
    cv.drawArc(rect, a0, (a1 - a0) * pr, False, paint(OURO, int(255 * a), "stroke", 6))
    rect2 = skia.Rect(RC[0] - r, RC[1] - r, RC[0] + r, RC[1] + r)
    cv.drawArc(rect2, a0 + 180, (a1 - a0) * pr, False, paint(OURO, int(255 * a), "stroke", 6))


def empurroes(cv, t, T, a):
    """"seguram": setas empurram o osso de vários lados; ele estremece e não sai do lugar."""
    if a <= 0:
        return
    for i, ang in enumerate((200, 290, 20, 110)):
        k = pulso_em(t, T["seguram"] + 0.12 * i, 0.55)
        if k <= 0:
            continue
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d0 = 150 - 26 * k
        x0, y0 = RC[0] + ux * (d0 + 60), RC[1] + uy * (d0 + 60)
        x1, y1 = RC[0] + ux * d0, RC[1] + uy * d0
        cv.drawLine(x0, y0, x1, y1, paint(AZUL, int(255 * a * k), "stroke", 8))
        pa = skia.Path(); pa.moveTo(x1 - ux * 18, y1 - uy * 18)
        pa.lineTo(x1 - uy * 15, y1 + ux * 15); pa.lineTo(x1 + uy * 15, y1 - ux * 15); pa.close()
        cv.drawPath(pa, paint(AZUL, int(255 * a * k)))


# ------------------------------------------------------------------ peças de tela
def titulo(cv, s, y, a, tam=56, cor="#FFFFFF"):
    if a <= 0:
        return
    texto(cv, s, CX, y - 14 * (1 - e_out(a)), F_BLACK, tam, cor, int(255 * a), contorno=9)


def cartao_c(cv, s, y, a, tam=42, cor=OURO):
    """cartao() centrado na largura."""
    lw = larg_texto(s, F_BLACK, tam)
    cartao(cv, s, CX - (lw + 48) / 2, y, a, tam=tam, cor=cor, dx_entrada=0)


def cartao_plano(cv, y, a):
    if a <= 0:
        return
    tam = 40
    lw = larg_texto(T_PLANO, F_BLACK, tam); wt = 28 + 64 + 22 + lw + 30
    x0 = CX - wt / 2; y0 = y - 16 * (1 - e_out(a))
    rr = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + wt, y0 + 104), 20, 20)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(230 * a))); cv.drawRRect(rr, paint(OURO, int(255 * a), "stroke", 3))
    prancheta(cv, x0 + 28, y0 + 15, a)
    texto(cv, T_PLANO, x0 + 28 + 64 + 22, y0 + 66, F_BLACK, tam, "#FFFFFF", int(255 * a), centro=False)


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    t_cta = T["manda"] - 0.15

    # transições entre os quadros
    a1 = 1 - prog(t, T["roda"] - 0.3, T["roda"] - 0.05)               # lado (capa)
    a2 = prog(t, T["roda"] - 0.3, T["roda"] - 0.05) * (1 - prog(t, T["ainda"] - 0.3, T["ainda"] - 0.05))
    a4 = prog(t, T["ainda"] - 0.3, T["ainda"] - 0.05)                  # lado (passos)
    dim = 1 - 0.65 * prog(t, T["quanto"] - 0.25, T["quanto"] + 0.05)  # fundo escurece nas perguntas

    # ---- quadro 1: lado, com a seta do peso
    d_peso = D_MAX * pulso_em(t, T["peso"] + 0.05, 0.6)
    brilho_fio = jan(t, T["fio"] - 0.05, T["peso"] - 0.05, 0.15) * (0.6 + 0.4 * math.sin(t * 10))
    cena_lado(cv, t, T, a1, d_peso, brilho_fio=brilho_fio)
    if a1 > 0:
        xs, ys = na_lado(CX, Y_TOPO)
        seta_baixo(cv, xs, ys - 4 + d_peso * CAM_LADO[2] - 30 * pulso_em(t, T["peso"] - 0.25, 0.3), 120, a1)

    # ---- quadros 2 e 3: roda -> anel visto de cima
    if a2 > 0:
        cv.save()
        ent = e_back(prog(t, T["roda"] - 0.3, T["roda"] + 0.15))
        esc = lerp(0.55, 1.0, ent)
        cv.translate(RC[0], RC[1]); cv.scale(esc, esc); cv.translate(-RC[0], -RC[1])
        m = prog(t, T["fixador"] - 0.15, T["fixador"] + 0.4)
        k_tens = e_back(prog(t, T["esticado"] - 0.05, T["esticado"] + 0.3))
        roda(cv, t, T, a2, m, k_tens)
        # o osso visto de cima (nasce do cubo); estremece nos empurrões mas não sai do lugar
        tremor = sum(pulso_em(t, T["seguram"] + 0.12 * i, 0.55) for i in range(4))
        sx_, sy_ = 2.5 * math.sin(t * 60) * min(1.0, tremor), 2.0 * math.cos(t * 53) * min(1.0, tremor)
        bril_osso = pulso_em(t, T["osso"], 0.7) + 0.8 * pulso_em(t, T["lugar"], 0.9)
        cv.saveLayerAlpha(None, int(255 * a2)) if a2 < 1 else cv.save()
        osso_corte(cv, RC[0] + sx_, RC[1] + sy_, lerp(0.6, 1.3, e_out(m)), clamp(m * 2 - 0.3), min(1.0, bril_osso))
        fios_topo(cv, t, T, 1.0, salto=(sx_, sy_))
        angulo_cruz(cv, t, T, jan(t, T["cruzados"] - 0.05, T["seguram"] + 0.3, 0.15))
        empurroes(cv, t, T, 1.0)
        bril_anel = pulso_em(t, T["anel"], 0.8)
        if bril_anel > 0:
            cv.drawCircle(RC[0], RC[1], R_ANEL, paint(ACO_HL, int(170 * bril_anel), "stroke", 30, blur=12))
            cv.drawCircle(RC[0], RC[1], R_ANEL, paint("#FFFFFF", int(230 * bril_anel), "stroke", 5))
        cv.restore()
        cv.restore()
        brilhos(cv, RC[0], RC[1], t, T["esticado"] + 0.05, n=16, raio=280)
        brilhos(cv, RC[0], RC[1], t, T["lugar"], n=12, raio=170)

    # ---- quadro 4: lado, micromovimento a cada passo; osso novo no foco
    if a4 > 0:
        cp = ciclo_passo(t, T)
        d = D_MAX * cp
        dens = e_inout(prog(t, T["estimula"] - 0.05, T["colar"] + 0.6))
        bf = max(pulso_em(t, T["colar"], 1.0), 0.35 * dens * (1 - prog(t, T["quanto"] - 0.3, T["quanto"])))
        cv.saveLayerAlpha(None, int(255 * dim)) if dim < 1 else cv.save()
        cena_lado(cv, t, T, a4, d, brilho_fio=0.7 * cp, dens=dens, brilho_foco=bf)
        xs, ys = na_lado(CX, Y_TOPO)
        a_seta = a4 * jan(t, T["mexer"] - 0.3, T["quanto"] - 0.1, 0.2)
        seta_baixo(cv, xs, ys - 4 + d * CAM_LADO[2] - 26 * (1 - cp) * (a_seta > 0), 120, a_seta)
        # setinha dupla no foco: o "tiquinho" no eixo do osso
        a_dupla = a4 * jan(t, T["mexer"] - 0.05, T["estimula"], 0.2)
        if a_dupla > 0:
            xg, yg = na_lado(CX - HASTE / 2 - 34, Y_C + GAP / 2)
            for sg in (-1, 1):
                yy = yg + sg * (16 + 6 * cp)
                pa = skia.Path(); pa.moveTo(xg, yy + sg * 14); pa.lineTo(xg - 11, yy); pa.lineTo(xg + 11, yy); pa.close()
                cv.drawPath(pa, paint(AZUL, int(255 * a_dupla)))
            cv.drawLine(xg, yg - 16, xg, yg + 16, paint(AZUL, int(255 * a_dupla), "stroke", 4))
        cv.restore()
        xf, yf = na_lado(CX, Y_C + GAP / 2)
        brilhos(cv, xf, yf, t, T["colar"] + 0.05, n=14, raio=150)

    # ================= rótulos (fora da câmera)
    X_COL = 650
    # quadro 1
    a = jan(t, T["fio"] - 0.05, T["roda"] - 0.3)
    xa, ya = na_lado(CX + 112, Y_AN[0] + 7)
    etiqueta(cv, [(T_FIO_FINO, F_BLACK, 38, "#FFFFFF")], X_COL, 560, (xa, ya), FIO_C, a)
    a = jan(t, T["peso"] - 0.05, T["roda"] - 0.3)
    xs, ys = na_lado(CX, Y_TOPO)
    etiqueta(cv, [(T_PESO, F_BLACK, 38, OURO)], X_COL - 80, 400, (xs + 30, ys - 80), OURO, a)
    # quadro 2: roda
    titulo(cv, T_RODA, 340, jan(t, T["roda"] - 0.05, T["fixador"] - 0.1, 0.2))
    a = jan(t, T["raio"] - 0.05, T["fixador"] - 0.15, 0.2)
    xr, yr = ponto_aro(126, 200)
    etiqueta(cv, [(T_RAIO, F_BLACK, 38, "#FFFFFF")], 60, 1110, (xr, yr), FIO_C, a)
    carimbo(cv, T_ESTICADO, 770, 1168, -6, T["esticado"] + 0.05, t, dur=min(1.6, T["fixador"] - T["esticado"] - 0.1), tam=58)
    # quadro 3: anel visto de cima
    titulo(cv, T_FIX, 340, jan(t, T["fixador"] - 0.05, T["ainda"] - 0.25, 0.2))
    a = jan(t, T["fios"] - 0.05, T["cruzados"] - 0.1, 0.2)
    p0, p1, _ = fio_topo(*FIOS_TOPO[0])
    etiqueta(cv, [(T_FIO, F_BLACK, 38, "#FFFFFF")], 870, 470, (lerp(RC[0], p1[0], 0.62), lerp(RC[1], p1[1], 0.62)), FIO_C, a)
    a = jan(t, T["osso"] - 0.05, T["cruzados"] - 0.1, 0.2)
    etiqueta(cv, [(T_OSSO, F_BLACK, 38, "#FFFFFF")], 40, 560, (RC[0] - 50, RC[1] - 10), OSSO_C, a)
    cartao_c(cv, T_NO_ANEL, 1085, jan(t, T["esticados"] + 0.05, T["cruzados"] - 0.05, 0.2))
    cartao_c(cv, T_CRUZ, 1085, jan(t, T["cruzados"] - 0.02, T["seguram"] - 0.05, 0.15))
    cartao_c(cv, T_SEGURA, 1085, jan(t, T["seguram"] + 0.05, T["ainda"] - 0.2, 0.2), tam=40)
    # quadro 4: passos
    a = jan(t, T["mexer"] - 0.05, T["estimula"] - 0.05, 0.2)
    xg, yg = na_lado(CX + HASTE / 2, Y_C + GAP / 2)
    etiqueta(cv, [(T_MEXE[0], F_BLACK, 38, "#FFFFFF"), (T_MEXE[1], F_BLACK, 38, "#FFFFFF")], X_COL, 700,
             (xg + 2, yg), AZUL, a, cresce=e_out(prog(t, T["pouquinho"] - 0.1, T["pouquinho"] + 0.15)))
    a = jan(t, T["passo"] - 0.05, T["quanto"] - 0.2, 0.2)
    etiqueta(cv, [(T_PASSO, F_BLACK, 38, OURO)], X_COL - 80, 400, (xs + 30, ys - 80), OURO, a)
    a = jan(t, T["estimula"] - 0.05, T["quanto"] - 0.2, 0.2)
    etiqueta(cv, [(T_COLAR, F_BLACK, 38, OURO)], X_COL - 20, 880, (xg + 2, yg + 6), OURO, a)
    # perguntas e o plano
    a_fim = 1 - prog(t, t_cta - 0.3, t_cta)
    cartao_c(cv, T_QPESO, 470, prog(t, T["quanto"] - 0.05, T["quanto"] + 0.2) * a_fim, tam=50)
    cartao_c(cv, T_QUANDO, 600, prog(t, T["quando"] - 0.05, T["quando"] + 0.2) * a_fim, tam=50)
    cartao_plano(cv, 760, prog(t, T["depende"] - 0.05, T["depende"] + 0.25) * a_fim)

    # aviso de ilustração
    a_il = prog(t, 2.5, 3.0) * a_fim
    if a_il > 0:
        lw = larg_texto(T_ILUS, F_SEMI, 28)
        texto(cv, T_ILUS, 1036 - lw, 1236, F_SEMI, 28, AZUL, int(200 * a_il), centro=False, contorno=5)

    capa(cv, t, T["corpo"] + 0.25, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["corpo"] + 0.6, T["corpo"] + 0.95) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som e prévias
def sons(T):
    ev = [(0.05, "whoosh", 0.35), (T["fio"], "shimmer", 0.45), (T["peso"] - 0.25, "whoosh", 0.4),
          (T["peso"] + 0.05, "thump", 0.85), (T["roda"] - 0.3, "whoosh", 0.6), (T["roda"] + 0.05, "pop", 0.5),
          (T["raio"], "tick", 0.5), (T["esticado"], "ping", 0.8), (T["esticado"] + 0.05, "shimmer", 0.6),
          (T["fixador"] - 0.15, "whoosh", 0.5), (T["fixador"] + 0.3, "ping", 0.6), (T["atravessam"], "whoosh", 0.35),
          (T["atravessam"] + 0.25, "whoosh", 0.3), (T["osso"], "pop", 0.5), (T["esticados"], "click", 0.8),
          (T["esticados"] + 0.1, "ping", 0.7), (T["anel"], "shimmer", 0.5), (T["cruzados"], "pop", 0.55)]
    ev += [(T["seguram"] + 0.12 * i + 0.2, "tick", 0.55) for i in range(4)]
    ev += [(T["lugar"], "thump", 0.6), (T["ainda"] - 0.3, "whoosh", 0.5)]
    ev += [(tp + 0.15, "thump", 0.45) for tp in inicios_passo(T)]          # cada passo
    ev += [(T["estimula"], "shimmer", 0.6), (T["colar"] + 0.05, "ding", 0.55), (T["quanto"], "pop", 0.55),
           (T["quando"], "pop", 0.55), (T["depende"], "thump", 0.6), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["peso"] + 0.3, T["raio"] + 0.3, T["esticado"] + 0.45, T["fixador"] + 0.6, T["osso"] + 0.3,
            T["esticados"] + 0.4, T["cruzados"] + 0.4, T["seguram"] + 0.4, T["pouquinho"] + 0.4,
            T["estimula"] + 0.4, T["colar"] + 0.5, T["depende"] + 0.6, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=2.0)
