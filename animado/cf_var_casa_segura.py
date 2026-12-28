# -*- coding: utf-8 -*-
"""CHAMA O VAR - "CASA DOS SEUS PAIS: / PODE OU NÃO PODE?". Cinco lances rápidos: tapete, banheiro, madrugada, chinelo e
exercício. Depois do veredito o próprio cenário se corrige (o tapete sai, a barra aparece, a luz acende, o calçado troca)."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CX, EM_PE, SENTADO, VERDE, anc, boneco, chao, chip, e_inout, e_out, forma, lances, lerp, linha, mistura, montar, paint, passo, prog, rrect, seta, skia)

ANCORAS = anc("tapete", "anul1=anulado/1", "banheiro", "anul2=anulado/2", "vaso", "madrugada", "anul3=anulado/3", "luz", "chinelo", "anul4=anulado/4", "firme", "exercicio=exercício", "forca=força", "validado", "orientacao=orientação")
DESTAQUE = {"var", "tapete", "solto", "barra", "escuro", "luz", "chinelo", "firme", "força", "equilíbrio", "validado", "orientação"}
VO = dict(roupa="#8A7BA8", cabelo="#C9CED3", coque=True); AV = dict(roupa="#7C9A78", cabelo="#D5DADF")


def tapete(cv, t, T, a, k):
    chao(cv, 1070, a); cv.drawRRect(rrect(690, 520, 880, 1064, 8), paint("#8A5A44", int(255 * a))); cv.drawCircle(720, 800, 12, paint(AMBAR, int(255 * a))); d = lerp(0, 700, e_inout(prog(t, T["anul1"] + .5, T["anul1"] + 1.2)))
    linha(cv, [(430 + d, 1056), (640 + d, 1056)], "#D9744F", 18, a); linha(cv, [(430 + d, 1056), (396 + d, 1030), (418 + d, 1016)], "#D9744F", 18, a)
    boneco(cv, 320, 806, mistura(passo(t, 4.5, .7), dict(EM_PE, tr=6), k), a, 1.22, **VO)


def banheiro(cv, t, T, a, k):
    for i in range(1, 6):
        linha(cv, [(70, 372 + i * 118), (1010, 372 + i * 118)], "#24526B", 3, a); linha(cv, [(70 + i * 157, 372), (70 + i * 157, 1080)], "#24526B", 3, a)
    chao(cv, 1070, a); cv.drawRRect(rrect(170, 520, 470, 1064, 10), paint("#BDE6F5", int(70 * a))); cv.drawRRect(rrect(170, 520, 470, 1064, 10), paint("#BDE6F5", int(255 * a), "stroke", 7)); linha(cv, [(250, 520), (250, 590), (290, 590)], "#A9BCCF", 12, a)
    for i in range(5):
        y = 620 + (t * 260 + i * 90) % 420; linha(cv, [(262 + i * 14, y), (258 + i * 14, y + 26)], "#6FD3F2", 4, a * .8)
    cv.drawRRect(rrect(690, 740, 860, 880, 16), paint("#EAF2F8", int(255 * a))); forma(cv, [(660, 890), (850, 890), (840, 970), (790, 1060), (720, 1060), (680, 970)], "#EAF2F8", a); cv.drawRRect(rrect(648, 878, 862, 906, 14), paint("#FFFFFF", int(255 * a)))
    for i, pts in enumerate(([(390, 720), (390, 940)], [(590, 860), (590, 700), (650, 700)])):
        q = e_out(prog(t, T["anul2"] + .35 if i == 0 else T["vaso"] - .3, T["anul2"] + .75 if i == 0 else T["vaso"] + .1)); linha(cv, pts, VERDE, 24, a * q)


def noite(cv, t, T, a, k):
    l = e_inout(prog(t, T["luz"] - .3, T["luz"] + .2)); chao(cv, 1070, a); cv.drawRRect(rrect(110, 900, 440, 990, 20), paint("#5B8DB0", int(255 * a))); cv.drawRRect(rrect(94, 780, 134, 1064, 12), paint("#8A5A44", int(255 * a))); cv.drawRRect(rrect(110, 980, 440, 1040, 12), paint("#8A5A44", int(255 * a)))
    cv.drawRRect(rrect(150, 860, 260, 910, 24), paint("#EAF2F8", int(255 * a))); cv.drawRRect(rrect(760, 470, 920, 640, 10), paint("#0B1824", int(255 * a))); cv.drawCircle(860, 540, 26, paint("#FFF3C4", int(255 * a)))
    boneco(cv, 570, 806, passo(t, 3.5, .5), a, 1.22, **AV); cv.drawRect(skia.Rect(70, 372, 1010, 1210), paint("#040A12", int(165 * a * (1 - l))))
    for x in (520, 700, 880):
        cv.drawCircle(x, 1030, 90, paint("#FFE08A", int(120 * a * l), blur=36)); cv.drawRRect(rrect(x - 24, 1012, x + 24, 1036, 8), paint("#FFE08A" if l > .3 else "#22384A", int(255 * a)))


def calcado(cv, t, T, a, k):
    q = e_inout(prog(t, T["firme"] - .3, T["firme"] + .2)); chao(cv, 1030, a); b = 34 * abs(math.sin(t * 4)) * (1 - q)
    linha(cv, [(330, 480), (340, 820 - b)], "#3C5A72", 150, a); linha(cv, [(340, 800 - b), (344, 880 - b)], "#E3C4A4", 112, a); forma(cv, [(280, 840 - b), (420, 860 - b), (560, 920 - b * .5), (740, 950), (780, 984), (740, 1000), (300, 990 - b), (270, 920 - b)], "#E3C4A4", a)
    cv.drawRRect(rrect(262, 994, 800, 1022, 14), paint("#5E7F96", int(255 * a * (1 - q)))); p = skia.Path(); p.moveTo(560, 1000); p.quadTo(610, 880, 730, 1000); cv.drawPath(p, paint("#5E7F96", int(255 * a * (1 - q)), "stroke", 30))
    if q > 0:
        forma(cv, [(256, 800), (420, 810), (470, 872), (600, 912), (770, 940), (816, 996), (270, 1000), (244, 920)], "#4FA0A8", a * q); linha(cv, [(262, 1010), (806, 1010)], "#F4F8FB", 28, a * q)
        for i in range(3):
            linha(cv, [(470 + i * 56, 868 + i * 18), (440 + i * 56, 910 + i * 16)], "#F4F8FB", 10, a * q)
        seta(cv, 130, 900, 226, 900, 1, a * q, VERDE)


def exerc(cv, t, T, a, k):
    chao(cv, 1070, a); u = .5 - .5 * math.cos(t * 2.4); cv.drawRRect(rrect(190, 930, 390, 964, 10), paint("#A46C52", int(255 * a)))
    for x in (204, 366):
        linha(cv, [(x, 960), (x, 1064)], "#8A5A44", 18, a)
    linha(cv, [(204, 940), (190, 720)], "#8A5A44", 18, a); s = dict(SENTADO, tr=18, b1=(70, 86), b2=(74, 90)); e = dict(EM_PE, b1=(70, 86), b2=(74, 90)); boneco(cv, lerp(300, 380, u), lerp(900, 812, u), mistura(s, e, u), a, 1.2, **VO)
    j = boneco(cv, 740, 812, dict(EM_PE, tr=0, b1=(-80, -84), b2=(80, 84), p1=(-4, -4, 88), p2=(30, lerp(-30, -44, u), 60)), a, 1.2, **AV); chip(cv, "FORÇA", 430, 440, a * k, 38, borda=VERDE); chip(cv, "EQUILÍBRIO", 760, 440, a * k, 38, borda=VERDE)


render = montar(ANCORAS, DESTAQUE, lances([(None, "anul1", "ANULADO", tapete), ("banheiro", "anul2", "ANULADO", banheiro), ("madrugada", "anul3", "ANULADO", noite), ("chinelo", "anul4", "ANULADO", calcado), ("exercicio", "validado", "VALIDADO", exerc)]),
                "anul1", "CHAMA O VAR", [(x, "thump", .45) for x in ("anul1", "anul2", "anul3", "anul4")] + [(x, "whoosh", .3) for x in ("banheiro", "madrugada", "chinelo", "exercicio")] + [("luz", "click", .4), ("firme", "pop", .35), ("validado", "ding", .5)])
