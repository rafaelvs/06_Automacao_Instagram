# -*- coding: utf-8 -*-
"""Kit de desenho do lote de janeiro/2027: boneco articulado de perfil, ossos, cartões de sinais, câmera lenta e lances do
VAR. A cena só descreve as FASES (cada uma entra na palavra-âncora) e chama `montar`. Pessoas sem rosto, nada de sangue,
nada de exame de verdade; todo texto desenhado tem de estar em ep["tela"]."""
import math

import skia

from .cf_alongamento import (BG_OUT, CX, F_BLACK, F_SEMI, H, OURO, W, C, clamp, e_back, e_inout, e_out, fundo, lerp, paint,
                             prog, texto)
from .cf_comum import fazer_render, selo_como_funciona
from .cf_frente import cabe, capa_frente, interface_frente

MARFIM, MARFIM_B, MARFIM_L = "#F7EEDD", "#D5C3A2", "#8C7656"
CART, CART_L = "#8FC4DC", "#4D7F99"                    # cartilagem
AMBAR, VERDE, CIANO = "#FFB547", "#5FD08A", "#6FD3F2"
PELE, PELE_S = "#E3C4A4", "#C9A582"
CARTAO, BORDA = "#12293A", "#5E7F96"
PISO = "#29485B"


def anc(*itens):
    """'palma' | 'punho2=punho/2' | 'mao=mãos' -> mapa de âncoras do cf_comum."""
    m = {"manda": ("manda", 1, False)}
    for s in itens:
        ch, _, resto = s.partition("=")
        pal, _, n = (resto or ch).partition("/")
        m[ch] = (pal, int(n or 1), False)
    return m


def rrect(x0, y0, x1, y1, r):
    return skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r)


def linha(cv, pts, cor, larg, a=1.0, traco=None):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    pt = paint(cor, int(255 * a), "stroke", larg); pt.setStrokeJoin(skia.Paint.kRound_Join)
    if traco:
        pt.setPathEffect(skia.DashPathEffect.Make(list(traco), 0))
    cv.drawPath(p, pt)


def suave(pts, fecha=False):
    """Curva lisa que passa pelos pontos (Catmull-Rom)."""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0])
    g = (lambda i: pts[i % n]) if fecha else (lambda i: pts[min(max(i, 0), n - 1)])
    for i in range(n if fecha else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, *c)
    if fecha:
        p.close()
    return p


def forma(cv, pts, cor, a=1.0, borda=None, larg=3, fecha=True):
    p = suave(pts, fecha)
    cv.drawPath(p, paint(cor, int(255 * a)))
    if borda:
        cv.drawPath(p, paint(borda, int(255 * a), "stroke", larg))
    return p


def brilho(cv, x, y, r, cor=AMBAR, a=1.0, t=0.0):
    pul = 1 + 0.08 * math.sin(t * 6)
    cv.drawCircle(x, y, r * pul, paint(cor, int(110 * a), blur=r * 0.35))
    cv.drawCircle(x, y, r * 0.8 * pul, paint(cor, int(235 * a), "stroke", 5))


def seta(cv, x0, y0, x1, y1, k=1.0, a=1.0, cor=OURO, larg=12):
    if k <= 0 or a <= 0:
        return
    x1, y1 = lerp(x0, x1, k), lerp(y0, y1, k); g = math.atan2(y1 - y0, x1 - x0); c = larg * 2.4
    linha(cv, [(x0, y0), (x1 - c * .7 * math.cos(g), y1 - c * .7 * math.sin(g))], cor, larg, a)
    p = skia.Path(); p.moveTo(x1 + 4 * math.cos(g), y1 + 4 * math.sin(g))
    for d in (2.55, -2.55):
        p.lineTo(x1 + c * math.cos(g + d), y1 + c * math.sin(g + d))
    p.close(); cv.drawPath(p, paint(cor, int(255 * a)))


def chip(cv, s, x, y, a=1.0, tam=44, cor="#FFFFFF", borda=OURO, lmax=900):
    if a <= 0:
        return
    tam = cabe(s, F_BLACK, tam, lmax); w = skia.Font(F_BLACK, tam).measureText(s); k = 0.9 + 0.1 * clamp(a)
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    r = rrect(-w / 2 - 26, -tam * 1.1, w / 2 + 26, tam * 0.42, 18)
    cv.drawRRect(r, paint("#0B1824", int(240 * a))); cv.drawRRect(r, paint(borda, int(255 * a), "stroke", 3))
    texto(cv, s, 0, 0, F_BLACK, tam, cor, int(255 * a)); cv.restore()


def visto(cv, x, y, r, a=1.0, cor=VERDE):
    if a > 0:
        cv.drawCircle(x, y, r, paint(cor, int(255 * a)))
        linha(cv, [(x - r * .45, y + r * .02), (x - r * .1, y + r * .38), (x + r * .48, y - r * .34)], "#0B1824", r * .22, a)


def xis(cv, x, y, r, a=1.0, cor=AMBAR):
    if a > 0:
        cv.drawCircle(x, y, r, paint(cor, int(255 * a)))
        for s in (-1, 1):
            linha(cv, [(x - r * .36, y - s * r * .36), (x + r * .36, y + s * r * .36)], "#0B1824", r * .22, a)


def chao(cv, y, a=1.0, x0=90, x1=990):
    linha(cv, [(x0, y), (x1, y)], PISO, 10, a)


# ------------------------------------------------------------------ boneco de perfil (sem rosto)
ADULTO = dict(tronco=150, pesc=22, cab=41, braco=80, ante=76, coxa=102, perna=100, pe=42, l=36)
CRIANCA = dict(tronco=98, pesc=12, cab=38, braco=52, ante=48, coxa=62, perna=60, pe=30, l=28)


def _anda(p, g, d):                                     # 0 = para baixo; positivo = para a frente (direita)
    return p[0] + d * math.sin(math.radians(g)), p[1] + d * math.cos(math.radians(g))


def mistura(p0, p1, k):
    def m(a, b):
        return tuple(m(x, y) for x, y in zip(a, b)) if isinstance(a, tuple) else lerp(a, b, k)
    return {c: m(p0[c], p1[c]) for c in p0}


def boneco(cv, x, y, pose, a=1.0, esc=1.0, corpo=ADULTO, roupa="#5B8DB0", calca="#3C5A72", cabelo="#3A2C22", sapato="#22384A",
           vira=False, coque=False):
    """(x, y) = quadril. pose: tr = inclinação do tronco para a frente; cb = da cabeça; b1/b2 = (braço, antebraço) do lado
    de lá e de cá; p1/p2 = (coxa, perna, pé). Devolve os pontos do lado de cá, já na tela."""
    if a <= 0:
        return None
    m = corpo; cv.save(); cv.translate(x, y); cv.scale(-esc if vira else esc, esc)
    q = (0.0, 0.0); o = _anda(q, 180 - pose["tr"], m["tronco"]); n = _anda(o, 180 - pose["tr"] - pose.get("cb", 0), m["pesc"] + m["cab"])
    pts = {}
    def perna(g, esc_cor):
        j = _anda(q, g[0], m["coxa"]); tz = _anda(j, g[1], m["perna"]); pt = _anda(tz, g[2], m["pe"])
        linha(cv, [tz, pt], sapato, m["l"] * .72, a); linha(cv, [q, j, tz], esc_cor, m["l"] * 1.05, a)
        return j, tz, pt
    def braco(g, pele, manga):
        c = _anda(o, g[0], m["braco"]); mm = _anda(c, g[1], m["ante"])
        linha(cv, [o, c, mm], pele, m["l"] * .68, a); linha(cv, [o, _anda(o, g[0], m["braco"] * .72)], manga, m["l"] * .86, a)
        cv.drawCircle(mm[0], mm[1], m["l"] * .42, paint(pele, int(255 * a)))
        return c, mm
    esc_calca, esc_roupa = "#2E4759", "#44708E"
    pts["mao1"] = braco(pose["b1"], PELE_S, esc_roupa)[1]; pts["pe1"] = perna(pose["p1"], esc_calca)[1]
    pts["joelho"], pts["torn"], pts["pe"] = perna(pose["p2"], calca)
    linha(cv, [q, _anda(q, 180 - pose["tr"], m["tronco"] * .94)], roupa, m["l"] * 1.75, a)
    linha(cv, [o, _anda(o, 180 - pose["tr"], m["pesc"])], PELE, m["l"] * .7, a)
    cv.save(); cv.translate(*n); cv.rotate(pose["tr"] + pose.get("cb", 0)); r = m["cab"]
    cv.drawOval(skia.Rect(-r * .92, -r, r * .92, r), paint(PELE, int(255 * a))); cv.drawCircle(r * .9, r * .18, r * .15, paint(PELE, int(255 * a)))
    p = skia.Path(); p.moveTo(r * .72, -r * .62); p.cubicTo(r * .1, -r * 1.32, -r * 1.12, -r * 1.1, -r * 1.02, 0)
    p.cubicTo(-r * 1.0, r * .42, -r * .8, r * .62, -r * .62, r * .6); p.cubicTo(-r * .4, r * .1, -r * .2, -r * .35, r * .72, -r * .62); p.close()
    cv.drawPath(p, paint(cabelo, int(255 * a)))
    if coque:
        cv.drawCircle(-r * .98, -r * .5, r * .38, paint(cabelo, int(255 * a)))
    cv.restore()
    pts["cotov"], pts["mao"] = braco(pose["b2"], PELE, roupa); pts["ombro"], pts["cab"], pts["quad"] = o, n, q
    cv.restore(); s = -esc if vira else esc
    return {k: (x + v[0] * s, y + v[1] * esc) for k, v in pts.items()}


EM_PE = dict(tr=2, cb=2, b1=(-8, 4), b2=(8, 16), p1=(-4, -4, 88), p2=(4, 2, 88))
SENTADO = dict(tr=-2, cb=4, b1=(30, 70), b2=(34, 74), p1=(86, -2, 88), p2=(90, 2, 88))


def passo(t, vel=5.0, amp=1.0):
    """Pose de caminhada em função do tempo."""
    s = math.sin(t * vel); c = math.cos(t * vel)
    return dict(tr=4, cb=0, b1=(26 * s * amp, 26 * s * amp + 22), b2=(-26 * s * amp, -26 * s * amp + 22),
                p1=(-26 * s * amp, -26 * s * amp - 26 * max(0, -c) * amp, 90 - 14 * s), p2=(26 * s * amp, 26 * s * amp - 26 * max(0, c) * amp, 90 + 14 * s))


# ------------------------------------------------------------------ ossos
def osso(cv, x0, y0, x1, y1, larg, a=1.0, c0=1.55, c1=1.55, cor=MARFIM, borda=MARFIM_L):
    """Osso longo entre dois pontos: haste + extremidades alargadas (c0/c1 = quanto cada uma alarga)."""
    L = math.hypot(x1 - x0, y1 - y0); g = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90
    cv.save(); cv.translate(x0, y0); cv.rotate(g); l = larg / 2; e = min(larg * 1.1, L * .28)
    pts = [(-l * c0 * .6, -l * .25), (0, 0), (l * c0 * .6, -l * .25), (l * c0, l * .55), (l * 1.02, e), (l * .92, L / 2), (l * 1.02, L - e), (l * c1, L - l * .55),
           (l * c1 * .6, L + l * .25), (0, L), (-l * c1 * .6, L + l * .25), (-l * c1, L - l * .55), (-l * 1.02, L - e), (-l * .92, L / 2), (-l * 1.02, e), (-l * c0, l * .55)]
    p = suave(pts, True); sh = skia.GradientShader.MakeLinear([skia.Point(-l * 1.4, 0), skia.Point(l * 1.4, 0)],
                                                              [C(MARFIM_B, int(255 * a)), C(cor, int(255 * a)), C(MARFIM_B, int(255 * a))], [0, .42, 1])
    cv.drawPath(p, paint(cor, int(255 * a), shader=sh)); cv.drawPath(p, paint(borda, int(255 * a), "stroke", 3)); cv.restore()


def joelho(cv, x, y, esc=1.0, a=1.0, luz=0.0, haste=250, patela=False, fibula=True):
    """Joelho de frente: fêmur, cartilagem, meniscos e tíbia. (x, y) = centro da articulação; `luz` acende a cartilagem."""
    cv.save(); cv.translate(x, y); cv.scale(esc, esc); h = haste
    if fibula:
        osso(cv, 104, 74, 92, h, 24, a, 1.5, 1.0)
    cor = CART if luz <= 0 else OURO
    fem = [(-44, -h), (44, -h), (46, -170), (62, -110), (100, -70), (104, -30), (74, -12), (34, -18), (0, -34), (-34, -18), (-74, -12), (-104, -30), (-100, -70), (-62, -110), (-46, -170)]
    tib = [(-100, 26), (-52, 20), (0, 14), (52, 20), (100, 26), (98, 62), (60, 108), (44, 170), (42, h), (-42, h), (-44, 170), (-60, 108), (-98, 62)]
    for pts, c in ((fem, [(-98, -34), (-74, -10), (-34, -15), (0, -31), (34, -15), (74, -10), (98, -34)]), (tib, [(-96, 24), (-52, 18), (0, 13), (52, 18), (96, 24)])):
        forma(cv, pts, MARFIM, a, MARFIM_L); q = suave(c)
        if luz > 0:
            cv.drawPath(q, paint(OURO, int(170 * a * luz), "stroke", 26, blur=9))
        cv.drawPath(q, paint(cor, int(255 * a), "stroke", 12))
    for s in (-1, 1):
        cv.drawOval(skia.Rect(s * 84 - 22, -6, s * 84 + 22, 15), paint("#6FA0B8", int(255 * a)))
    if patela:
        forma(cv, [(-42, -96), (0, -112), (42, -96), (40, -54), (0, -26), (-40, -54)], MARFIM, a, MARFIM_L)
    cv.restore()


def silhueta_joelho(cv, x, y, esc=1.0, a=1.0, incha=0.0, cor=PELE, h=300):
    i = 34 * incha
    forma(cv, [(x + dx * esc, y + dy * esc) for dx, dy in ((-122, -h), (122, -h), (118, -150), (120 + i, -50), (122 + i, 20), (104, 100), (112, 190), (92, h), (-92, h), (-112, 190), (-104, 100), (-122 - i, 20), (-120 - i, -50), (-118, -150))], cor, a)


# ------------------------------------------------------------------ cartões
def cartao(cv, x, y, l, h, k, a=1.0, borda=BORDA):
    """Abre o cartão (save + translate no centro); quem chama desenha e dá cv.restore()."""
    cv.save(); cv.translate(x, y + (1 - k) * 50); cv.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
    r = rrect(-l / 2, -h / 2, l / 2, h / 2, 26)
    cv.drawRRect(r, paint(CARTAO, int(255 * a * k))); cv.drawRRect(r, paint(borda, int(255 * a * k), "stroke", 3))


def sinais(cv, t, T, a, itens, faixa=None, t_faixa=None, y0=None, borda=BORDA):
    """Cartões de sinais, cada um na sua palavra. itens: [(chave, ícone(cv, a, t), rótulo)]; faixa = tarja de destino."""
    n = len(itens); col = n if n <= 3 else 2; l = {1: 420, 2: 420, 3: 312}[col]; h = 330 if n <= 3 else 310
    lin = math.ceil(n / col); y0 = y0 or (800 if lin == 1 else 640)
    if faixa:
        k = e_out(prog(t, T[t_faixa] - .1, T[t_faixa] + .3)) * a
        if k > 0:
            cv.drawRRect(rrect(90, 372, 990, 466, 24), paint("#B4541C", int(255 * k)))
            texto(cv, faixa, CX, 437, F_BLACK, cabe(faixa, F_BLACK, 54, 840), "#FFFFFF", int(255 * k))
    for i, (ch, ico, rot) in enumerate(itens):
        k = e_out(prog(t, T[ch] - .2, T[ch] + .25))
        if k <= 0:
            continue
        nl = n - (lin - 1) * col if i // col == lin - 1 else col
        x = CX + ((i % col) - (nl - 1) / 2) * (l + 22); y = y0 + (i // col) * (h + 22)
        cartao(cv, x, y, l, h, k, a, borda); cv.save(); cv.translate(0, -34); ico(cv, a * k, t); cv.restore()
        texto(cv, rot, 0, h / 2 - 32, F_BLACK, cabe(rot, F_BLACK, 34, l - 34), "#FFFFFF", int(255 * a * k)); cv.restore()


def i_dor(cv, a, t=0):
    p = [(-14, -84), (26, -84), (6, -22), (44, -22), (-22, 84), (-4, 8), (-42, 8)]
    q = skia.Path(); q.moveTo(*p[0]); [q.lineTo(*z) for z in p[1:]]; q.close(); cv.drawPath(q, paint(AMBAR, int(255 * a)))


def i_inchado(cv, a, t=0):
    cv.save(); cv.scale(.5, .5); silhueta_joelho(cv, 0, 0, .62, a, 1.0); cv.restore()
    k = 5 * math.sin(t * 4)
    for s in (-1, 1):
        seta(cv, s * 62, -8, s * (98 + k), -8, 1, a, AMBAR, 8)


def i_quente(cv, a, t=0):
    cv.drawRRect(rrect(-17, -86, 17, 46, 17), paint("#EAF2F8", int(255 * a))); cv.drawCircle(0, 56, 30, paint("#EAF2F8", int(255 * a)))
    cv.drawCircle(0, 56, 20, paint("#FF7A45", int(255 * a))); cv.drawRRect(rrect(-7, -54, 7, 56, 7), paint("#FF7A45", int(255 * a)))
    for i in range(3):
        linha(cv, [(30, -64 + i * 26), (46, -64 + i * 26)], "#EAF2F8", 6, a)


def i_travado(cv, a, t=0):
    p = skia.Path(); p.addArc(skia.Rect(-36, -84, 36, 0), 180, 180); cv.drawPath(p, paint("#EAF2F8", int(255 * a), "stroke", 15))
    linha(cv, [(-36, -42), (-36, -18)], "#EAF2F8", 15, a); linha(cv, [(36, -42), (36, -18)], "#EAF2F8", 15, a)
    cv.drawRRect(rrect(-58, -22, 58, 74, 14), paint(AMBAR, int(255 * a))); cv.drawCircle(0, 20, 12, paint("#0B1824", int(255 * a))); linha(cv, [(0, 22), (0, 46)], "#0B1824", 9, a)


def i_formiga(cv, a, t=0):
    """Mão com pontinhos (dormência)."""
    mao(cv, 0, 10, .62, a)
    for i in range(-3, 4):
        for j in range(-4, 4):
            x, y = i * 15 + (7 if j % 2 else 0), j * 15 + 14
            if abs(x) < 40 and abs(y - 12) < 46:
                cv.drawCircle(x, y, 3.4, paint("#7A4A00", int(255 * a * (.6 + .4 * math.sin(t * 7 + i + j)))))


def i_lupa(cv, a, t=0):
    cv.drawCircle(-12, -14, 50, paint("#CFE7F2", int(255 * a))); cv.drawCircle(-12, -14, 50, paint("#EAF2F8", int(255 * a), "stroke", 12)); linha(cv, [(26, 26), (66, 68)], AMBAR, 20, a)


def mao(cv, x, y, esc=1.0, a=1.0, cor=PELE):
    """Mão aberta de frente, dedos para cima."""
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    for dx, y1, w in ((-46, -92, 25), (-16, -112, 27), (15, -106, 27), (45, -82, 24)):
        linha(cv, [(dx * .85, 0), (dx, y1)], cor, w, a)
    linha(cv, [(-40, 52), (-88, 4)], cor, 29, a); cv.drawRRect(rrect(-58, -22, 58, 92, 36), paint(cor, int(255 * a))); cv.restore()


# ------------------------------------------------------------------ montagem da cena
def cantos(cv, a, cor=AMBAR):
    for sx in (0, 1):
        for sy in (0, 1):
            x, y = (60, 1020)[sx], (350, 1262)[sy]; dx, dy = (1 - 2 * sx) * 58, (1 - 2 * sy) * 58
            linha(cv, [(x + dx, y), (x, y), (x, y + dy)], cor, 7, a)


def selo(cv, s, a, cor=OURO):
    if a > 0:
        w = skia.Font(F_BLACK, 32).measureText(s); cv.drawRRect(rrect(CX - w / 2 - 34, 150, CX + w / 2 + 34, 204, 27), paint("#FFFFFF", int(28 * a)))
        texto(cv, s, CX, 190, F_BLACK, 32, cor, int(255 * a))


def fases(cv, t, T, lista):
    """[(chave|None, função(cv, t, T, a))]: cada fase entra em T[chave] - 0,25 s e sai quando a seguinte entra."""
    ini = [-9 if c is None else T[c] - .25 for c, _ in lista]; fim = ini[1:] + [T["manda"] - .25]
    for (c, f), i, z in zip(lista, ini, fim):
        a = (1.0 if c is None else e_out(prog(t, i + .12, i + .5))) * (1 - e_inout(prog(t, z, z + .3)))
        if a > 0.004:
            f(cv, t, T, a)


def rel(t, seq):
    """Tempo do filme: seq [(t_vídeo, tempo_filme)] com trechos lineares (câmera lenta, congelar, voltar)."""
    if t <= seq[0][0]:
        return seq[0][1]
    for (a, u), (b, v) in zip(seq, seq[1:]):
        if t < b:
            return lerp(u, v, prog(t, a, b))
    return seq[-1][1]


def montar(ancoras, destaque, lista, t_gancho, nome, sons=(), lenta=None, nota=""):
    """render da cena. t_gancho: âncora em que o gancho sai; nome: selo do formato; sons: [(âncora, som, ganho)];
    lenta: (âncora_ini, âncora_fim) com a moldura e o selo CÂMERA LENTA só enquanto a lentidão está ligada."""
    def quadro(cv, t, T, blocos, ep):
        fundo(cv, t); fases(cv, t, T, lista(T) if callable(lista) else lista)
        fim = 1 - prog(t, T["manda"] - .3, T["manda"] + .1); ts = T[t_gancho] - .3
        if lenta:
            k = prog(t, T[lenta[0]] - .1, T[lenta[0]] + .2) * (1 - prog(t, T[lenta[1]] - .3, T[lenta[1]])) * fim
            cantos(cv, k); selo(cv, nome, k * prog(t, ts + .35, ts + .6), AMBAR)
        else:
            k = e_out(prog(t, ts + .4, ts + .9)) * fim
            (selo_como_funciona(cv, k) if nome == "COMO FUNCIONA" else selo(cv, nome, k))
        capa_frente(cv, t, ts, *ep["gancho"]); interface_frente(cv, t, T, blocos, destaque, nota=nota)

    def ev(T):
        return [(max(0, T[c] - .08), s, g) for c, s, g in sons] + [(T["manda"] + .05, "whoosh", .45)]

    def tempos(T):
        ks = sorted({round(T[c] + .75, 2) for c in ancoras if c != "manda"}); return [0.0] + ks + [T["manda"] + 1.6]
    return fazer_render(quadro, ancoras, ev, tempos)


# ------------------------------------------------------------------ CHAMA O VAR
def lances(lista_l):
    """lista_l: [(âncora_pergunta|None, âncora_veredito, 'VALIDADO'|'ANULADO'|'DEPENDE', desenho(cv, t, T, a, k))] -> fases.
    k = 0 antes do veredito e 1 depois: o desenho mostra o lance e, com k, a resposta."""
    def fase(i, ver, res, des):
        def f(cv, t, T, a):
            r = rrect(70, 372, 1010, 1204, 34); cv.drawRRect(rrect(56, 358, 1024, 1218, 44), paint("#05101A", int(255 * a)))
            cv.drawRRect(r, paint("#1B4258", int(255 * a))); cv.save(); cv.clipRRect(r, True)
            k = e_out(prog(t, T[ver] - .05, T[ver] + .35)); des(cv, t, T, a, k); cv.restore()
            cor = {"VALIDADO": VERDE, "ANULADO": AMBAR}.get(res, CIANO)
            cv.drawRRect(r, paint(cor if k > 0 else "#5E7F96", int(255 * a), "stroke", 6))
            chip(cv, f"LANCE {i}", 176, 444, a, 34, "#FFFFFF", BORDA, 200)
            if k > 0:
                s = 1 + .5 * (1 - e_out(prog(t, T[ver] - .05, T[ver] + .15))); cv.save(); cv.translate(CX, 1158); cv.scale(s, s); cv.rotate(-3)
                w = skia.Font(F_BLACK, 74).measureText(res); q = rrect(-w / 2 - 30, -76, w / 2 + 30, 24, 14)
                cv.drawRRect(q, paint("#0B1824", int(235 * a * k))); cv.drawRRect(q, paint(cor, int(255 * a * k), "stroke", 8))
                texto(cv, res, 0, 0, F_BLACK, 74, cor, int(255 * a * k)); cv.restore()
        return f
    return [(p, fase(i, v, r, d)) for i, (p, v, r, d) in enumerate(lista_l, 1)]
