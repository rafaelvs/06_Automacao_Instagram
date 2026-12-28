# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "PRP NO JOELHO: / O QUE ELE NÃO FAZ?". Só adulto com artrose de joelho, só complemento (CFM). O tubo com o
próprio sangue; a injeção na articulação; estudos que não concordam; o que não faz (refazer cartilagem, substituir o
exercício); pode doer e pode não funcionar. Nada de cartilagem crescendo, brilho milagroso ou antes e depois."""
import math

from .cf_infiltracao_corticoide import seringa
from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CIANO, CX, F_BLACK, VERDE, anc, boneco, cartao, chip, e_inout, e_out, i_dor, joelho, lerp, linha, montar, paint, passo, prog, rrect, silhueta_joelho, skia, texto, xis, visto)

ANCORAS = anc("faz", "sangue", "plaquetas", "injetada", "adulto", "cfm", "complemento", "estudos", "alivio=alívio", "outros", "prova", "refaca=refaça", "substitui", "doer", "funcionar")
DESTAQUE = {"prp", "sangue", "plaquetas", "adulto", "cfm", "complemento", "alívio", "pouca", "nenhuma", "não", "cartilagem", "exercício", "doer"}


def tubo(cv, x, y, a, sep, t, luz=0.0):
    r = rrect(x - 74, y - 250, x + 74, y + 250, 70); cv.save(); cv.clipRRect(r, True); cv.drawRect(skia.Rect(x - 80, y - 180, x + 80, y + 260), paint("#B23A3A", int(255 * a)))
    cv.drawRect(skia.Rect(x - 80, y - 180, x + 80, y + 40), paint("#F2D58A", int(255 * a * sep))); cv.drawRect(skia.Rect(x - 80, y + 8, x + 80, y + 48), paint("#FFF3D6", int(255 * a * sep)))
    for i in range(26):
        px, py = x - 60 + (i * 47) % 122, lerp(y - 160 + (i * 83) % 380, y - 40 + (i * i * 17 + i * 5) % 78, sep); cv.drawCircle(px, py + 5 * math.sin(t * 3 + i), 7, paint("#8A5A00", int(255 * a * (.35 + .65 * luz))))
    cv.restore(); cv.drawRRect(r, paint("#DCEBF3", int(255 * a), "stroke", 8)); cv.drawRRect(rrect(x - 88, y - 290, x + 88, y - 226, 16), paint("#6E90A8", int(255 * a)))


def capa(cv, t, T, a):
    silhueta_joelho(cv, 400, 800, 1.25, a, .1); joelho(cv, 400, 800, .98, a, 0, 330); seringa(cv, 545, 780, -24, a, 0, "#F2D58A")


def sangue(cv, t, T, a):
    s = e_inout(prog(t, T["sangue"] + .2, T["plaquetas"] + .1)); k = prog(t, T["injetada"] - .3, T["injetada"] + .1); tubo(cv, lerp(CX, 250, e_inout(k)), 800, a, s, t, prog(t, T["plaquetas"] - .2, T["plaquetas"] + .1)); q = 1 - k
    chip(cv, "SEU PRÓPRIO SANGUE", CX, 460, a * prog(t, T["sangue"] - .1, T["sangue"] + .2) * q, 48); chip(cv, "MAIS PLAQUETAS", 820, 800, a * prog(t, T["plaquetas"] - .1, T["plaquetas"] + .2) * q, 40, lmax=350)
    if k > 0:
        joelho(cv, 580, 800, .95, a * k, 0, 320); seringa(cv, 696, 776, -52, a * k, e_inout(prog(t, T["injetada"], T["injetada"] + 1)), "#F2D58A")


def cfm(cv, t, T, a):
    joelho(cv, 300, 780, 1.05, a, 0, 290); q = prog(t, T["adulto"] - .1, T["adulto"] + .2); chip(cv, "ADULTO COM ARTROSE", 300, 1180, a * q, 38, lmax=420); k = e_out(prog(t, T["cfm"] - .2, T["cfm"] + .2)); cv.drawRRect(rrect(560, 560, 980, 920, 26), paint("#F4F1EA", int(255 * a * k)))
    texto(cv, "CFM", 770, 690, F_BLACK, 100, "#23465C", int(255 * a * k))
    for i, w in enumerate((320, 260)):
        cv.drawRRect(rrect(610, 740 + i * 40, 610 + w, 756 + i * 40, 7), paint("#B9C2CB", int(255 * a * k)))
    chip(cv, "COMO COMPLEMENTO", 770, 1010, a * prog(t, T["complemento"] - .2, T["complemento"] + .1), 40, borda=VERDE, lmax=430); visto(cv, 940, 570, 44, a * prog(t, T["complemento"] - .1, T["complemento"] + .2))


def estudos(cv, t, T, a):
    for ch, x, s, c, n in (("estudos", 300, "ALÍVIO POR MESES", VERDE, .62), ("outros", 780, "POUCA OU NENHUMA", CIANO, .14)):
        k = e_out(prog(t, T[ch] - .3, T[ch] + .1))
        if k <= 0:
            continue
        for i in (2, 1, 0):
            cv.save(); cv.translate(x + i * 16 - 16, 760 - i * 16); cv.drawRRect(rrect(-170, -230, 170, 230, 18), paint(("#F4F1EA", "#DAD5C8", "#BDB8AA")[i], int(255 * a * k))); cv.restore()
        x -= 16; y = 760; linha(cv, [(x - 120, y - 180), (x + 110, y - 180)], "#23465C", 18, a * k); linha(cv, [(x - 120, y - 140), (x + 60, y - 140)], "#B9C2CB", 12, a * k); linha(cv, [(x - 120, y + 170), (x + 120, y + 170)], "#5E7F96", 6, a * k)
        cv.drawRRect(rrect(x - 90, y + 80, x - 20, y + 166, 8), paint("#A9BCCF", int(255 * a * k))); v = T["alivio"] if ch == "estudos" else T[ch]; h = 86 + 230 * n * e_inout(prog(t, v - .3, v + .4)); cv.drawRRect(rrect(x + 20, y + 166 - h, x + 90, y + 166, 8), paint(c, int(255 * a * k)))
        chip(cv, s, x + 16, 1080, a * prog(t, v - .3, v), 38, borda=c, lmax=430)


def naofaz(cv, t, T, a):
    for ch, x, s in (("refaca", 290, "NÃO REFAZ CARTILAGEM"), ("substitui", 790, "NÃO SUBSTITUI EXERCÍCIO")):
        k = e_out(prog(t, T[ch] - .3, T[ch] + .1))
        if k <= 0:
            continue
        cartao(cv, x, 800, 460, 660, k, a)
        if ch == "refaca":
            joelho(cv, 0, -40, .82, a * k, 0, 260)
        else:
            boneco(cv, 0, -20, passo(t, 5.5), a * k, 1.05, roupa="#4FA0A8")
        xis(cv, 176, -270, 46, a * prog(t, T[ch], T[ch] + .25)); chip(cv, s, 0, 290, a * k, 33, lmax=370); cv.restore()


def pode(cv, t, T, a):
    for ch, x, s in (("doer", 290, "PODE DOER DEPOIS"), ("funcionar", 790, "PODE NÃO FUNCIONAR")):
        k = e_out(prog(t, T[ch] - .3, T[ch] + .1))
        if k > 0:
            cartao(cv, x, 800, 460, 520, k, a); cv.save(); cv.translate(0, -50); cv.scale(1.5, 1.5)
            if ch == "doer":
                i_dor(cv, a * k)
            else:
                [linha(cv, [(-62, d), (62, d)], CIANO, 20, a * k) for d in (-24, 24)]
            cv.restore(); chip(cv, s, 0, 214, a * k, 36, lmax=370); cv.restore()


render = montar(ANCORAS, DESTAQUE, [(None, capa), ("sangue", sangue), ("adulto", cfm), ("estudos", estudos), ("prova", naofaz), ("doer", pode)], "sangue", "COMO FUNCIONA",
                [("sangue", "whoosh", .3), ("plaquetas", "pop", .35), ("injetada", "click", .35), ("cfm", "pop", .4), ("complemento", "ding", .35), ("alivio", "pop", .35), ("outros", "pop", .35), ("refaca", "thump", .4), ("substitui", "thump", .4), ("doer", "pop", .35), ("funcionar", "pop", .35)])
