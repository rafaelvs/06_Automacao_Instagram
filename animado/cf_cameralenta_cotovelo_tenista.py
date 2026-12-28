# -*- coding: utf-8 -*-
"""CÂMERA LENTA - "COTOVELO DE TENISTA / EM QUEM NUNCA JOGOU?" (pauta aprovada em 12/12/2026). O braço ergue a xícara; na
lentidão a mão aperta e os músculos do antebraço puxam o ponto de fora do cotovelo; a repetição acende o ponto; com o tempo a
dor baixa (sem zerar); três sinais pedem avaliação."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CX, PELE, PELE_S, VERDE, anc, brilho, chip, clamp, e_inout, e_out, forma, i_formiga, lerp, linha, montar, osso, paint, prog,
                     rel, rrect, seta, sinais, skia, i_quente)

ANCORAS = anc("xicara=xícara", "tenista", "nunca", "camera=câmera", "segurar=segurar/2", "musculos=músculos", "puxam", "prendem", "ponto", "fora", "repetir", "doi=dói/2", "melhorar", "tempo", "tarefas", "forca=força", "formigou", "inchou", "avaliacao=avaliação")
DESTAQUE = {"cotovelo", "xícara", "tenista", "nunca", "músculos", "puxam", "ponto", "repetir", "melhorar", "tempo", "força", "formigou", "avaliação"}
OM, CO = (270, 470), (330, 1010)


def xicara(cv, x, y, a):
    p = skia.Path(); p.moveTo(x - 62, y - 62); p.lineTo(x + 62, y - 62); p.lineTo(x + 46, y + 50); p.lineTo(x - 46, y + 50); p.close(); cv.drawPath(p, paint("#EAF2F8", int(255 * a)))
    cv.drawOval(skia.Rect(x + 40, y - 40, x + 100, y + 26), paint("#EAF2F8", int(255 * a), "stroke", 14)); cv.drawRect(skia.Rect(x - 60, y - 34, x + 58, y - 16), paint("#4FA0A8", int(255 * a)))


def braco(cv, t, a, ergue, aperta=0.0, ponto=0.0, dentro=1.0):
    g = math.radians(lerp(8, -26, ergue)); L = 480; m = (CO[0] + L * math.cos(g), CO[1] + L * math.sin(g)); f = lambda d, n=0: (CO[0] + d * math.cos(g) - n * math.sin(g), CO[1] + d * math.sin(g) + n * math.cos(g))
    linha(cv, [OM, CO], PELE, 176, a); linha(cv, [CO, f(L * .55)], PELE, 158, a); linha(cv, [f(L * .5), f(L - 30)], PELE, 118, a); linha(cv, [(OM[0] - 4, OM[1] - 40), (296, 720)], "#8A7BA8", 204, a)
    osso(cv, 300, 640, CO[0], CO[1] - 26, 56, a * dentro, 1.1, 1.9); osso(cv, *f(26, 20), *f(L - 50, 14), 32, a * dentro, 1.4, 1.2); osso(cv, *f(30, -22), *f(L - 50, -20), 28, a * dentro, 1.2, 1.5)
    if aperta > 0:
        i = 9 * aperta * (1 + .3 * math.sin(t * 6))
        for n, k in ((-46, 1), (-24, .8), (-66, .7)):
            q = forma(cv, [(CO[0] + 10, CO[1] - 52), f(110, n - i), f(210, n - i * .8), f(330, n * .8 + 10), f(L - 40, -24), f(320, n * .6 + 22), f(190, n + 20), f(100, n + 20)], "#C8615A", a * aperta * .9 * k, "#8E3E3A", 2)
    xicara(cv, m[0] + 66, m[1] - 26, a); fx = 3 * aperta
    for j in range(4):
        linha(cv, [(m[0] - 20, m[1] - 34 + j * 26), (m[0] + 44 - fx, m[1] - 52 + j * 27)], PELE if j else PELE_S, 27, a)
    p = (CO[0] + 8, CO[1] - 56)
    if ponto > 0:
        brilho(cv, *p, 48, a=a * ponto, t=t)
    return p, f


def capa(cv, t, T, a):
    braco(cv, t, a, .5 + .5 * math.sin(t * 2.2), 0, .85, .0)
    k = prog(t, T["nunca"] - .2, T["nunca"] + .2) * a                                    # raquete com X
    if k > 0:
        cv.drawOval(skia.Rect(700, 460, 860, 650), paint("#EAF2F8", int(255 * k), "stroke", 14)); linha(cv, [(780, 650), (780, 760)], AMBAR, 24, k)
        for d in (-40, 0, 40):
            linha(cv, [(780 + d, 478), (780 + d, 632)], "#EAF2F8", 3, k); linha(cv, [(716, 555 + d), (844, 555 + d)], "#EAF2F8", 3, k)
        linha(cv, [(690, 780), (880, 450)], "#FF7A45", 16, k)


def lento(cv, t, T, a):
    pux = prog(t, T["musculos"] - .3, T["puxam"] + .1); p, f = braco(cv, t, a, .35 + .1 * math.sin(t * 1.2), pux, prog(t, T["ponto"] - .2, T["ponto"] + .2))
    k = prog(t, T["puxam"] - .1, T["puxam"] + .4) * (1 - prog(t, T["prendem"], T["prendem"] + .3)); s, e = f(360, -130), f(130, -150); seta(cv, *s, *e, k, a)
    chip(cv, "MÚSCULOS", 690, 640, a * pux * (1 - prog(t, T["prendem"], T["prendem"] + .3)), 46); chip(cv, "LADO DE FORA DO COTOVELO", 725, 560, a * prog(t, T["fora"] - .1, T["fora"] + .2), 38, lmax=560)


def repete(cv, t, T, a):
    v = t - T["repetir"]; braco(cv, t, a, .5 - .5 * math.cos(max(v, 0) * 9), .8, .5 + .5 * prog(t, T["doi"] - .1, T["doi"] + .2))
    for i in range(5):
        cv.drawCircle(560 + i * 84, 520, 25, paint(AMBAR if v > i * .25 else "#5E7F96", int(255 * a)))


def melhora(cv, t, T, a):
    k = e_inout(prog(t, T["melhorar"], T["tempo"] + .6)); x0, x1 = 170, 910
    pts = [(lerp(x0, x1, u / 30), 1010 - 330 * math.exp(-2.1 * u / 30)) for u in range(int(30 * k) + 1)]
    linha(cv, [(x0, 560), (x0, 1080), (x1 + 40, 1080)], "#5E7F96", 8, a); linha(cv, pts if len(pts) > 1 else pts * 2, VERDE, 18, a); cv.drawCircle(*pts[-1], 22, paint(VERDE, int(255 * a)))
    chip(cv, "DOR", 270, 540, a, 42); chip(cv, "COM O TEMPO", 720, 1150, a * prog(t, T["tempo"] - .1, T["tempo"] + .2), 42); chip(cv, "AJUSTAR AS TAREFAS", 640, 720, a * prog(t, T["tarefas"] - .3, T["tarefas"]), 46)


def i_fraca(cv, a, t=0):
    linha(cv, [(-80, -66), (-14, -40)], PELE, 46, a); linha(cv, [(-14, -40), (24, -8)], PELE, 34, a); cv.save(); cv.translate(30, 52); cv.rotate(28); cv.scale(.55, .55); xicara(cv, 0, 0, a); cv.restore()


def fim(cv, t, T, a):
    sinais(cv, t, T, a, [("forca", i_fraca, "PERDEU FORÇA"), ("formigou", i_formiga, "FORMIGOU"), ("inchou", i_quente, "INCHOU, ESQUENTOU")], "AVALIAÇÃO", "avaliacao")


render = montar(ANCORAS, DESTAQUE, [(None, capa), ("camera", lento), ("repetir", repete), ("melhorar", melhora), ("forca", fim)], "camera", "CÂMERA LENTA",
                [("camera", "whoosh", .4), ("puxam", "pop", .35), ("ponto", "ping", .4), ("doi", "thump", .35), ("tempo", "shimmer", .35), ("forca", "pop", .35), ("formigou", "pop", .35), ("inchou", "pop", .35)], ("camera", "repetir"))
