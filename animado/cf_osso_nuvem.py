# -*- coding: utf-8 -*-
"""COMO FUNCIONA — o osso novo no raio-X ("OSSO NOVO NO RAIO-X: / POR QUE PARECE NUVEM?").

Mesmo estilo e mesmas peças das cenas aprovadas (cf_alongamento: tíbia, fundo, brilhos, paleta; cf_regra_milimetro:
etiqueta com linha até o ponto, tracejado). O "raio-X" é um PAINEL DESENHADO, com o rótulo RAIO-X (ESQUEMA) no alto
e "desenho ilustrativo" embaixo: formas chapadas, sem textura, sem ruído, sem nome, data ou marcador de lado — nada
que se leia como exame real. Dentro dele, a tíbia em cinza-azulado com as paredes (corticais) mais claras, o espaço
do alongamento no meio e o fixador visto de lado (anéis como barras, hastes e fios finos). Cada coisa é disparada
pela palavra falada (ANCORAS):
  * capa (t=0): o gancho e o painel, centralizado, com o osso e o espaço ESCURO no meio (a pergunta se entende
    sozinha); pouco antes de "escuro" o painel desliza para a esquerda e abre a coluna dos rótulos;
  * "escuro": um contorno tracejado pulsa em volta do espaço (ESPAÇO ESCURO); "cadê": um "?" dourado salta no vão;
  * "formando": por baixo do escuro aparece o fantasma dourado do osso novo (fibras no sentido da tração, contorno
    tracejado) — OSSO NOVO / SE FORMANDO; "cálcio": três grãozinhos claros, poucos (POUCO CÁLCIO); "mostra" (2ª):
    o fantasma apaga quase todo, o raio-X continua escuro (QUASE NÃO MOSTRA);
  * "semanas": um calendário sem número vira folhas (COM AS SEMANAS); "nuvem": pontinhos claros nascem no vão, a
    partir das duas pontas do osso (nuvem tênue: NUVEM CLARA); "chegando": grãos claros correm das pontas para o vão
    e a nuvem engrossa (CÁLCIO CHEGANDO);
  * "densa": a nuvem fecha o vão (NUVEM DENSA); "parede" (1ª): as duas bordas do vão viram parede contínua, da mesma
    cor clara das corticais do osso, com um brilho que corre de ponta a ponta (PAREDE DO OSSO);
  * "vista": o painel encolhe para a esquerda (FRENTE) e entra um segundo painel à direita (PERFIL), o mesmo osso
    visto de lado; "volta": as paredes ganham um tique, uma por vez — 3 das 4 (as duas da frente e uma do perfil);
    a 4ª fica tracejada, ainda se formando (QUASE TODA A VOLTA); "decidir": AJUDA A DECIDIR; "aparelho": os anéis do
    fixador pulsam em dourado nos dois painéis (A HORA DE TIRAR O APARELHO). Nenhuma retirada, nenhum prazo;
  * "manda": CTA com o aviãozinho por cima dos dois painéis.
Todo texto desenhado está em ep["tela"] (o render recusa o vídeo se não estiver). Nenhum número na tela.
"""
import math

import numpy as np
import skia

from .cf_comum import capa, fazer_render, interface, selo_como_funciona
from .cf_alongamento import (CX, F_BLACK, F_SEMI, HASTE, NOVO, OURO, brilhos, clamp, e_back, e_inout, e_out,
                             fundo, lerp, lerpc, paint, path_osso_inf, path_osso_sup, prog, texto)
from .cf_regra_milimetro import etiqueta, tracejado

ANCORAS = {
    "escuro": ("escuro", 1, False), "cade": ("cadê", 1, False), "formando": ("formando", 1, False),
    "calcio1": ("cálcio", 1, False), "quase1": ("quase", 1, False), "mostra2": ("mostra", 2, False),
    "semanas": ("semanas", 1, False), "nuvem1": ("nuvem", 1, False), "chegando": ("chegando", 1, False),
    "nuvem2": ("nuvem", 2, False), "densa": ("densa", 1, False), "parede1": ("parede", 1, False),
    "parede2": ("parede", 2, False), "vista": ("vista", 1, False), "volta": ("volta", 1, False),
    "decidir": ("decidir", 1, False), "hora": ("hora", 1, False), "aparelho": ("aparelho", 1, False),
    "manda": ("manda", 1, False),
}
DESTAQUE = {"escuro", "novo", "formando", "cálcio", "semanas", "nuvem", "clara", "chegando", "densa", "parede",
            "volta", "decidir", "aparelho"}

# ------------------------------------------------------------------ paleta do esquema
PAINEL = "#03070B"
MOLDURA = "#5E7186"
OSSO_RX = "#7E91A4"          # osso no esquema (cinza-azulado chapado)
CORT_RX = "#F2F7FB"          # parede (cortical): o mais claro do osso
CANAL_RX = "#5F7083"
METAL_RX = "#F4F8FB"
CALCIO = "#D9D6CB"           # a "nuvem" (branco levemente quente)
CAIXA = "#0B1824"
AZUL = "#9CC9FF"

# ------------------------------------------------------------------ geometria (mundo do osso)
Y0_M, Y1_M = 285, 1200       # faixa do mundo que cabe no painel
YC_SUP, YC_INF, YB = 680, 850, 1150   # corte de cima, topo da parte de baixo, base (vão = esquema, sem medida)
H2 = HASTE / 2
CORT = 19                     # espessura da parede no esquema
Y_AN = (470, 1010)            # anéis vistos de lado
X_HASTE = 172

# painéis (tela): fase de 1 painel e fase de 2 painéis
P_UM = (70, 395, 530, 1262)
P_FRENTE = (60, 480, 525, 1275)
P_PERFIL = (555, 480, 1020, 1275)
X_COL = 572                   # coluna de rótulos (fase de 1 painel)

# nuvem: pontos fixos no vão; os do meio do vão aparecem por último (a nuvem nasce das pontas)
_RNG = np.random.default_rng(11)
NUVEM = []
for _ in range(340):
    fx, fy = _RNG.uniform(-1, 1), _RNG.uniform(0, 1)
    meio = 1 - abs(fy - 0.5) * 2                       # 1 no meio do vão, 0 nas pontas
    NUVEM.append((fx, fy, clamp(0.55 * _RNG.uniform() + 0.45 * meio), _RNG.uniform(2.2, 5.2)))
GRAOS = [(_RNG.uniform(-1, 1), _RNG.uniform(0, 1), _RNG.uniform(0, 1)) for _ in range(26)]


# ------------------------------------------------------------------ estado (derivado das palavras)
def estado(t, T):
    e = {}
    e["a_esc"] = prog(t, T["escuro"] - 0.05, T["escuro"] + 0.25) * (1 - prog(t, T["formando"] - 0.2, T["formando"] + 0.1))
    e["a_fant"] = (prog(t, T["formando"] - 0.05, T["formando"] + 0.45)
                   * (1 - 0.75 * prog(t, T["mostra2"] - 0.2, T["mostra2"] + 0.3))
                   * (1 - prog(t, T["nuvem1"] - 0.1, T["nuvem1"] + 0.4)))
    e["a_poucos"] = prog(t, T["calcio1"] - 0.05, T["calcio1"] + 0.25) * (1 - prog(t, T["nuvem1"], T["nuvem1"] + 0.5))
    d = 0.0
    d = lerp(d, 0.32, e_out(prog(t, T["nuvem1"] - 0.05, T["nuvem1"] + 0.7)))
    d = lerp(d, 0.52, e_inout(prog(t, T["chegando"], T["chegando"] + 1.0)))
    d = lerp(d, 0.93, e_inout(prog(t, T["densa"] - 0.1, T["densa"] + 0.9)))
    d = lerp(d, 1.0, e_inout(prog(t, T["parede1"], T["parede1"] + 0.6)))
    e["dens"] = d
    e["parede"] = e_inout(prog(t, T["parede1"] - 0.05, T["parede1"] + 0.85))
    e["varre"] = prog(t, T["parede1"] + 0.1, T["parede1"] + 0.9)
    e["split"] = e_inout(prog(t, T["vista"] - 0.15, T["vista"] + 0.55))
    e["checks"] = [e_back(prog(t, T["volta"] - 0.05 + i * 0.28, T["volta"] + 0.2 + i * 0.28)) for i in range(3)]
    e["a_falta"] = prog(t, T["volta"] + 0.8, T["volta"] + 1.1)
    k = t - T["aparelho"]
    e["anel_ouro"] = (0.5 + 0.5 * math.sin(k * 6.0 - math.pi / 2)) * prog(k, 0, 0.25) if k >= 0 else 0.0
    return e


# ------------------------------------------------------------------ painel (transformação mundo -> tela)
def escala(rect):
    x0, y0, x1, y1 = rect
    return (y1 - y0 - 120) / (Y1_M - Y0_M)


def para_tela(rect, x, y):
    x0, y0, x1, y1 = rect
    s = escala(rect)
    return (x0 + x1) / 2 + (x - CX) * s, y0 + 72 + (y - Y0_M) * s


def rect_lerp(a, b, k):
    return tuple(lerp(p, q, k) for p, q in zip(a, b))


def osso_rx(cv):
    """Tíbia do esquema: silhueta chapada, canal mais escuro, paredes claras nas bordas da diáfise."""
    for pth in (path_osso_sup(300, YC_SUP), path_osso_inf(YC_INF, YB)):
        cv.drawPath(pth, paint(OSSO_RX, 255))
        cv.save(); cv.clipPath(pth, skia.ClipOp.kIntersect, True)
        b = pth.getBounds()
        cv.drawRect(skia.Rect(CX - H2 + CORT, b.top() + 210, CX + H2 - CORT, b.bottom() - 170), paint(CANAL_RX, 255))
        cv.drawRect(skia.Rect(CX - H2, b.top(), CX - H2 + CORT, b.bottom()), paint(CORT_RX, 235))
        cv.drawRect(skia.Rect(CX + H2 - CORT, b.top(), CX + H2, b.bottom()), paint(CORT_RX, 235))
        cv.restore()
        cv.drawPath(pth, paint(CORT_RX, 200, "stroke", 4))


def fixador_rx(cv, ouro):
    """Fixador visto de lado: anéis = barras claras, hastes verticais, dois fios finos cruzando o osso."""
    cor = lerpc(METAL_RX, OURO, ouro)
    for x in (CX - X_HASTE, CX + X_HASTE):
        cv.drawLine(x, Y_AN[0], x, Y_AN[1], paint(METAL_RX, 150, "stroke", 9))
    for y in Y_AN:
        for s in (-1, 1):
            cv.drawLine(CX - 200, y - 12 * s, CX + 200, y + 12 * s, paint(METAL_RX, 170, "stroke", 3))
        if ouro > 0.02:
            cv.drawRect(skia.Rect(CX - 236, y - 22, CX + 236, y + 22), paint(OURO, int(170 * ouro), blur=14))
        rr = skia.RRect.MakeRectXY(skia.Rect(CX - 226, y - 12, CX + 226, y + 12), 8, 8)
        cv.drawRRect(rr, paint(cor, 245))


def nuvem(cv, dens, t, semente=0):
    if dens <= 0:
        return
    y0, y1 = YC_SUP, YC_INF
    cv.save(); cv.clipRect(skia.Rect(CX - H2, y0 - 2, CX + H2, y1 + 2))
    cv.drawRect(skia.Rect(CX - H2 + 4, y0, CX + H2 - 4, y1), paint(CALCIO, int(120 * clamp((dens - 0.35) / 0.65)), blur=10))
    for i, (fx, fy, lim, r) in enumerate(NUVEM):
        if dens <= lim:
            continue
        a = clamp((dens - lim) / 0.12)
        x = CX + fx * (H2 - 6) + (2 if semente and i % 2 else 0)
        y = lerp(y0 + 3, y1 - 3, fy)
        cv.drawCircle(x, y, r * (0.7 + 0.3 * a), paint(CALCIO, int(185 * a), blur=1.6))
    cv.restore()


def paredes(cv, esq, dir_, varre, falta_tracejada=0.0, t=0.0):
    """As paredes (corticais) que fecham o vão: `esq`/`dir_` de 0 (sem parede) a 1 (parede contínua)."""
    y0, y1 = YC_SUP - 4, YC_INF + 4
    for lado, p in ((-1, esq), (1, dir_)):
        x0 = CX - H2 if lado < 0 else CX + H2 - CORT
        if p > 0:
            # a parede cresce das duas pontas para o meio
            h = (y1 - y0) / 2 * p
            for ya, yb in ((y0, y0 + h), (y1 - h, y1)):
                cv.drawRect(skia.Rect(x0 - 5, ya, x0 + CORT + 5, yb), paint("#FFFFFF", 70, blur=7))
                cv.drawRect(skia.Rect(x0, ya, x0 + CORT, yb), paint(CORT_RX, 250))
        if falta_tracejada > 0 and p < 1:
            tracejado(cv, x0 + CORT / 2, y0, x0 + CORT / 2, y1, OURO, 235 * falta_tracejada, larg=5, traco=12, vazio=10,
                      fase=-t * 20)
    if 0 < varre < 1:
        yy = lerp(y0, y1, e_inout(varre))
        for x0 in (CX - H2, CX + H2 - CORT):
            cv.drawRect(skia.Rect(x0 - 8, yy - 18, x0 + CORT + 8, yy + 18),
                        paint("#FFF4CF", int(230 * math.sin(math.pi * varre)), blur=9))


def fantasma(cv, a, t):
    """O osso novo que já existe mas quase não aparece: fibras douradas tênues e contorno tracejado."""
    if a <= 0:
        return
    y0, y1 = YC_SUP + 3, YC_INF - 3
    cv.drawRect(skia.Rect(CX - H2 - 14, y0 - 10, CX + H2 + 14, y1 + 10), paint(NOVO, int(60 * a), blur=16))
    for k in range(7):
        x = CX - H2 + 12 + k * (2 * H2 - 24) / 6
        p = skia.Path(); p.moveTo(x, y0)
        for s in range(1, 6):
            p.lineTo(x + math.sin(s * 1.7 + k + t * 2.2) * 3.0, lerp(y0, y1, s / 5))
        cv.drawPath(p, paint(NOVO, int(170 * a), "stroke", 3))
    pt = paint(OURO, int(230 * a), "stroke", 3)
    pt.setPathEffect(skia.DashPathEffect.Make([12, 9], -t * 18))
    cv.drawRect(skia.Rect(CX - H2 + 2, y0 - 1, CX + H2 - 2, y1 + 1), pt)


def poucos_graos(cv, a):
    if a <= 0:
        return
    for fx, fy in ((-0.5, 0.22), (0.35, 0.55), (-0.1, 0.82)):
        x, y = CX + fx * H2, lerp(YC_SUP, YC_INF, fy)
        cv.drawCircle(x, y, 13, paint(CALCIO, int(90 * a), blur=7))
        cv.drawCircle(x, y, 5.5, paint(CALCIO, int(255 * a)))


def graos_chegando(cv, t, T):
    """Grãos claros que correm das duas pontas do osso para o vão (o cálcio chegando)."""
    t0 = T["chegando"] - 0.1
    if t < t0 or t > T["densa"] + 0.8:
        return
    a_g = prog(t, t0, t0 + 0.2) * (1 - prog(t, T["densa"] + 0.3, T["densa"] + 0.8))
    for fx, lado, fase in GRAOS:
        k = ((t - t0) * 0.9 + fase) % 1.0
        de_cima = lado < 0.5
        ya = YC_SUP - 120 if de_cima else YC_INF + 120
        yb = lerp(YC_SUP + 6, YC_INF - 6, 0.25 if de_cima else 0.75)
        y = lerp(ya, yb, e_inout(k))
        x = CX + fx * (H2 - 14)
        al = a_g * math.sin(math.pi * k)
        cv.drawCircle(x, y, 9, paint(OURO, int(80 * al), blur=6))
        cv.drawCircle(x, y, 4.2, paint("#FFF6D6", int(255 * al)))


def painel(cv, rect, t, T, e, alfa, lado_txt, perfil=False):
    """Um painel de raio-X ESQUEMÁTICO. `lado_txt`: FRENTE/PERFIL (alfa do rótulo) ou None."""
    if alfa <= 0:
        return
    x0, y0, x1, y1 = rect
    cv.saveLayer(None, paint("#FFFFFF", int(255 * alfa))) if alfa < 1 else cv.save()
    rr = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 22, 22)
    cv.drawRRect(rr, paint("#000000", 110, blur=16))
    cv.drawRRect(rr, paint(PAINEL, 255))
    cv.save(); cv.clipRRect(rr, skia.ClipOp.kIntersect, True)
    # perna: silhueta muito tênue (sem textura)
    s = escala(rect)
    cxp, cyp = para_tela(rect, CX, (Y0_M + Y1_M) / 2)
    perna = skia.RRect.MakeRectXY(skia.Rect(cxp - 150 * s * 1.25, y0 + 60, cxp + 150 * s * 1.25, y1 + 40), 120 * s, 120 * s)
    cv.drawRRect(perna, paint("#22303C", 120, blur=8))
    cv.save()
    cv.translate(cxp, y0 + 72); cv.scale(s, s); cv.translate(-CX, -Y0_M)
    osso_rx(cv)
    # o vão: escuro (é o "espaço escuro" do começo)
    cv.drawRect(skia.Rect(CX - H2, YC_SUP, CX + H2, YC_INF), paint(PAINEL, 255))
    fantasma(cv, e["a_fant"], t)
    poucos_graos(cv, e["a_poucos"])
    nuvem(cv, e["dens"], t, semente=1 if perfil else 0)
    graos_chegando(cv, t, T)
    if perfil:
        paredes(cv, 1.0, 0.42, 0.0, falta_tracejada=e["a_falta"], t=t)
    else:
        paredes(cv, e["parede"], e["parede"], e["varre"])
    fixador_rx(cv, e["anel_ouro"])
    # ESPAÇO ESCURO: contorno tracejado que pulsa em volta do vão
    if e["a_esc"] > 0:
        pul = 0.6 + 0.4 * math.sin(t * 7)
        pt = paint(AZUL, int(255 * e["a_esc"] * pul), "stroke", 5)
        pt.setPathEffect(skia.DashPathEffect.Make([16, 11], -t * 25))
        cv.drawRect(skia.Rect(CX - H2 - 16, YC_SUP - 10, CX + H2 + 16, YC_INF + 10), pt)
    # tiques nas paredes (fase de 2 painéis)
    chk = e["checks"]
    marcas = ([(-1, chk[0]), (1, chk[1])] if not perfil else [(-1, chk[2])])
    for lado, k in marcas:
        if k > 0:
            tique(cv, CX + lado * (H2 + 52), (YC_SUP + YC_INF) / 2, 1.25 * k, clamp(k))
    cv.restore()
    # "?" no vão
    k = t - T["cade"]
    if not perfil and 0 <= k < T["formando"] - T["cade"]:
        a = clamp(k / 0.1) * (1 - prog(t, T["formando"] - 0.15, T["formando"]))
        gx, gy = para_tela(rect, CX, (YC_SUP + YC_INF) / 2)
        esc = lerp(1.8, 1.0, e_out(clamp(k / 0.2)))
        cv.save(); cv.translate(gx, gy + 30); cv.scale(esc, esc)
        texto(cv, "?", 0, 0, F_BLACK, 96, OURO, int(255 * a), contorno=10)
        cv.restore()
    cv.restore()
    cv.drawRRect(rr, paint(MOLDURA, 255, "stroke", 3))
    # cabeçalho e rodapé do painel: deixa claro que é desenho
    texto(cv, "RAIO-X (ESQUEMA)", x0 + 22, y0 + 44, F_BLACK, 30, "#FFFFFF", 235, centro=False)
    if lado_txt:
        nome, al = lado_txt
        if al > 0:
            f = skia.Font(F_BLACK, 30); w = f.measureText(nome)
            texto(cv, nome, x1 - 22 - w, y0 + 44, F_BLACK, 30, OURO, int(255 * al), centro=False)
    cv.drawLine(x0 + 18, y0 + 60, x1 - 18, y0 + 60, paint(MOLDURA, 200, "stroke", 2))
    texto(cv, "desenho ilustrativo", (x0 + x1) / 2, y1 - 18, F_SEMI, 24, "#B9CADB", 220)
    cv.restore()


def tique(cv, x, y, esc, a):
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawCircle(0, 0, 30, paint(CAIXA, int(235 * a)))
    cv.drawCircle(0, 0, 30, paint(OURO, int(255 * a), "stroke", 4))
    p = skia.Path(); p.moveTo(-13, 1); p.lineTo(-4, 11); p.lineTo(14, -10)
    pt = paint(OURO, int(255 * a), "stroke", 7)
    cv.drawPath(p, pt)
    cv.restore()


def calendario(cv, x, y, t, T, a):
    """Calendário sem número: as folhas viram (o tempo passando)."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(lerp(0.8, 1.0, e_back(clamp(a))), lerp(0.8, 1.0, e_back(clamp(a))))
    al = int(255 * a)
    base = skia.RRect.MakeRectXY(skia.Rect(-70, -60, 70, 70), 14, 14)
    cv.drawRRect(base, paint("#000000", int(90 * a), blur=8))
    cv.drawRRect(base, paint("#F2F5F8", al))
    cv.drawRect(skia.Rect(-70, -60, 70, -22), paint(OURO, al))
    for gx in range(4):
        for gy in range(3):
            cv.drawRect(skia.Rect(-52 + gx * 28, -8 + gy * 24, -36 + gx * 28, 6 + gy * 24), paint("#9AA8B6", al))
    # folha virando
    n_folhas = 3
    dur = max(0.6, (T["nuvem1"] - T["semanas"]) / n_folhas)
    k = ((t - T["semanas"]) % dur) / dur if t < T["nuvem1"] + 0.3 else 1.0
    if k < 1.0:
        h = lerp(130, -130, e_inout(k))
        cv.drawRect(skia.Rect(-70, -60, 70, -60 + h) if h > 0 else skia.Rect(-70, -60 + h, 70, -60),
                    paint("#DCE3EA" if h > 0 else "#C3CED9", int(al * 0.92)))
    for rx in (-38, 38):
        cv.drawRoundRect(skia.Rect(rx - 6, -74, rx + 6, -46), 6, 6, paint("#5E7186", al))
    cv.restore()


def caixa_topo(cv, linhas, y, cor, a):
    """Caixa centrada na faixa de cima (fase de 2 painéis). linhas = [(texto, tam, cor, alfa)]."""
    if a <= 0:
        return
    abre = [1.0 if al >= 1 else e_out(clamp(al * 2.5)) for *_, al in linhas]
    larg = max(skia.Font(F_BLACK, tam).measureText(s) * k for (s, tam, _, _), k in zip(linhas, abre))
    alt = sum(tam * 1.2 * k for (_, tam, _, _), k in zip(linhas, abre)) + 22
    esc = lerp(0.85, 1.0, e_back(clamp(a)))
    cv.save(); cv.translate(CX, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-larg / 2 - 24, 0, larg / 2 + 24, alt), 16, 16)
    cv.drawRRect(rr, paint(CAIXA, int(230 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 3))
    yy = 11
    for (s, tam, c, al), k in zip(linhas, abre):
        yy += tam * 1.2 * k
        if al > 0:
            texto(cv, s, 0, yy - tam * 0.27, F_BLACK, tam, c, int(255 * a * (1.0 if al >= 1 else clamp((al - 0.3) / 0.7))))
    cv.restore()


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    e = estado(t, T)
    sp = e["split"]
    # na capa o painel fica no centro; abre espaço para os rótulos quando a fala começa a apontar o vão
    dx = 235 * (1 - e_inout(prog(t, T["escuro"] - 0.35, T["escuro"] + 0.15)))
    p_um = (P_UM[0] + dx, P_UM[1], P_UM[2] + dx, P_UM[3])
    r1 = rect_lerp(p_um, P_FRENTE, sp)
    r2 = P_PERFIL[0] + 90 * (1 - sp), P_PERFIL[1], P_PERFIL[2] + 90 * (1 - sp), P_PERFIL[3]
    a_cta = 1.0
    painel(cv, r1, t, T, e, a_cta, ("FRENTE", prog(t, T["vista"] + 0.2, T["vista"] + 0.5)))
    painel(cv, r2, t, T, e, sp, ("PERFIL", prog(t, T["vista"] + 0.2, T["vista"] + 0.5)), perfil=True)

    # ponto do vão na tela (para as linhas dos rótulos)
    gap = para_tela(r1, CX + H2, (YC_SUP + YC_INF) / 2)
    gap_c = para_tela(r1, CX, (YC_SUP + YC_INF) / 2)
    parede_pt = para_tela(r1, CX + H2 - CORT / 2, (YC_SUP + YC_INF) / 2 - 14)

    # frase 1
    etiqueta(cv, [("ESPAÇO ESCURO", F_BLACK, 40, AZUL, 1.0)], X_COL, 640, gap, AZUL,
             prog(t, T["escuro"] + 0.05, T["escuro"] + 0.3) * (1 - prog(t, T["formando"] - 0.3, T["formando"])))
    # frase 2
    sai2 = 1 - prog(t, T["semanas"] - 0.3, T["semanas"])
    etiqueta(cv, [("OSSO NOVO", F_BLACK, 40, OURO, 1.0), ("SE FORMANDO", F_BLACK, 36, "#FFFFFF", 1.0)],
             X_COL, 500, gap, OURO, prog(t, T["formando"] + 0.05, T["formando"] + 0.3) * sai2)
    etiqueta(cv, [("POUCO CÁLCIO", F_BLACK, 40, "#FFFFFF", 1.0)], X_COL, 680, gap, CALCIO,
             prog(t, T["calcio1"] + 0.05, T["calcio1"] + 0.3) * sai2)
    etiqueta(cv, [("QUASE NÃO MOSTRA", F_BLACK, 36, AZUL, 1.0)], X_COL, 800, gap, AZUL,
             prog(t, T["quase1"] + 0.05, T["quase1"] + 0.3) * sai2)
    # frase 3
    sai3 = 1 - prog(t, T["nuvem2"] - 0.3, T["nuvem2"])
    a_cal = prog(t, T["semanas"] - 0.05, T["semanas"] + 0.25) * (1 - prog(t, T["chegando"] + 0.6, T["chegando"] + 0.9))
    calendario(cv, 800, 1110, t, T, a_cal)
    etiqueta(cv, [("COM AS SEMANAS", F_BLACK, 38, "#FFFFFF", 1.0)], X_COL, 500, (800, 1040), OURO,
             prog(t, T["semanas"] + 0.05, T["semanas"] + 0.3) * sai3)
    etiqueta(cv, [("NUVEM CLARA", F_BLACK, 40, CALCIO, 1.0)], X_COL, 640, gap, CALCIO,
             prog(t, T["nuvem1"] + 0.1, T["nuvem1"] + 0.35) * sai3)
    etiqueta(cv, [("CÁLCIO CHEGANDO", F_BLACK, 38, OURO, 1.0)], X_COL, 780, gap, OURO,
             prog(t, T["chegando"] + 0.05, T["chegando"] + 0.3) * sai3)
    # frase 4
    sai4 = 1 - prog(t, T["vista"] - 0.45, T["vista"] - 0.2)
    etiqueta(cv, [("NUVEM DENSA", F_BLACK, 40, CALCIO, 1.0)], X_COL, 560, gap, CALCIO,
             prog(t, T["densa"] + 0.05, T["densa"] + 0.3) * sai4)
    etiqueta(cv, [("PAREDE DO OSSO", F_BLACK, 40, OURO, 1.0)], X_COL, 720, parede_pt, OURO,
             prog(t, T["parede1"] + 0.1, T["parede1"] + 0.35) * sai4)
    brilhos(cv, gap_c[0], gap_c[1], t, T["parede1"] + 0.85, n=14, raio=170)

    # frase 5 (faixa de cima)
    sai5 = 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.15)
    caixa_topo(cv, [("QUASE TODA A VOLTA", 44, OURO, 1.0)], 255, OURO,
               prog(t, T["volta"] + 0.05, T["volta"] + 0.3) * sai5)
    caixa_topo(cv, [("AJUDA A DECIDIR", 38, "#FFFFFF", 1.0),
                    ("A HORA DE TIRAR O APARELHO", 36, OURO, prog(t, T["hora"], T["hora"] + 0.2))], 335, OURO,
               prog(t, T["decidir"] + 0.02, T["decidir"] + 0.27) * sai5)
    for r in (r1, r2):
        if sp > 0.5:
            cx, cy = para_tela(r, CX, Y_AN[0])
            brilhos(cv, cx, cy, t, T["aparelho"] + 0.05, n=10, raio=150)

    capa(cv, t, T["escuro"] + 0.05, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["escuro"] + 0.5, T["escuro"] + 0.9) * (1 - prog(t, T["volta"] - 0.3, T["volta"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som e prévias
def sons(T):
    return [(T["escuro"], "whoosh", 0.35), (T["cade"] - 0.02, "pop", 0.8), (T["formando"], "shimmer", 0.5),
            (T["calcio1"] + 0.02, "pop", 0.35), (T["calcio1"] + 0.14, "pop", 0.3), (T["calcio1"] + 0.26, "pop", 0.3),
            (T["mostra2"], "whoosh", 0.25), (T["semanas"], "tick", 0.6), (T["semanas"] + 0.35, "tick", 0.5),
            (T["semanas"] + 0.7, "tick", 0.45), (T["nuvem1"], "shimmer", 0.6), (T["chegando"], "shimmer", 0.45),
            (T["densa"], "whoosh", 0.35), (T["parede1"] + 0.1, "thump", 0.7), (T["parede1"] + 0.85, "ding", 0.55),
            (T["vista"] - 0.1, "whoosh", 0.55), (T["volta"], "click", 0.9), (T["volta"] + 0.28, "click", 0.9),
            (T["volta"] + 0.56, "click", 0.9), (T["decidir"], "ping", 0.5), (T["aparelho"] + 0.05, "ding", 0.5),
            (T["manda"] + 0.05, "whoosh", 0.5)]


def tempos_previa(T):
    return [0.4, T["escuro"] + 0.6, T["cade"] + 0.4, T["formando"] + 0.6, T["mostra2"] + 0.5, T["semanas"] + 0.5,
            T["nuvem1"] + 0.7, T["chegando"] + 0.8, T["densa"] + 0.8, T["parede1"] + 1.0, T["vista"] + 0.7,
            T["volta"] + 1.3, T["aparelho"] + 0.4, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa)
