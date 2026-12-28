# -*- coding: utf-8 -*-
"""CÂMERA LENTA - "VIROU O TORNOZELO: / PRECISA DE RAIO-X?". Pé direito visto de frente: a sola vira para dentro e o ligamento
de fora estica; os três desfechos; os dois sinais que pedem raio-X (regra de Ottawa, em versão para leigo); os três de
pronto-socorro. Nenhuma imagem de exame."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CIANO, CX, MARFIM, MARFIM_L, PELE, VERDE, anc, brilho, cartao, chao, chip, e_inout, e_out, forma, i_formiga, lerp, linha, montar, osso, paint, prog, rel, rrect, seta, sinais, skia, texto, F_BLACK, xis)

ANCORAS = anc("camera=câmera", "vira", "ligamento", "estica", "esticar", "romper", "quebrar", "sinais", "raio=raio-x", "passos", "mancando", "apertar", "tornozelo", "meio", "torto", "frio", "dormente", "pronto=pronto-socorro")
DESTAQUE = {"vira", "ligamento", "estica", "romper", "quebrar", "raio-x", "quatro", "passos", "apertar", "osso", "tornozelo", "meio", "torto", "frio", "dormente", "pronto-socorro"}


def pe(cv, x, y, esc, a, g, luz=0.0, t=0.0, lig=1.0, quebra=0.0, pele=True):
    """Tornozelo direito de frente (o lado de fora fica à esquerda). g = graus que a sola vira para dentro."""
    cv.save(); cv.translate(x, y); cv.scale(esc, esc); r = math.radians(-g); R = lambda px, py: (px * math.cos(r) - py * math.sin(r), px * math.sin(r) + py * math.cos(r))
    if pele:
        linha(cv, [(0, -330), (0, -20)], PELE, 178, a); cv.save(); cv.rotate(-g); forma(cv, [(-88, -50), (88, -50), (104, 60), (128, 170), (112, 214), (-112, 214), (-128, 170), (-104, 60)], PELE, a); cv.restore()
    osso(cv, 14, -330, 16, -34, 74, a, 1.1, 1.45); osso(cv, -62, -330, -66, 26, 30, a, 1.1, 1.5)
    if quebra:
        linha(cv, [(-88, -26), (-68, -40), (-58, -24), (-42, -36)], "#B4541C", 9, a); brilho(cv, -66, -30, 44, a=a, t=t)
    cv.save(); cv.rotate(-g); forma(cv, [(-44, -22), (0, -30), (48, -22), (52, 34), (0, 48), (-46, 34)], MARFIM, a, MARFIM_L); forma(cv, [(-54, 58), (0, 50), (56, 58), (62, 150), (0, 178), (-60, 150)], MARFIM, a, MARFIM_L); cv.restore()
    p0, p1 = (-68, 28), R(-58, 104); c = AMBAR if luz > 0 else CIANO
    if lig >= 1:
        if luz > 0:
            linha(cv, [p0, p1], AMBAR, 42, a * .3 * luz)
        for d in (-9, 0, 9):
            linha(cv, [(p0[0] + d, p0[1]), (p1[0] + d, p1[1])], c, 7, a)
    else:
        m = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        for s, e in ((p0, (m[0] - 6, m[1] - 20)), (p1, (m[0] + 4, m[1] + 20))):
            for d in (-9, 0, 9):
                linha(cv, [(s[0] + d, s[1]), (e[0] + d * 1.9, e[1] + (d % 5) * 2)], AMBAR, 7, a)
    cv.restore()


def _u(t, T):
    c = T["camera"]
    return rel(t, [(0, .55), (.3, .55), (.7, 1), (c - .1, 1), (c + .35, 0), (T["vira"] - .1, 0), (T["estica"] + .1, 1)])


def vira(cv, t, T, a):
    u = _u(t, T); chao(cv, 1172, a); pe(cv, CX, 890, 1.24, a, 34 * e_inout(u), prog(t, T["ligamento"] - .2, T["ligamento"] + .1) if t > T["camera"] else .6, t)
    k = prog(t, T["ligamento"] - .1, T["ligamento"] + .2); chip(cv, "LIGAMENTO DE FORA", 236, 1010, a * k, 34, lmax=310)


def tres(cv, t, T, a):
    for ch, x, s, kw in (("esticar", 200, "ESTICOU", dict(luz=1)), ("romper", 540, "ROMPEU", dict(lig=0)), ("quebrar", 880, "QUEBROU", dict(quebra=1, luz=1))):
        k = e_out(prog(t, T[ch] - .3, T[ch] + .15))
        if k > 0:
            cartao(cv, x, 800, 320, 620, k, a); cv.save(); cv.clipRect(skia.Rect(-156, -300, 156, 300)); pe(cv, -14, 20, .76, a * k, 22, t=t, **kw); cv.restore(); chip(cv, s, 0, 276, a * k, 40, lmax=270); cv.restore()


def pegadas(cv, t, T, a):
    q = prog(t, T["raio"] - .2, T["raio"] + .2); chip(cv, "PEDEM RAIO-X", CX, 470, a * q, 56); v = prog(t, T["passos"] - .3, T["passos"] + .5)
    for i in range(4):
        x, y = 210 + i * 220, 900 + (60 if i % 2 else -60); k = prog(v, i / 4, i / 4 + .2) if v > 0 else 0; c = "#5E7F96"
        cv.save(); cv.translate(x, y); cv.rotate(80); forma(cv, [(-34, -70), (0, -88), (36, -66), (30, 0), (26, 70), (0, 88), (-26, 70), (-22, 0)], c if k < 1 or i else AMBAR, a * (.35 + .65 * k)); cv.restore()
        texto(cv, str(i + 1), x, y + 130, F_BLACK, 46, "#FFFFFF", int(255 * a * k))
    xis(cv, CX, 640, 84, a * prog(t, T["mancando"] - .4, T["mancando"])); chip(cv, "NÃO DÁ QUATRO PASSOS", CX, 1170, a * prog(t, T["passos"] - .1, T["passos"] + .2), 48)


def aperta(cv, t, T, a):
    forma(cv, [(300, 420), (500, 420), (506, 640), (560, 790), (740, 880), (900, 960), (930, 1030), (850, 1070), (330, 1070), (252, 1010), (254, 900), (300, 780), (308, 620)], PELE, a)
    osso(cv, 430, 440, 412, 830, 62, a, 1.1, 1.6); osso(cv, 346, 440, 344, 856, 28, a, 1.0, 1.7); forma(cv, [(350, 856), (472, 850), (506, 904), (430, 930), (350, 908)], MARFIM, a, MARFIM_L); forma(cv, [(284, 956), (340, 920), (470, 936), (500, 986), (430, 1026), (308, 1034)], MARFIM, a, MARFIM_L)
    forma(cv, [(512, 906), (590, 918), (610, 990), (520, 996)], MARFIM, a, MARFIM_L); osso(cv, 626, 950, 860, 1018, 40, a, 1.4, 1.2)
    for ch, x, y, s, lx, ly in (("tornozelo", 344, 838, "TORNOZELO", 760, 640), ("meio", 604, 952, "MEIO DO PÉ", 800, 790)):
        k = prog(t, T[ch] - .2, T[ch] + .1); brilho(cv, x, y, 50, a=a * k, t=t); chip(cv, s, lx, ly, a * k, 44, lmax=380)
    chip(cv, "DOR AO APERTAR O OSSO", CX, 1180, a * prog(t, T["apertar"] - .1, T["apertar"] + .2), 46)


def i_torto(cv, a, t=0):
    cv.save(); pe(cv, 0, 10, .34, a, 40); cv.restore()


def i_frio(cv, a, t=0):
    for i in range(3):
        w = i * math.pi / 3 + t * .4; x, y = 78 * math.cos(w), 78 * math.sin(w); linha(cv, [(-x, -y), (x, y)], CIANO, 11, a)
        for s in (-1, 1):
            for d in (.5, -.5):
                linha(cv, [(s * x * .62, s * y * .62), (s * (x * .62 + 28 * math.cos(w + d)), s * (y * .62 + 28 * math.sin(w + d)))], CIANO, 8, a)


def i_dorm(cv, a, t=0):
    forma(cv, [(-84, -46), (-30, -56), (0, -14), (56, 8), (88, 32), (80, 50), (-84, 50)], PELE, a)
    for i in range(8):
        for j in range(3):
            if i * 18 - 70 < 0 or j > 0:
                cv.drawCircle(-68 + i * 18, -20 + j * 24, 4, paint("#7A4A00", int(255 * a * (.6 + .4 * math.sin(t * 7 + i + j)))))


def ps(cv, t, T, a):
    sinais(cv, t, T, a, [("torto", i_torto, "TORTO"), ("frio", i_frio, "PÉ FRIO"), ("dormente", i_dorm, "DORMENTE")], "PRONTO-SOCORRO NA HORA", "pronto")


render = montar(ANCORAS, DESTAQUE, [(None, vira), ("esticar", tres), ("sinais", pegadas), ("apertar", aperta), ("torto", ps)], "camera", "CÂMERA LENTA",
                [("camera", "whoosh", .4), ("estica", "ping", .35), ("esticar", "pop", .35), ("romper", "click", .4), ("quebrar", "thump", .4), ("raio", "ding", .35), ("passos", "tick", .35), ("tornozelo", "pop", .35), ("meio", "pop", .35), ("torto", "pop", .35), ("frio", "pop", .35), ("dormente", "pop", .35)], ("camera", "esticar"))
