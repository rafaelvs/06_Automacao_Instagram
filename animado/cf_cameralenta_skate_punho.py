# -*- coding: utf-8 -*-
"""CÂMERA LENTA - "CAIU DE SKATE: / POR QUE QUEBRA O PUNHO?". 1) a queda, que volta e passa devagar: o braço estica antes de
a mão bater; 2) o punho por dentro: dobra para trás, o peso desce e o osso do antebraço, perto da mão, é o ponto acesso;
3) a munhequeira rígida; 4) três sinais de pronto-socorro. Sem sangue e sem desvio exagerado."""
from .cf_kit import *  # noqa: F401,F403
from .cf_kit import CX, anc, boneco, brilho, chao, chip, e_inout, forma, i_dor, i_inchado, linha, mistura, montar, osso, paint, prog, rel, rrect, seta, sinais, visto, lerp, skia, PELE

ANCORAS = anc("camera=câmera", "maos=mãos", "antes", "estica", "palma", "punho", "peso", "quebrar", "munhequeira", "risco", "entortou", "inchou", "dor", "pronto=pronto-socorro")
DESTAQUE = {"mãos", "estica", "braço", "palma", "punho", "quebrar", "munhequeira", "rígida", "pronto-socorro"}
P0 = dict(tr=6, cb=0, b1=(-34, -10), b2=(30, 50), p1=(-12, -22, 84), p2=(22, -10, 90))
P1 = dict(tr=38, cb=-6, b1=(38, 60), b2=(62, 74), p1=(-24, -62, 40), p2=(8, -40, 60))
P2 = dict(tr=74, cb=-24, b1=(14, 12), b2=(24, 20), p1=(-48, -86, 40), p2=(-34, -84, 45))


def _filme(T):
    c = T["camera"]
    return [(0, .5), (.35, .5), (1.0, 1.0), (c - .15, 1.0), (c + .35, .12), (T["antes"], .3), (T["estica"] + .3, .62), (T["palma"], 1.0)]


def queda(cv, t, T, a):
    u = rel(t, _filme(T)); chao(cv, 1190, a)
    x, y = lerp(430, 560, u), lerp(836, 1012, e_inout(u)); sk = lerp(440, 170, e_inout(prog(u, .1, 1)))
    linha(cv, [(sk - 105, 1146), (sk - 78, 1158), (sk + 78, 1158), (sk + 105, 1146)], "#D9744F", 15, a)
    for d in (-58, 58):
        cv.drawCircle(sk + d, 1174, 15, paint("#EAF2F8", int(255 * a)))
    p = mistura(P0, P1, prog(u, 0, .55)) if u < .55 else mistura(P1, P2, prog(u, .55, 1))
    j = boneco(cv, x, y, p, a, 1.38, roupa="#4FA0A8", cabelo="#5A4636")
    luz = prog(t, T["maos"] - .1, T["maos"] + .2)
    if luz > 0:
        brilho(cv, *j["mao"], 46, a=a * luz, t=t)
    k = prog(t, T["estica"], T["estica"] + .3)
    if k > 0:
        chip(cv, "O BRAÇO ESTICA", 735, 560, a * k, 48)


def _punho(cv, a, dobra, luz=0.0, t=0.0, guarda=0.0):
    """Antebraço vindo de cima, mão espalmada no chão. dobra 0-1 = quanto o punho vai para trás."""
    chao(cv, 1190, a); bx = lerp(520, 420, dobra)
    linha(cv, [(bx - 60, 420), (560, 1060)], PELE, 150, a * .9); linha(cv, [(566, 1086), (700, 1118), (860, 1138)], PELE, 96, a * .9)
    linha(cv, [(600, 1080), (690, 1010)], PELE, 44, a * .9)
    osso(cv, bx - 88, 430, 508, 1030, 44, a, 1.1, 1.3); osso(cv, bx - 22, 430, 578, 1022, 54, a, 1.1, 1.75)
    for x, y in ((540, 1078), (584, 1070), (560, 1112), (608, 1106)):
        cv.drawOval(skia.Rect(x - 24, y - 19, x + 24, y + 19), paint("#F7EEDD", int(255 * a))); cv.drawOval(skia.Rect(x - 24, y - 19, x + 24, y + 19), paint("#8C7656", int(255 * a), "stroke", 3))
    for dy in (0, 22):
        osso(cv, 640, 1104 + dy, 745, 1122 + dy, 20, a); osso(cv, 756, 1124 + dy, 836, 1136 + dy, 17, a)
    if guarda > 0:
        g = a * guarda
        linha(cv, [(500, 790), (590, 1030), (690, 1072)], "#22384A", 34, g); linha(cv, [(500, 790), (590, 1030), (690, 1072)], "#5FD08A", 12, g)
        for x0, y0, x1, y1 in ((388, 852, 556, 800), (462, 1000, 612, 950), (640, 1060, 660, 1172)):
            linha(cv, [(x0, y0), (x1, y1)], "#22384A", 46, g)
    if luz > 0:
        brilho(cv, 556, 968, 62, a=a * luz, t=t); linha(cv, [(528, 984), (546, 962), (560, 978), (586, 948)], "#B4541C", 9, a * luz)


def dentro(cv, t, T, a):
    _punho(cv, a, e_inout(prog(t, T["punho"] - .1, T["punho"] + .6)), prog(t, T["quebrar"] - .3, T["quebrar"] + .1), t)
    k = prog(t, T["peso"] - .1, T["peso"] + .5); seta(cv, 572, 440, 676, 900, k, a); chip(cv, "PESO DO CORPO", 760, 440, a * k, 44)


def guarda(cv, t, T, a):
    _punho(cv, a, .35, 0, t, prog(t, T["munhequeira"] - .1, T["munhequeira"] + .35)); k = prog(t, T["risco"] - .2, T["risco"] + .2)
    visto(cv, 800, 780, 66, a * k); chip(cv, "MUNHEQUEIRA RÍGIDA", 775, 480, a * prog(t, T["munhequeira"], T["munhequeira"] + .3), 40)


def i_torto(cv, a, t=0):
    linha(cv, [(-70, 60), (-6, 4), (22, -20)], PELE, 44, a); linha(cv, [(22, -20), (20, -78)], PELE, 50, a); linha(cv, [(-64, 54), (-8, 6)], "#F7EEDD", 13, a); linha(cv, [(4, -4), (20, -26)], "#FFB547", 15, a)


def fim(cv, t, T, a):
    sinais(cv, t, T, a, [("entortou", i_torto, "ENTORTOU"), ("inchou", i_inchado, "INCHOU"), ("dor", i_dor, "DOR NÃO PASSA")], "PRONTO-SOCORRO", "pronto")


render = montar(ANCORAS, DESTAQUE, [(None, queda), ("palma", dentro), ("munhequeira", guarda), ("entortou", fim)], "camera", "CÂMERA LENTA",
                [("palma", "thump", .5), ("quebrar", "click", .45), ("munhequeira", "pop", .4), ("entortou", "pop", .35), ("inchou", "pop", .35), ("dor", "pop", .35)], ("camera", "munhequeira"))
