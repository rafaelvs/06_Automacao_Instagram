# -*- coding: utf-8 -*-
"""CHAMA O VAR — "TIROU O GESSO: JÁ PODE CORRER?" (3 lances + sinais de alerta, série "Chama o VAR").

Motor de N lances (`jogo_*`: monitor, chip, carimbos, CHECANDO, TV desligando, render) do cf_var_tenis; HUD,
legenda, sons e o desenho da criança (perna/pé de perfil, bermuda amarela, sala com passadeira) do
cf_var_pe_chato. Desenho próprio deste episódio: o gesso da perna que se abre e sai, a perna fina e pálida que
volta a engrossar com movimento, o ícone do osso que colou com a barra de força enchendo, a escada de etapas até
o campo e os três sinais do fecho.

Lances (o VAR julga o LANCE, nunca a pessoa):
  1. tirou o gesso hoje e já quer correr -> ANULADO. Perna de criança com gesso abaixo do joelho (dedos de
     fora); "Tirou": linha de corte pontilhada na frente do gesso; "gesso": as duas metades se abrem e caem; a
     perna aparece mais fina e pálida; "correr": a criança dispara a correr (traços de velocidade); "pode?":
     congela no ar. ANULADO: a criança para; "osso"/"colou": ícone de osso ilustrativo (cartão, fora da perna)
     com a emenda que se fecha em dourado; "força": barra de força com 4 gomos que enche só até a metade e
     pisca (ainda ganhando força).
  2. perna fina e rígida nos primeiros dias -> VALIDADO. As duas pernas lado a lado (a de perto mais fina e
     pálida); "fina": contorno branco na panturrilha fina; "rígida": o tornozelo tenta mexer e trava (cadeados
     âmbar no tornozelo e no meio do pé; o joelho, livre do gesso, não trava); "dias": calendário vira as folhas. VALIDADO: "músculo parado" = ícone de
     pausa na panturrilha; "volta" = vira play verde; "movimento" = marcha no lugar e a perna volta a engrossar
     e a corar, sola verde.
  3. voltar ao esporte por etapas, com liberação -> VALIDADO. Escada de 4 degraus (andar, bicicleta, correr,
     bola) até o campo, com uma cancela no topo; o tênis da criança sobe degrau a degrau; "etapas" = POR ETAPAS;
     "liberação" = a cancela abre com o visto verde; "caminho" = os degraus acendem em verde; "seguro" = o tênis
     chega ao campo.
  Apito final e a TV desliga; "Dor ... aumenta" = zigue-zague que cresce com seta para cima; "inchaço" = pé com o
  tornozelo inchado (halo âmbar); "mancar" = duas perninhas com passo desigual; "não melhora" = calendário
  virando e os três sinais pulsando; "avaliação" = o busto do ortopedista acende e o apito chega; CTA.
Guardrails: pele OPACA de desenho; o osso é ÍCONE ilustrativo (num cartão, nunca dentro da perna; não é exame
nem raio-x); nenhum número, régua ou medição; nenhum rosto; nenhuma marca; âmbar só em X, cadeados, círculos e
sinais; ciano = grafismo do VAR; verde = VALIDADO. Todo texto desenhado está em ep["tela"].
"""
import math

import skia

from . import cf_var_pe_chato as PC
from .cf_alongamento import CX, F_BLACK, OURO, clamp, e_back, e_inout, e_out, lerp, lerpc, paint, prog, texto
from .cf_var_pe_chato import (AMBAR, CARTAO, CIANO, JX0, JX1, JY0, JY1, TEAL, VERDE, Pe, _c, _mapa, _mat, _transf,
                              aplica, apito_icone, busto, cadeado, calendario, canela, circulo_tele, corpo_baixo,
                              janela, joelho, lerp3, luz_sola, marca_ok, na_tela, perna, poli, rr_path, sala,
                              short_perna, sombra_pe, tenis_frente, uniao, ziguezague)
from .cf_var_tenis import (Jogo, congelado, fazer_render_jogo, jogo_quadro, jogo_sons_base, lance_de, tempo_cena,
                           tracejado)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "chama": ("chama", 1, False), "var": ("var", 1, False), "tirou": ("tirou", 1, False),
    "gesso1": ("gesso", 1, False), "hoje": ("hoje", 1, False), "correr": ("correr", 1, False),
    "pode1": ("pode", 1, False), "anulado": ("anulado", 1, False), "osso": ("osso", 1, False),
    "colou": ("colou", 1, False), "ainda": ("ainda", 1, False), "forca": ("força", 1, False),
    "perna": ("perna", 1, False), "fina": ("fina", 1, False), "rigida": ("rígida", 1, False),
    "dias": ("dias", 1, False), "pode2": ("pode", 2, False), "validado1": ("validado", 1, False),
    "musculo": ("músculo", 1, False), "parado": ("parado", 1, False), "volta": ("volta", 1, False),
    "movimento": ("movimento", 1, False),
    "voltar": ("voltar", 1, False), "esporte": ("esporte", 1, False), "etapas": ("etapas", 1, False),
    "liberacao": ("liberação", 1, False), "pode3": ("pode", 3, False), "validado2": ("validado", 2, False),
    "caminho": ("caminho", 1, False), "seguro": ("seguro", 1, False),
    "dor": ("dor", 1, False), "aumenta": ("aumenta", 1, False), "inchaco": ("inchaço", 1, False),
    "mancar": ("mancar", 1, False), "melhora": ("melhora", 1, False), "avaliacao": ("avaliação", 1, False),
    "manda": ("manda", 1, False),
}
FIM_DE = ("pode1", "pode2", "pode3", "forca", "movimento", "seguro", "avaliacao")
DESTAQUE = {"var", "gesso", "correr", "colou", "força", "fina", "rígida", "músculo", "movimento", "etapas",
            "liberação", "seguro", "dor", "inchaço", "mancar", "avaliação"}

T_LANCE = ("LANCE 1", "LANCE 2", "LANCE 3")
T_ANUL = "ANULADO"
T_VALID = "VALIDADO"
T_ETAPAS = "POR ETAPAS"

GESSO, GESSO_CL, GESSO_ESC, GESSO_LINHA = "#F1F4F7", "#FFFFFF", "#C3CDD6", "#8E9AA6"
OSSO, OSSO_ESC = "#F4EEDC", "#B9AE8E"
GRAMA, GRAMA_CL, GRAMA_ESC = "#3E9B57", "#5BB873", "#2C7A42"
DEGRAU, DEGRAU_TOPO, DEGRAU_ESC = "#2B3D55", "#3B5476", "#1B2738"

GK_NORMAL = PC.GK
GK_FINA = 0.86


# ================================================================== a perna (com espessura e palidez)
def perna_k(cv, hip, pe, gk, palida=0.0, longe=False, claro=0.5):
    """A perna de criança do cf_var_pe_chato com outra espessura (`gk`) e um véu claro (`palida`): a perna que
    acabou de sair do gesso é mais fina e mais pálida."""
    velho = PC.GK
    PC.GK = gk
    try:
        joe, corpo = perna(cv, hip, pe, longe=longe, claro=claro)
    finally:
        PC.GK = velho
    if palida > 0:
        cv.save(); cv.clipPath(corpo, skia.ClipOp.kIntersect, True)
        cv.drawPath(corpo, paint("#F4ECE6", int(120 * palida)))
        cv.restore()
        cv.drawPath(corpo, paint(PC.PELE_LINHA, int(200 * palida), "stroke", 3.2 * pe.esc))
    return joe, corpo


def gesso_path(hip, pe, gk=GK_NORMAL):
    """Gesso abaixo do joelho, pegando o pé e deixando os dedos de fora (mundo)."""
    s = pe.esc
    kx, ky = joelho(hip[0], hip[1], pe.ax, pe.ay, PC.L1 * PC.LK * s, PC.L2 * PC.LK * s)
    g = gk * s
    x0, y0 = lerp(kx, pe.ax, 0.14), lerp(ky, pe.ay, 0.14)
    cano = canela(x0, y0, pe.ax, pe.ay, PC.R_JOE * g + 11 * s, PC.R_TOR * g + 15 * s, PC.BOJO * g)
    pc, _ = PC.pe_paths(pe)
    pt = skia.Paint(); pt.setStyle(skia.Paint.kStroke_Style); pt.setStrokeWidth(24 * s)
    pt.setStrokeJoin(skia.Paint.kRound_Join)
    larga = skia.Path(); pt.getFillPath(pc, larga)
    pe_g = uniao(pc, larga)
    corte = _transf(rr_path(-300, -400, 66, 300, 0), pe.m())        # os dedos ficam de fora
    pe_g = skia.Op(pe_g, corte, skia.PathOp.kIntersect_PathOp) or pe_g
    return uniao(cano, pe_g), (x0, y0), (kx, ky)


def gesso(cv, path, a=1.0):
    if a <= 0:
        return
    b = path.getBounds()
    sh = skia.GradientShader.MakeLinear([skia.Point(b.left(), 0), skia.Point(b.right(), 0)],
                                        [_c(GESSO_ESC), _c(GESSO), _c(GESSO_CL), _c(GESSO)], [0.0, 0.35, 0.6, 1.0])
    cv.drawPath(path, paint("#000000", int(50 * a), blur=8))
    cv.drawPath(path, paint(GESSO, int(255 * a), shader=sh))
    cv.save(); cv.clipPath(path, skia.ClipOp.kIntersect, True)
    y = b.top() - 40
    while y < b.bottom() + 40:                       # as voltas da atadura
        cv.drawLine(b.left() - 20, y, b.right() + 20, y + 26, paint(GESSO_ESC, int(150 * a), "stroke", 2.4))
        y += 24
    cv.restore()
    cv.drawPath(path, paint(GESSO_LINHA, int(230 * a), "stroke", 3))


def metades(path, p_a, p_b):
    """Divide o gesso pela linha do eixo da canela (p_a -> p_b, prolongada): (frente, trás)."""
    dx, dy = p_b[0] - p_a[0], p_b[1] - p_a[1]; L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    far = 2000
    c0 = (p_a[0] - ux * far, p_a[1] - uy * far); c1 = (p_b[0] + ux * far, p_b[1] + uy * far)
    lado = lambda sg: poli([c0, c1, (c1[0] + sg * nx * far, c1[1] + sg * ny * far), (c0[0] + sg * nx * far, c0[1] + sg * ny * far)])
    fr = skia.Op(path, lado(-1), skia.PathOp.kIntersect_PathOp) or path
    tr = skia.Op(path, lado(1), skia.PathOp.kIntersect_PathOp) or path
    return fr, tr


# ================================================================== cenário dos lances 1 e 2 (a sala)
ESC3 = PC.ESC3
Y_T = PC.Y_TORN3
HIP_Y = PC.HIP3_Y
X0 = 380.0


def pose_corrida(fi, hx, hy, passo=86.0):
    """Os dois pés na corrida (fase `fi`): apoio curto, voo alto atrás."""
    pes = []
    for off in (0.0, 0.5):
        ph = (fi + off) % 1.0
        if ph < 0.38:
            s = ph / 0.38
            dx, lift, inc, dd = passo - 2 * passo * s, 0.0, 0.0, 0.0
        else:
            s = (ph - 0.38) / 0.62
            dx = -passo + 2.2 * passo * e_inout(s)
            lift = 120 * math.sin(math.pi * s) ** 0.8
            inc = 30 * math.sin(math.pi * s) * (1 - s)
            dd = -10 * math.sin(math.pi * s)
        lx, ly = (PC.LONGE_DX, PC.LONGE_DY) if off else (0.0, 0.0)
        pes.append(Pe(hx + dx + lx, Y_T - lift + ly, inc, dd, 0.25, ESC3))
    return pes


def estado_l1(ts, t, T):
    e = {}
    e["corte"] = prog(ts, T["tirou"] - 0.05, T["tirou"] + 0.3)
    e["abre"] = e_inout(prog(ts, T["gesso1"] - 0.02, T["gesso1"] + 0.5))
    e["cai"] = prog(ts, T["gesso1"] + 0.1, T["gesso1"] + 0.7)
    # corrida de "correr" até o 'pode?' (congela no ar); no ANULADO desacelera e para em pé
    C0 = T["correr"] - 0.12
    VEL = 330.0
    m = max(0.0, min(ts, T["pode1"]) - C0)
    para = prog(t, T["anulado"] + 0.05, T["anulado"] + 0.7)
    m_extra = 0.0
    if t > T["anulado"]:
        m_extra = 0.35 * e_out(para)
    mt = m + m_extra
    arr = clamp(m / 0.35)                        # arranque
    hx = X0 + VEL * (mt - 0.15 * (1 - arr) * m)
    fi = mt / 0.62 + 0.1
    e["corre"] = arr * (1 - e_inout(para))
    hy = HIP_Y + 18 * e["corre"] - 6 * e["corre"] * math.cos(4 * math.pi * fi)
    pes_c = pose_corrida(fi, hx, hy)
    pes_p = [Pe(hx + 12, Y_T, 0, 0, 0.25, ESC3), Pe(hx - 14 + PC.LONGE_DX, Y_T + PC.LONGE_DY, 0, 0, 0.25, ESC3)]
    k = e["corre"]
    e["pes"] = [Pe(lerp(p.ax, c.ax, k), lerp(p.ay, c.ay, k), lerp(p.inc, c.inc, k), lerp(p.dedos, c.dedos, k), 0.25, ESC3)
                for p, c in zip(pes_p, pes_c)]
    e["hip"] = (hx, hy)
    e["inclina"] = 8 * k
    e["vel"] = k if t < T["anulado"] else k * (1 - para)
    # o osso que colou e a força
    e["card"] = janela(t, T["osso"] - 0.1, T["perna"] - 0.1, 0.2, 0.2)
    e["emenda"] = e_inout(prog(t, T["colou"] - 0.05, T["colou"] + 0.4))
    e["forca"] = 2 * e_inout(prog(t, T["forca"] - 0.25, T["forca"] + 0.35))
    return e


def corpo_inclinado(cv, hip, s, inc):
    cv.save(); cv.rotate(inc, hip[0], hip[1])
    corpo_baixo(cv, hip, s)
    cv.restore()


def cena_l1(cv, t, T, cam, ts):
    e = estado_l1(ts, t, T)
    cv.save(); aplica(cv, cam)
    sala(cv)
    hip = e["hip"]; perto, longe = e["pes"]
    hip_l = (hip[0] + PC.LONGE_DX, hip[1] + PC.LONGE_DY)
    sombra_pe(cv, longe, PC.Y3 + PC.LONGE_DY, 0.9, longe.arco)
    sombra_pe(cv, perto, PC.Y3, 0.9, perto.arco)
    kl, _ = perna_k(cv, hip_l, longe, GK_NORMAL, longe=True)
    short_perna(cv, hip_l, kl, ESC3, longe=True)
    sem_gesso = e["abre"] > 0
    kp, _ = perna_k(cv, hip, perto, GK_FINA if sem_gesso else GK_NORMAL, palida=1.0 if sem_gesso else 0.0)
    gp, topo, _ = gesso_path(hip, perto)
    if e["abre"] < 1 or e["cai"] < 1:
        if e["abre"] <= 0:
            gesso(cv, gp)
            if e["corte"] > 0:                       # a linha de corte pontilhada, na frente
                pa = (topo[0] + 30, topo[1]); pb = perto.ponto(60, 0)
                tracejado(cv, [lerp3(pa, pb, i / 20) for i in range(21)], e["corte"], "#5E6B78", 1.0, larg=5.0, seg=10, vao=8)
        else:
            fr, tr = metades(gp, topo, perto.ponto(20, 30))
            k = e["abre"]; c = e["cai"]
            a = 1 - prog(c, 0.6, 1.0)
            cv.save(); cv.translate(70 * k, 260 * c * c); cv.rotate(22 * k, topo[0], topo[1] + 200); gesso(cv, fr, a); cv.restore()
            cv.save(); cv.translate(-80 * k, 260 * c * c); cv.rotate(-18 * k, topo[0], topo[1] + 200); gesso(cv, tr, a); cv.restore()
    corpo_inclinado(cv, hip, ESC3, e["inclina"])
    short_perna(cv, hip, kp, ESC3)
    # traços de velocidade atrás da criança
    if e["vel"] > 0.05:
        for i, dy in enumerate((-260, -150, -40)):
            x1 = hip[0] - 120; L = 140 + 40 * i
            cv.drawLine(x1 - L, hip[1] + dy + 120, x1, hip[1] + dy + 120, paint("#FFFFFF", int(200 * e["vel"]), "stroke", 7))
    cv.restore()
    return {"e": e, "pe": perto}


def cam_l1(t, T, e):
    hx = e["hip"][0]
    perto = (1.32, X0 + 40, 930.0)
    segue = (1.12, max(X0 + 120, hx + 60), 900.0)
    return lerp3(perto, segue, e_inout(prog(t, T["correr"] - 0.2, T["correr"] + 0.4)))


# ---------- o ícone do osso (cartão, fora da perna)
def osso_path(L=150.0, r=26.0):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-L / 2, -r * 0.55, L / 2, r * 0.55), 10, 10))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = skia.Path(); c.addCircle(sx * L / 2, sy * r * 0.55, r * 0.62)
            p = uniao(p, c)
    return p


OSSO_P = osso_path()


def cartao_osso(cv, x, y, esc, a, emenda, forca, t):
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-150, -120, 150, 120), 26, 26)
    cv.drawRRect(rr, paint("#000000", int(90 * a), blur=12))
    cv.drawRRect(rr, paint(CARTAO, int(235 * a)))
    cv.drawRRect(rr, paint(OURO, int(220 * a), "stroke", 3))
    cv.save(); cv.translate(0, -30); cv.rotate(-12)
    cv.drawPath(OSSO_P, paint(OSSO, int(255 * a)))
    cv.drawPath(OSSO_P, paint(OSSO_ESC, int(255 * a), "stroke", 3))
    # a emenda: uma fresta em zigue-zague que se fecha e vira um traço dourado
    gap = 12 * (1 - emenda)
    zz = poli([(0, -22), (-8, -10), (6, 2), (-5, 14), (2, 22)], fechar=False)
    if gap > 0.3:
        cv.drawPath(zz, paint(CARTAO, int(255 * a), "stroke", 3 + gap))
    cv.drawPath(zz, paint(OURO, int(255 * a * emenda), "stroke", 6))
    cv.restore()
    # a barra de força: 4 gomos, enche até `forca`, o último aceso pisca
    for i in range(4):
        x0 = -112 + i * 58
        r = skia.RRect.MakeRectXY(skia.Rect(x0, 50, x0 + 48, 86), 8, 8)
        cv.drawRRect(r, paint("#FFFFFF", int(40 * a)))
        cv.drawRRect(r, paint("#FFFFFF", int(150 * a), "stroke", 2.5))
        f = clamp(forca - i)
        if f > 0:
            pis = 0.7 + 0.3 * math.sin(t * 9) if forca - i < 1.05 and forca > 1.5 else 1.0
            cv.save(); cv.clipRRect(r, True)
            cv.drawRect(skia.Rect(x0, 50, x0 + 48 * f, 86), paint(OURO, int(255 * a * pis)))
            cv.restore()
    cv.restore()


# ---------- lance 2: as duas pernas lado a lado
X2 = 470.0


def estado_l2(ts, t, T):
    e = {}
    e["fina"] = janela(ts, T["fina"] - 0.03, T["rigida"] + 0.2, 0.12, 0.25)
    kr = ts - T["rigida"]
    e["tenta"] = (6 * math.sin(kr * 30) * janela(ts, T["rigida"], T["rigida"] + 0.5, 0.05, 0.1)) if kr > 0 else 0.0
    e["trava"] = janela(ts, T["rigida"] + 0.1, T["pode2"] + 0.1, 0.12, 0.3)
    e["viradas"] = [T["dias"] - 0.1 + 0.25 * i for i in range(2)]
    e["cal"] = janela(ts, T["dias"] - 0.25, T["pode2"] + 0.05, 0.15, 0.25)
    e["pausa"] = janela(t, T["musculo"] - 0.08, T["movimento"] + 0.6, 0.15, 0.25)
    e["play"] = e_back(prog(t, T["volta"] - 0.05, T["volta"] + 0.25))
    km = prog(t, T["movimento"] - 0.15, T["perna"] + 99)
    e["marcha"] = km
    e["engorda"] = e_inout(prog(t, T["movimento"], T["voltar"] - 0.2))
    e["verde"] = janela(t, T["movimento"] + 0.1, T["voltar"] - 0.05, 0.25, 0.1)
    return e


def cena_l2(cv, t, T, cam, ts):
    e = estado_l2(ts, t, T)
    cv.save(); aplica(cv, cam)
    sala(cv)
    hip = (X2, HIP_Y)
    # marcha no lugar a partir de "movimento" (os dois joelhos sobem, alternados)
    lift_p = lift_l = 0.0
    if e["marcha"] > 0 and t >= T["movimento"] - 0.15:
        f = (t - T["movimento"] + 0.15) / 0.7
        lift_p = 70 * max(0.0, math.sin(2 * math.pi * f))
        lift_l = 70 * max(0.0, -math.sin(2 * math.pi * f))
    perto = Pe(X2 + 30, Y_T - lift_p, -6 * lift_p / 70 + e["tenta"], 0, 0.25, ESC3)
    longe = Pe(X2 - 4 + PC.LONGE_DX, Y_T + PC.LONGE_DY - lift_l, -6 * lift_l / 70, 0, 0.25, ESC3)
    hip_p = (hip[0] - 18, hip[1])                     # o joelho fica livre (gesso abaixo do joelho)
    hip_l = (hip[0] - 18 + PC.LONGE_DX, hip[1] + PC.LONGE_DY)
    sombra_pe(cv, longe, PC.Y3 + PC.LONGE_DY, 0.9, longe.arco)
    sombra_pe(cv, perto, PC.Y3, 0.9, perto.arco)
    kl, _ = perna_k(cv, hip_l, longe, GK_NORMAL, longe=True)
    short_perna(cv, hip_l, kl, ESC3, longe=True)
    gk = lerp(GK_FINA, GK_NORMAL, e["engorda"])
    kp, corpo = perna_k(cv, hip_p, perto, gk, palida=1 - e["engorda"])
    if e["fina"] > 0:
        cv.drawPath(corpo, paint("#FFFFFF", int(140 * e["fina"]), "stroke", 22, blur=8))
        cv.drawPath(corpo, paint("#FFFFFF", int(255 * e["fina"]), "stroke", 6))
    if e["verde"] > 0:
        cv.drawPath(corpo, paint(VERDE, int(130 * e["verde"]), "stroke", 20, blur=8))
        cv.drawPath(corpo, paint(VERDE, int(255 * e["verde"]), "stroke", 5))
    corpo_baixo(cv, hip_p, ESC3)
    short_perna(cv, hip_p, kp, ESC3)
    cv.restore()
    return {"e": e, "pe": perto, "joe": kp, "hip": hip_p, "corpo": corpo}


CAM_L2 = (1.32, 470.0, 930.0)


# ---------- lance 3: a escada de etapas até o campo (telão)
DEG = [(-430 + i * 190, 330 - i * 150) for i in range(4)]       # canto esquerdo de cima de cada degrau (tela, rel.)
DEG_W, DEG_H = 190, 150


def icone_etapa(cv, i, x, y, a, cor="#FFFFFF"):
    """Ícones brancos sem texto: 0 andar (duas perninhas), 1 bicicleta, 2 correr (tênis + velocidade), 3 bola."""
    pt = paint(cor, int(255 * a), "stroke", 6); pt.setStrokeCap(skia.Paint.kRound_Cap); pt.setStrokeJoin(skia.Paint.kRound_Join)
    if i == 0:
        cv.drawPath(poli([(x - 4, y - 34), (x - 14, y), (x - 22, y + 30)], False), pt)
        cv.drawPath(poli([(x + 4, y - 34), (x + 12, y - 2), (x + 26, y + 26)], False), pt)
        cv.drawLine(x - 22, y + 30, x - 8, y + 30, pt); cv.drawLine(x + 26, y + 26, x + 38, y + 22, pt)
    elif i == 1:
        cv.drawCircle(x - 30, y + 14, 20, pt); cv.drawCircle(x + 30, y + 14, 20, pt)
        cv.drawPath(poli([(x - 30, y + 14), (x - 6, y - 16), (x + 18, y - 16), (x + 30, y + 14)], False), pt)
        cv.drawPath(poli([(x - 6, y - 16), (x + 4, y + 14), (x + 18, y - 16)], False), pt)
        cv.drawLine(x - 14, y - 22, x + 2, y - 22, pt)
    elif i == 2:
        pg = paint(cor, int(255 * a), "stroke", 8); pg.setStrokeCap(skia.Paint.kRound_Cap); pg.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawCircle(x + 14, y - 40, 10, paint(cor, int(255 * a)))                    # cabeça
        cv.drawLine(x + 8, y - 26, x - 4, y + 2, pg)                                     # tronco inclinado
        cv.drawPath(poli([(x + 6, y - 20), (x + 22, y - 8), (x + 34, y - 18)], False), pg)   # braço da frente
        cv.drawPath(poli([(x + 4, y - 22), (x - 12, y - 14), (x - 22, y - 26)], False), pg)  # braço de trás
        cv.drawPath(poli([(x - 4, y + 2), (x + 16, y + 16), (x + 12, y + 38)], False), pg)   # perna da frente
        cv.drawPath(poli([(x - 4, y + 2), (x - 18, y + 20), (x - 38, y + 18)], False), pg)   # perna de trás
        for kk, dy in enumerate((-30, -14, 2)):
            cv.drawLine(x - 64 + 6 * kk, y + dy, x - 44 + 6 * kk, y + dy, pt)
    else:
        cv.drawCircle(x, y, 30, paint(cor, int(255 * a)))
        cv.drawPath(poli([(x, y - 11), (x + 10, y - 4), (x + 7, y + 8), (x - 7, y + 8), (x - 10, y - 4)]), paint(DEGRAU, int(255 * a)))
        for ang in range(0, 360, 72):
            r0, r1 = 13, 29
            cv.drawLine(x + r0 * math.sin(math.radians(ang)), y - r0 * math.cos(math.radians(ang)),
                        x + r1 * math.sin(math.radians(ang)), y - r1 * math.cos(math.radians(ang)), paint(DEGRAU, int(255 * a), "stroke", 3))


def estado_l3(ts, t, T):
    e = {}
    V = T["voltar"]
    e["campo"] = e_out(prog(ts, V - 0.05, V + 0.35))
    e["luz_campo"] = janela(ts, T["esporte"] - 0.05, T["etapas"], 0.15, 0.3)
    e["degraus"] = [e_back(prog(ts, T["etapas"] - 0.2 + 0.1 * i, T["etapas"] + 0.05 + 0.1 * i)) for i in range(4)]
    e["rotulo"] = janela(ts, T["etapas"] + 0.1, T["validado2"] - 0.05, 0.2, 0.2)
    e["rotulo_k"] = e_back(prog(ts, T["etapas"] + 0.1, T["etapas"] + 0.35))
    e["cancela"] = e_inout(prog(ts, T["liberacao"] + 0.1, T["liberacao"] + 0.5))
    e["ok_lib"] = janela(ts, T["liberacao"] + 0.25, T["validado2"] + 0.1, 0.15, 0.25)
    # o tênis: no chão do 1º degrau desde "voltar"; sobe um degrau por pulo: 2 até o 'pode?', o resto em "caminho"
    pulos = [T["etapas"] + 0.45, T["liberacao"] - 0.1, T["caminho"] - 0.05, T["caminho"] + 0.35, T["seguro"] + 0.05]
    nivel = 0.0
    for i, p0 in enumerate(pulos):
        nivel += e_inout(prog(ts if i < 2 else t, p0, p0 + 0.32))
    e["nivel"] = nivel
    e["salto"] = max(math.sin(math.pi * prog(ts if i < 2 else t, p0, p0 + 0.32)) for i, p0 in enumerate(pulos))
    e["verde"] = [janela(t, T["caminho"] - 0.05 + 0.1 * i, T["dor"], 0.2, 0.1) for i in range(4)]
    e["chega"] = janela(t, T["seguro"] + 0.3, T["dor"], 0.2, 0.1)
    return e


def cena_l3(cv, t, T, ts):
    e = estado_l3(ts, t, T)
    ox, oy = 540.0, 745.0
    # fundo do telão: noite azul com luz do campo
    sh = skia.GradientShader.MakeLinear([skia.Point(0, JY0), skia.Point(0, JY1)], [_c("#203654"), _c("#121C2B")])
    cv.drawRect(skia.Rect(JX0, JY0, JX1, JY1), paint("#182638", shader=sh))
    # o campo, no alto à direita
    if e["campo"] > 0:
        a = e["campo"]
        cx0, cy0 = ox + 300, oy - 330
        cv.drawCircle(cx0 + 40, cy0 - 30, 220, paint(GRAMA_CL, int(70 * a * (1 + e["luz_campo"])), blur=60))
        g = poli([(cx0 - 140, cy0 + 60), (cx0 + 260, cy0 + 60), (cx0 + 190, cy0 - 110), (cx0 - 60, cy0 - 110)])
        cv.drawPath(g, paint(GRAMA, int(255 * a)))
        cv.save(); cv.clipPath(g, True)
        for k in range(5):
            cv.drawLine(cx0 - 160 + k * 90, cy0 + 70, cx0 - 80 + k * 64, cy0 - 120, paint(GRAMA_CL, int(90 * a), "stroke", 30))
        cv.restore()
        cv.drawLine(cx0 + 64, cy0 + 60, cx0 + 66, cy0 - 110, paint("#FFFFFF", int(200 * a), "stroke", 4))
        cv.drawOval(skia.Rect(cx0 + 10, cy0 - 50, cx0 + 120, cy0 + 4), paint("#FFFFFF", int(200 * a), "stroke", 4))
        # a trave
        cv.drawPath(poli([(cx0 + 150, cy0 - 40), (cx0 + 150, cy0 - 120), (cx0 + 230, cy0 - 110), (cx0 + 230, cy0 - 30)], False),
                    paint("#FFFFFF", int(255 * a), "stroke", 7))
    # os degraus
    for i, (dx, dy) in enumerate(DEG):
        k = clamp(e["degraus"][i], 0, 1.15)
        if k <= 0:
            continue
        x0, y0 = ox + dx, oy + dy
        cv.save(); cv.translate(x0 + DEG_W / 2, y0 + 300); cv.scale(1, k); cv.translate(-(x0 + DEG_W / 2), -(y0 + 300))
        frente = skia.Rect(x0, y0, x0 + DEG_W, oy + 420)
        cv.drawRect(frente, paint(DEGRAU))
        cv.drawRect(skia.Rect(x0, y0, x0 + DEG_W, y0 + 16), paint(DEGRAU_TOPO))
        cv.drawRect(frente, paint(DEGRAU_ESC, 255, "stroke", 3))
        v = e["verde"][i]
        if v > 0:
            cv.drawLine(x0, y0 + 2, x0 + DEG_W, y0 + 2, paint(VERDE, int(140 * v), "stroke", 22, blur=8))
            cv.drawLine(x0, y0 + 2, x0 + DEG_W, y0 + 2, paint(VERDE, int(255 * v), "stroke", 7))
        icone_etapa(cv, i, x0 + DEG_W / 2, y0 + 75, clamp(k))
        cv.restore()
    # a cancela no topo da escada
    tx, ty = ox + DEG[3][0] + DEG_W - 14, oy + DEG[3][1]
    if e["degraus"][3] > 0.5:
        cv.drawRect(skia.Rect(tx - 6, ty - 110, tx + 10, ty), paint("#DDE6EE"))
        cv.save(); cv.translate(tx + 2, ty - 92); cv.rotate(-80 * e["cancela"])
        for j in range(4):
            cv.drawRect(skia.Rect(-150 + j * 38, -9, -150 + j * 38 + 38, 9), paint("#FFFFFF" if j % 2 == 0 else AMBAR))
        cv.drawRect(skia.Rect(-150, -9, 2, 9), paint(CARTAO, 200, "stroke", 2.4))
        cv.restore()
        if e["ok_lib"] > 0:
            marca_ok(cv, tx + 60, ty - 150, 36, VERDE, e["ok_lib"])
    # o tênis da criança subindo degrau a degrau
    n = e["nivel"]
    i0 = min(4, int(n)); f = n - int(n)
    def pos(i):
        if i >= 4:
            return (ox + 300 + 40, oy - 330 + 10)
        dx, dy = DEG[i]
        return (ox + dx + DEG_W * 0.42, oy + dy - 4)
    p0 = pos(i0); p1 = pos(min(4, i0 + 1))
    x = lerp(p0[0], p1[0], f); y = lerp(p0[1], p1[1], f) - 110 * math.sin(math.pi * f)
    if True:
        cv.save(); cv.translate(x, y); cv.scale(0.62, 0.62); cv.translate(-40, -52)
        cv.drawOval(skia.Rect(-60, 46, 142, 66), paint("#000000", 90, blur=8))
        tenis_frente(cv, skia.Matrix(), "simples", 1.0, verde=e["chega"])
        cv.restore()
    rot = e["rotulo"]
    if rot > 0:
        k = clamp(e["rotulo_k"], 0, 1.2)
        cv.save(); cv.translate(JX0 + 250, JY0 + 120); cv.scale(k, k)
        f_ = skia.Font(F_BLACK, 56); lw = f_.measureText(T_ETAPAS)
        rr = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 28, -58, lw / 2 + 28, 20), 16, 16)
        cv.drawRRect(rr, paint(CARTAO, int(230 * rot))); cv.drawRRect(rr, paint(OURO, int(255 * rot), "stroke", 4))
        texto(cv, T_ETAPAS, 0, 0, F_BLACK, 56, OURO, int(255 * rot))
        cv.restore()
    return {"e": e, "tenis": (x, y)}


# ================================================================== cena / HUD
VEREDITOS = (("pode1", "anulado", T_ANUL, AMBAR), ("pode2", "validado1", T_VALID, VERDE),
             ("pode3", "validado2", T_VALID, VERDE))
JOGO = Jogo(VEREDITOS, (None, "perna", "voltar"), (1.35, 1.35, 1.35),
            ((790.0, 450.0), (790.0, 450.0), (800.0, 430.0)), T_LANCE)


def cena(cv, t, T):
    ts = tempo_cena(t, T, JOGO)
    k = lance_de(t, T, JOGO)
    if k == 0:
        e = estado_l1(ts, t, T)
        cam = cam_l1(ts, T, e)            # pelo relógio da cena: o quadro congelado segue a criança
        info = cena_l1(cv, t, T, cam, ts)
    elif k == 1:
        cheg = prog(t, T["pode2_fim"], T["validado1"])
        cam = (CAM_L2[0] * (1 + (0.05 * e_inout(cheg) if t < T["validado1"] else 0)),) + CAM_L2[1:]
        info = cena_l2(cv, t, T, cam, ts)
    else:
        cam = (1.0, 540.0, 763.0)
        info = cena_l3(cv, t, T, ts)
    info.update(lance=k, cam=cam, ts=ts)
    return info


def hud(cv, t, T, info):
    k = info["lance"]; cam = info["cam"]; s = cam[0]; e = info["e"]; ts = info["ts"]
    if k == 0:
        pe = info["pe"]
        cx_, cy_ = na_tela(cam, *pe.ponto(0, -150))
        k0 = 1.0 if t < T["var"] else 0.0
        k1 = e_out(prog(t, T["pode1"] + 0.12, T["pode1"] + 0.47))
        fora = 1 - prog(t, T["anulado"] + 0.3, T["anulado"] + 0.55)
        a_c = max(k0 * (1 - prog(t, T["var"], T["var"] + 0.12)), k1 * fora)
        pul = 0.5 + 0.5 * math.sin(t * 8) if t < T["var"] or T["pode1_fim"] < t < T["anulado"] else 0.0
        circulo_tele(cv, cx_ - 20 * s, cy_, 230 * s, 330 * s, 1.0 if t < T["var"] else k1, a_c, 0.7, pul)
        if e["card"] > 0:
            kc = clamp(e_back(prog(t, T["osso"] - 0.1, T["osso"] + 0.2)), 0, 1.2)
            cartao_osso(cv, JX1 - 230, JY0 + 250, 1.3 * kc, e["card"], e["emenda"], e["forca"], t)
    elif k == 1:
        pe = info["pe"]; joe = info["joe"]
        cx_, cy_ = na_tela(cam, *lerp3(joe, (pe.ax, pe.ay), 0.45))
        k1 = e_out(prog(t, T["pode2"] + 0.12, T["pode2"] + 0.47))
        fora = 1 - prog(t, T["validado1"] + 0.3, T["validado1"] + 0.55)
        pul = 0.5 + 0.5 * math.sin(t * 8) if T["pode2_fim"] < t < T["validado1"] else 0.0
        circulo_tele(cv, cx_, cy_, 120 * s, 230 * s, k1, k1 * fora, 2.1, pul)
        if e["trava"] > 0:
            for (x, y), d in ((pe.ponto(-10, -50), 0.0), (pe.ponto(70, -38), 0.1)):
                kc = clamp(e_back(prog(ts, T["rigida"] + 0.1 + d, T["rigida"] + 0.35 + d)), 0, 1.2)
                if kc > 0:
                    cadeado(cv, *na_tela(cam, x, y), 1.3 * kc, e["trava"])
        calendario(cv, JX1 - 150, JY0 + 150, ts, e["viradas"], e["cal"], 1.4)
        if e["pausa"] > 0:
            px, py = na_tela(cam, *lerp3(joe, (pe.ax, pe.ay), 0.4))
            px += 150
            cv.drawCircle(px, py, 52, paint("#000000", int(90 * e["pausa"]), blur=8))
            cv.drawCircle(px, py, 46, paint(CARTAO, int(235 * e["pausa"])))
            pl = e["play"]
            cv.drawCircle(px, py, 46, paint(lerpc("#FFFFFF", VERDE, clamp(pl)), int(255 * e["pausa"]), "stroke", 5))
            if pl < 0.5:
                for dx in (-12, 12):
                    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(px + dx - 7, py - 20, px + dx + 7, py + 20), 3, 3),
                                 paint("#FFFFFF", int(255 * e["pausa"] * (1 - 2 * pl))))
            else:
                kk = clamp((pl - 0.5) * 2, 0, 1.3)
                cv.drawPath(poli([(px - 12 * kk, py - 22 * kk), (px - 12 * kk, py + 22 * kk), (px + 22 * kk, py)]),
                            paint(VERDE, int(255 * e["pausa"])))
        if e["verde"] > 0:
            ox, oy = na_tela(cam, pe.ax - 150, pe.ay - 40)
            k_ok = e_back(prog(t, T["movimento"] + 0.3, T["movimento"] + 0.55))
            cv.save(); cv.translate(ox, oy); cv.scale(clamp(k_ok, 0, 1.2), clamp(k_ok, 0, 1.2))
            marca_ok(cv, 0, 0, 38, VERDE, e["verde"]); cv.restore()
    else:
        x, y = info["tenis"]
        k1 = e_out(prog(t, T["pode3"] + 0.12, T["pode3"] + 0.47))
        fora = 1 - prog(t, T["validado2"] + 0.3, T["validado2"] + 0.55)
        pul = 0.5 + 0.5 * math.sin(t * 8) if T["pode3_fim"] < t < T["validado2"] else 0.0
        circulo_tele(cv, x + 10, y - 10, 150, 110, k1, k1 * fora, 2.7, pul)


# ---------- o fecho: os três sinais e quem avalia
def disco(cv, x, y, r, a, k):
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawCircle(0, 0, r + 6, paint("#000000", int(90 * a), blur=10))
    cv.drawCircle(0, 0, r, paint("#EEF3F8", int(255 * a)))
    cv.drawCircle(0, 0, r, paint(AMBAR, int(255 * a), "stroke", 6))
    cv.restore()


def icone_inchaco(cv, x, y, a, k, t):
    """Perna inteira de criança, pequena, de perfil (bermuda, perna, pé) com o tornozelo inchado (halo âmbar
    pulsando). Nada cortado: cabe toda no disco."""
    es = 0.46
    pe = Pe(x - 24, y + 62, 0, 0, 0.2, es)
    hip = (x - 18, y + 62 - (PC.L1 + PC.L2 - 4) * PC.LK * es)
    disco_ = skia.Path(); disco_.addCircle(x, y, 114)
    cv.save(); cv.clipPath(disco_, skia.ClipOp.kIntersect, True)     # só a bermuda encosta na borda do disco
    joe, corpo = perna(cv, hip, pe)
    short_perna(cv, hip, joe, es)
    cv.restore()
    inch = 1 + 0.08 * math.sin(t * 6)
    ax, ay = pe.ponto(2, 4)
    r = 30 * inch
    cv.drawOval(skia.Rect(ax - r, ay - r * 0.9, ax + r, ay + r * 0.8), paint(AMBAR, int(110 * a * k), blur=6))
    cv.drawOval(skia.Rect(ax - r, ay - r * 0.9, ax + r, ay + r * 0.8), paint(AMBAR, int(255 * a * k), "stroke", 4))


def icone_mancar(cv, x, y, a, k, t):
    """Duas perninhas (traço) com passo desigual e a linha ondulada âmbar do andar mancando."""
    pt = paint(CARTAO, int(255 * a), "stroke", 9); pt.setStrokeCap(skia.Paint.kRound_Cap); pt.setStrokeJoin(skia.Paint.kRound_Join)
    b = 6 * math.sin(t * 7)
    cv.drawPath(poli([(x - 4, y - 50), (x - 30, y - 8 + b * 0.3), (x - 40, y + 34)], False), pt)
    cv.drawPath(poli([(x + 4, y - 50), (x + 10, y - 10), (x + 16, y + 20 - b)], False), pt)
    cv.drawLine(x - 40, y + 34, x - 24, y + 34, pt); cv.drawLine(x + 16, y + 20 - b, x + 30, y + 20 - b, pt)
    w = []
    for i in range(30):
        u = i / 29
        w.append((x - 60 + 120 * u, y + 52 + 9 * math.sin(u * math.pi * 3 + t * 6) * (1 if u < 0.5 else 1.8)))
    pa = paint(AMBAR, int(255 * a * k), "stroke", 5); pa.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawPath(poli(w, False), pa)


def fecho(cv, t, T):
    D = T["dor"]
    a = prog(t, D - 0.12, D + 0.1) * (1 - prog(t, T["manda"] - 0.35, T["manda"] - 0.1))
    if a <= 0:
        return
    y_ic = 560
    sobe = e_inout(prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.3))
    y_ic = lerp(640, 520, sobe)
    pulso = 1 + 0.05 * math.sin(t * 8) * janela(t, T["melhora"] - 0.05, T["manda"], 0.1, 0.1)
    itens = ((200, "dor", T["dor"]), (540, "inchaco", T["inchaco"]), (880, "mancar", T["mancar"]))
    for x, tipo, t0 in itens:
        k = clamp(e_back(prog(t, t0 - 0.08, t0 + 0.22)), 0, 1.2) * pulso
        if k <= 0:
            continue
        disco(cv, x, y_ic, 118, a, k)
        cv.save(); cv.translate(x, y_ic); cv.scale(k, k); cv.translate(-x, -y_ic)
        if tipo == "dor":
            cresce = lerp(1.6, 2.6, e_out(prog(t, T["aumenta"] - 0.05, T["aumenta"] + 0.4)))
            ziguezague(cv, x - 12, y_ic + 10, cresce, a)
            ka = e_out(prog(t, T["aumenta"] - 0.05, T["aumenta"] + 0.35))
            if ka > 0:
                cv.drawLine(x + 70, y_ic + 40, x + 70, y_ic + 40 - 80 * ka, paint(AMBAR, int(255 * a), "stroke", 8))
                PC.ponta(cv, x + 70, y_ic + 40 - 80 * ka - 4, -math.pi / 2, 24, AMBAR, a)
        elif tipo == "inchaco":
            icone_inchaco(cv, x, y_ic, a, 1.0, t)
        else:
            icone_mancar(cv, x, y_ic, a, 1.0, t)
        cv.restore()
    a_cal = janela(t, T["melhora"] - 0.15, T["avaliacao"] - 0.05, 0.15, 0.25)
    if a_cal > 0:
        calendario(cv, CX, 820, t, [T["melhora"] + 0.05 + 0.25 * i for i in range(3)], a * a_cal, 1.5)
    a_b = prog(t, T["avaliacao"] - 0.05, T["avaliacao"] + 0.25) * (1 - prog(t, T["manda"] - 0.35, T["manda"] - 0.1))
    if a_b > 0:
        kb = e_back(prog(t, T["avaliacao"] - 0.05, T["avaliacao"] + 0.35))
        acende = prog(t, T["avaliacao"] + 0.1, T["avaliacao"] + 0.45)
        cv.drawCircle(CX, 950, 220, paint(TEAL, int((30 + 50 * acende) * a_b), blur=60))
        busto(cv, CX, 980 + 40 * (1 - clamp(kb)), 1.9 * clamp(kb, 0, 1.2), lerpc("#4E9E94", TEAL, acende), a_b)
        ka = e_out(prog(t, T["avaliacao"], T["avaliacao"] + 0.45))
        if ka > 0:
            x = lerp(140, CX + 160, ka); y = lerp(330, 840, ka) - 60 * math.sin(math.pi * ka)
            apito_icone(cv, x, y, lerp(0.7, 1.0, ka), a_b * clamp(ka * 3), -14)


def _extra_T(T):
    T["apito_f"] = T["dor"] - 1.0
    T["off"] = T["dor"] - 0.48


def _selo_serie_a(t, T):
    return prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.2)


def quadro(cv, t, T, blocos, ep):
    jogo_quadro(cv, t, T, blocos, ep, JOGO, cena, hud, fecho, DESTAQUE, _selo_serie_a)


# ================================================================== som
def sons(T):
    ev = jogo_sons_base(T, JOGO)
    ev += [(T["tirou"] + 0.02, "crackle", 0.4), (T["gesso1"] + 0.05, "click", 0.35), (T["gesso1"] + 0.55, "thump", 0.5),
           (T["correr"] - 0.1, "whoosh", 0.45)]
    ev += [(T["osso"] - 0.05, "pop", 0.3), (T["colou"] + 0.1, "ding", 0.3), (T["forca"] - 0.1, "tick", 0.3),
           (T["forca"] + 0.1, "tick", 0.3)]
    ev += [(T["fina"] + 0.02, "ping", 0.25), (T["rigida"] + 0.12, "click", 0.4), (T["rigida"] + 0.22, "click", 0.35),
           (T["dias"] - 0.08, "pagina", 0.35), (T["dias"] + 0.17, "pagina", 0.3)]
    ev += [(T["musculo"] - 0.05, "pop", 0.25), (T["volta"] + 0.05, "pop", 0.3)]
    ev += [(T["movimento"] - 0.15 + 0.35 * i, "passinho", 0.32) for i in range(5)]
    ev += [(T["movimento"] + 0.4, "shimmer", 0.25)]
    ev += [(T["esporte"], "shimmer", 0.22)] + [(T["etapas"] - 0.15 + 0.1 * i, "pop", 0.22) for i in range(4)]
    ev += [(T["etapas"] + 0.75, "tick", 0.3), (T["liberacao"] + 0.2, "tick", 0.3), (T["liberacao"] + 0.15, "whoosh", 0.25),
           (T["liberacao"] + 0.35, "ping", 0.28)]
    ev += [(T["caminho"] + 0.27, "tick", 0.3), (T["caminho"] + 0.67, "tick", 0.3), (T["seguro"] + 0.37, "tick", 0.3),
           (T["seguro"] + 0.4, "shimmer", 0.3)]
    ev += [(T["dor"], "pop", 0.3), (T["aumenta"] + 0.05, "whoosh", 0.25), (T["inchaco"], "pop", 0.28),
           (T["mancar"], "pop", 0.28), (T["melhora"] + 0.05, "pagina", 0.3), (T["melhora"] + 0.3, "pagina", 0.28),
           (T["avaliacao"] + 0.1, "pop", 0.32), (T["avaliacao"] + 0.2, "shimmer", 0.4), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["var"] + 0.25, T["tirou"] + 0.25, T["gesso1"] + 0.3, T["hoje"] + 0.2, T["correr"] + 0.3,
            T["pode1"] + 0.6, T["anulado"] + 0.3, T["osso"] + 0.2, T["colou"] + 0.4, T["forca"] + 0.3,
            T["perna"] + 0.2, T["fina"] + 0.2, T["rigida"] + 0.3, T["dias"] + 0.3, T["pode2"] + 0.6,
            T["validado1"] + 0.3, T["musculo"] + 0.2, T["volta"] + 0.3, T["movimento"] + 0.3, T["movimento"] + 0.8,
            T["voltar"] + 0.3, T["esporte"] + 0.2, T["etapas"] + 0.3, T["etapas"] + 0.8, T["liberacao"] + 0.4,
            T["pode3"] + 0.6, T["validado2"] + 0.3, T["caminho"] + 0.5, T["seguro"] + 0.5, T["off"] + 0.1,
            T["dor"] + 0.2, T["aumenta"] + 0.3, T["inchaco"] + 0.3, T["mancar"] + 0.3, T["melhora"] + 0.3,
            T["avaliacao"] + 0.5, T["manda"] + 0.5, T["manda"] + 1.6]


VAOS = (("perna", 1, 0.45), ("voltar", 1, 0.45), ("dor", 1, 1.1))
render = fazer_render_jogo(quadro, ANCORAS, FIM_DE, VAOS, _extra_T, sons, tempos_previa, respiro_cta=0.8)
