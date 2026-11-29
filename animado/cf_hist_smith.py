# -*- coding: utf-8 -*-
"""HISTÓRIA NO OSSO — Joseph Smith menino e o cirurgião Nathan Smith ("UM MENINO DE 7 ANOS / E UMA PERNA
EM RISCO"). Fonte: LeRoy S. Wirthlin, BYU Studies (1977 e 1981).

Regras da cena:
  * Nenhum retrato: o menino é uma silhueta genérica de criança, sem rosto; o médico e o adulto são as
    silhuetas da série (cf_hist_byron / cf_hist_mauri). Nenhum símbolo religioso específico: a igreja é um
    prédio genérico com torre, só para ilustrar a palavra.
  * Nada de sangue nem de corte: a cirurgia é SUGERIDA. Dentro de uma lupa, o osso desenhado (o mesmo de
    cf_hist_mauri) tem pedaços escuros que SAEM e somem; depois a perna aparece inteira.
  * "PERNA EM RISCO" na tela no lugar da amputação (só a fala diz "amputar"; nada é desenhado).
  * Passado × presente por rótulo: NO PASSADO / 1813 / NOME DE HOJE / HOJE.
  * HOJE: antibiótico (cápsula) e, quando precisa, cirurgia (cruz). O alerta final: febre + dor no osso, ou
    a criança que não apoia a perna = pronto-socorro.
    Fonte na tela no cartão final, depois que o aviãozinho passa.
"""
import math

import skia

from . import cf_hist_mauri as mauri
from .cf_alongamento import (CX, F_BLACK, OSSO_C, OSSO_L, OURO, clamp, e_back, e_inout, e_out, fundo, lerp, paint, prog,
                             sombra_osso, texto)
from .cf_comum import capa, carimbo, fazer_render, interface
from .cf_hist_byron import COURO, COURO_E, PAPEL, PAPEL_B, SILH, SILH_L, caixa, caminho, janela, linha, pessoa, rr
from .cf_osteomielite import raio, termometro
from .cf_pe_torto import CORAL, chip

ANCORAS = {k: (p, n, False) for k, p, n in (
    ("menino", "menino", 1), ("sete", "sete", 1), ("perna1", "perna", 1), ("medicos", "médicos", 1),
    ("amputar", "amputar", 1), ("mil1", "mil", 1), ("tifoide", "tifoide", 1), ("infeccao", "infecção", 1),
    ("osso1", "osso", 1), ("hoje1", "hoje", 1), ("osteo", "osteomielite", 1), ("cirurgiao", "cirurgião", 1),
    ("nathan", "nathan", 1), ("tirou", "tirou", 1), ("pedacos", "pedaços", 1), ("doente", "doente", 1),
    ("sem", "sem", 1), ("anestesia", "anestesia", 1), ("perna2", "perna", 2), ("salva", "salva", 1),
    ("mancou", "mancou", 1), ("vida", "vida", 1), ("menino2", "menino", 2), ("joseph", "joseph", 1),
    ("fundaria", "fundaria", 1), ("igreja", "igreja", 1), ("mormon", "mórmon", 1), ("hoje2", "hoje", 2),
    ("antibiotico", "antibiótico", 1), ("precisa", "precisa", 1), ("cirurgia", "cirurgia", 1),
    ("crianca", "criança", 1), ("febre2", "febre", 2), ("dor", "dor", 1), ("osso3", "osso", 3),
    ("apoia", "apoia", 1), ("perna3", "perna", 3), ("pronto", "pronto-socorro", 1), ("manda", "manda", 1))}
DESTAQUE = {"menino", "sete", "perna", "amputar", "tifoide", "infecção", "osso", "osteomielite", "nathan",
            "smith", "pedaços", "doente", "anestesia", "salva", "mancou", "joseph", "mórmon", "antibiótico",
            "cirurgia", "febre", "dor", "apoia", "pronto-socorro"}

VERDE = "#8FD3A5"
VERDE_SAUDE = "#2E9E5B"                                  # ícone de saúde: cruz branca sobre verde (nunca cruz em vermelho)
INFEC = "#E5565E"
FRAG_COR, FRAG_B = "#5B4636", "#3A2C21"
# pedaços de osso doente (mundo de cf_hist_mauri: osso em CX, foco em YF): (dx, dy, r, fase, direção)
FRAGS = ((-30, -40, 17, .3, -1), (24, -18, 15, 1.7, 1), (-14, 14, 18, 2.9, -1), (28, 40, 13, 4.1, 1),
         (-32, 56, 12, 5.0, -1), (6, -66, 12, .9, 1))


# ------------------------------------------------------------------ a criança (silhueta genérica, sem rosto)
def membro(cv, x0, y0, x1, y1, w, cor, a=255):
    p = paint(cor, a, "stroke", w); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawLine(x0, y0, x1, y1, p)


def crianca(cv, x, y, s=1.0, pe_e=(0, 0), pe_d=(0, 0), rot=0.0, a=1.0, muleta=0.0):
    """y = chão. pe_e / pe_d = deslocamento (dx, dy) do pé esquerdo / direito DA TELA (o direito da tela é a
    perna esquerda dele, a doente). muleta 0–1 = muleta do lado esquerdo da tela."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save(); cv.translate(x, y); cv.scale(s, s); cv.rotate(rot)
    if muleta > 0:
        for dx in (-8, 8):                                # muleta axilar: duas hastes que se juntam embaixo
            membro(cv, -96 + dx * 1.6, -330, -110, -40, 11, "#C9A26B", int(255 * muleta))
        membro(cv, -110, -40, -112, 0, 13, "#C9A26B", int(255 * muleta))
        membro(cv, -104, -210, -86, -210, 10, "#C9A26B", int(255 * muleta))   # manopla
        membro(cv, -132, -336, -60, -330, 20, "#C9A26B", int(255 * muleta))   # apoio da axila
    for cor, d in ((SILH_L, 10), (SILH, 0)):
        for sx, (dx, dy) in ((-1, pe_e), (1, pe_d)):
            jx, jy = sx * 30 + dx * .5, -105 + dy * .55          # joelho acompanha o pé
            membro(cv, sx * 30, -200, jx, jy, 48 + d, cor)
            membro(cv, jx, jy, sx * 36 + dx, -14 + dy, 44 + d, cor)
            membro(cv, sx * 36 + dx, -14 + dy, sx * 58 + dx, -10 + dy, 30 + d, cor)
        for sx in (-1, 1):
            membro(cv, sx * 54, -350, sx * 88, -228, 30 + d, cor)
        cv.drawRRect(rr(-64 - d / 2, -384 - d / 2, 64 + d / 2, -186 + d / 2, 40), paint(cor))
        cv.drawCircle(0, -462, 66 + d / 2, paint(cor))
    cv.restore(); cv.restore()


def anel_perna(cv, x, y, s, cor, a, t, pulsa=True):
    """Anel na canela da perna doente (direita da tela), em coordenadas da criança."""
    if a <= 0:
        return
    p = 1 + (.05 * math.sin(t * 6) if pulsa else 0)
    r = skia.Rect(x + (36 - 62 * p) * s, y + (-150 - 70 * p) * s, x + (36 + 62 * p) * s, y + (-20 + 50 * p) * s)
    cv.drawOval(r, paint(cor, int(130 * a), "stroke", 16, blur=10)); cv.drawOval(r, paint(cor, int(255 * a), "stroke", 6))


def cruz(cv, x, y, lado, a):
    """Ícone de saúde próprio: cruz branca sobre verde. A cruz de cf_osteomielite (vermelha) lembra o emblema
    protegido pela Convenção de Genebra; aquela cena já está publicada e não se mexe."""
    q = skia.RRect.MakeRectXY(skia.Rect(x - lado / 2, y - lado / 2, x + lado / 2, y + lado / 2), lado * .22, lado * .22)
    cv.drawRRect(q, paint(VERDE_SAUDE, int(255 * a)))
    cv.drawRRect(q, paint("#FFFFFF", int(200 * a), "stroke", 4))
    b = lado * 0.13; L = lado * 0.33
    cv.drawRect(skia.Rect(x - b, y - L, x + b, y + L), paint("#FFFFFF", int(255 * a)))
    cv.drawRect(skia.Rect(x - L, y - b, x + L, y + b), paint("#FFFFFF", int(255 * a)))


# ------------------------------------------------------------------ osso na lupa (desenho, nunca exame)
def osso(cv, t, infec):
    """O osso inteiro de cf_hist_mauri (sem foco nem emenda) com o mesmo calor de infecção, sem ferida."""
    O, YF = mauri.OSSO, mauri.YF
    cv.drawPath(O, paint("#000000", 70, blur=14)); cv.drawPath(O, paint(OSSO_C, shader=sombra_osso()))
    cv.drawPath(O, paint(OSSO_L, 150, "stroke", 2.5))
    if infec <= 0:
        return
    p = .75 + .25 * math.sin(t * 5)
    cv.save(); cv.clipPath(O, skia.ClipOp.kIntersect, True)
    cv.drawOval(skia.Rect(CX - 150, YF - 105, CX + 150, YF + 105), paint(INFEC, int(190 * infec * p), blur=32))
    cv.restore()
    cv.drawOval(skia.Rect(CX - 150, YF - 90, CX + 150, YF + 90), paint(INFEC, int(255 * infec * p), "stroke", 6))
    for i in range(9):
        g = i * 2.4 + .5 * math.sin(t * 1.5 + i)
        d = 34 + (i * 37) % 60
        cv.drawCircle(CX + d * math.cos(g), YF + d * .62 * math.sin(g), 8, paint("#8E2433", int(255 * infec)))


def frag_path(x, y, r, ph, n=22):
    p = skia.Path()
    for k in range(n):
        th = 2 * math.pi * k / n
        q = r * (1 + .22 * math.sin(3 * th + ph) + .12 * math.sin(5 * th + 2 * ph))
        (p.moveTo if k == 0 else p.lineTo)(x + q * math.cos(th), y + q * math.sin(th) * 1.2)
    p.close()
    return p


def lupa(cv, t, cx, cy, r, s, a, infec=0.0, frag=0.0, sai=0.0):
    """Círculo com o osso por dentro. frag = pedaços escuros visíveis; sai 0–1 = pedaços saindo e sumindo."""
    if a <= 0 or r < 2:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save(); cv.clipPath(skia.Path().addCircle(cx, cy, r), skia.ClipOp.kIntersect, True)
    cv.drawCircle(cx, cy, r, paint("#0D2233"))
    mauri.no_mundo(cv, cx, cy, s)
    osso(cv, t, infec)
    if frag > 0:
        for i, (dx, dy, rf, ph, d) in enumerate(FRAGS):
            u = e_inout(clamp(sai * 1.6 - i * .12))
            fx = CX + dx + d * 330 * u; fy = mauri.YF + dy - 260 * u
            al = frag * (1 - u)
            if al <= 0:
                continue
            pth = frag_path(fx, fy, rf, ph)
            cv.drawPath(pth, paint(FRAG_COR, int(240 * al))); cv.drawPath(pth, paint(FRAG_B, int(220 * al), "stroke", 3))
    cv.restore()
    cv.drawCircle(cx, cy, r, paint(OURO, 255, "stroke", 8))
    cv.restore()


# ------------------------------------------------------------------ 1) o menino e os médicos
CHAO = 1090


def chao(cv):
    linha(cv, 90, CHAO - 6, 990, CHAO - 6, SILH_L, 5, 120)


def cena_menino(cv, t, T):
    a = 1 - prog(t, T["mil1"] - .35, T["mil1"] - .1)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    chao(cv)
    d = 80 * (1 - e_out(prog(t, T["medicos"] - .15, T["medicos"] + .4)))
    b = prog(t, T["medicos"] - .15, T["medicos"] + .2)
    if b > 0:
        cv.saveLayerAlpha(None, int(255 * b))
        for sx in (-1, 1):
            mauri.medico(cv, 540 + sx * (330 + d), CHAO, .92)
        cv.restore()
    crianca(cv, 540, CHAO, 1.0)
    anel_perna(cv, 540, CHAO, 1.0, CORAL, prog(t, T["perna1"] - .05, T["perna1"] + .25), t)
    cv.restore()
    chip(cv, "MENINO DE 7 ANOS", 540, 1180, PAPEL, janela(t, T["sete"] - .1, T["medicos"] - .25), 46)
    chip(cv, "MÉDICOS DA ÉPOCA", 540, 1180, "#FFFFFF", janela(t, T["medicos"] - .1, T["amputar"] - .2), 44, SILH_L)
    chip(cv, "PERNA EM RISCO", 540, 1180, CORAL, janela(t, T["amputar"] - .1, T["mil1"] - .35), 52,
         esc=lerp(1.25, 1, e_out(prog(t, T["amputar"] - .1, T["amputar"] + .2))))


# ------------------------------------------------------------------ 2) a febre, a infecção no osso
def cama(cv, t, T):
    """Cama antiga, menino deitado sob a coberta (só a cabeça, sem rosto), pés para a direita."""
    caixa(cv, rr(120, 700, 170, 1080, 10), COURO, COURO_E, 5)            # cabeceira
    caixa(cv, rr(900, 860, 940, 1080, 10), COURO, COURO_E, 5)            # pé da cama
    caixa(cv, rr(150, 920, 920, 990, 12), COURO, COURO_E, 5)             # estrado
    caixa(cv, rr(180, 845, 330, 915, 30), "#F4EEE2", PAPEL_B, 4)          # travesseiro
    cv.drawCircle(262, 838, 56, paint(SILH_L)); cv.drawCircle(262, 838, 50, paint(SILH))
    coberta = caminho([(300, 930), ((300, 850), (380, 820), (460, 830)), ((620, 850), (760, 850), (800, 820)),
                       ((840, 790), (880, 820), (880, 930))])
    cv.drawPath(coberta, paint("#000000", 70, blur=12)); forma_coberta(cv, coberta)


def forma_coberta(cv, p):
    cv.drawPath(p, paint(PAPEL)); cv.drawPath(p, paint(PAPEL_B, 255, "stroke", 5))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    for i in range(9):
        linha(cv, 320 + 70 * i, 800, 290 + 70 * i, 940, PAPEL_B, 5, 150)
    cv.restore()


def cena_febre(cv, t, T):
    a = janela(t, T["mil1"] - .2, T["hoje1"] - .3)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cama(cv, t, T)
    f = e_out(prog(t, T["tifoide"] - .2, T["tifoide"] + .6))
    termometro(cv, 262, 690, .2 + .8 * f, prog(t, T["tifoide"] - .3, T["tifoide"]), esc=2.0)
    for i in range(3):                                   # ondas de calor sobre a cabeça
        k = ((t * .9) + i / 3) % 1
        cv.drawArc(skia.Rect(262 - 90 - 40 * k, 838 - 90 - 40 * k, 262 + 90 + 40 * k, 838 + 90 + 40 * k), 200, 140,
                   False, paint(CORAL, int(170 * f * (1 - k)), "stroke", 5))
    cv.restore()
    b = e_back(prog(t, T["infeccao"] - .2, T["infeccao"] + .25))
    if b > .02:
        g = janela(t, T["infeccao"] - .2, T["hoje1"] - .3)
        linha(cv, 760, 830, 720, 700, OURO, 5, int(200 * g))
        cv.saveLayerAlpha(None, int(255 * a))
        lupa(cv, t, 700, 560, 200 * b, .55 * b, 1, infec=prog(t, T["infeccao"], T["osso1"] + .3))
        cv.restore()
    chip(cv, "FEBRE TIFOIDE", 540, 1180, CORAL, janela(t, T["tifoide"] - .15, T["osso1"] - .2), 52)
    chip(cv, "INFECÇÃO NO OSSO", 540, 1180, CORAL, janela(t, T["osso1"] - .1, T["hoje1"] - .3), 50)


# ------------------------------------------------------------------ 3) o nome de hoje
def cena_osteo(cv, t, T):
    a = janela(t, T["hoje1"] - .2, T["cirurgiao"] - .3)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save(); mauri.no_mundo(cv, 540, 720, .70); osso(cv, t, 1); cv.restore()
    cv.restore()
    q = janela(t, T["osteo"] - .1, T["cirurgiao"] - .3)
    chip(cv, "OSTEOMIELITE", 540, 1185, OURO, q, 66, glow=.6,
         esc=lerp(1.35, 1, e_out(prog(t, T["osteo"] - .1, T["osteo"] + .2))))


# ------------------------------------------------------------------ 4) Nathan Smith: os pedaços saem
def cena_cirurgia(cv, t, T):
    a = janela(t, T["cirurgiao"] - .2, T["perna2"] - .3)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    chao(cv)
    e = 60 * (1 - e_out(prog(t, T["cirurgiao"] - .2, T["cirurgiao"] + .35)))
    mauri.medico(cv, 230 - e, CHAO, 1.0)
    sai = prog(t, T["tirou"] - .05, T["doente"] + .4)
    infec = lerp(1, .0, e_inout(prog(t, T["pedacos"], T["anestesia"] + .2)))
    lupa(cv, t, 690, 720, 280, .78, 1, infec=infec, frag=1, sai=sai)
    cv.restore()
    chip(cv, "NATHAN SMITH", 250, 1180, OURO, janela(t, T["nathan"] - .1, T["sem"] - .3), 46)
    chip(cv, "OSSO DOENTE", 690, 400, CORAL, janela(t, T["pedacos"] - .1, T["sem"] - .2), 44)
    if a > 0 and t >= T["sem"] - .05:
        carimbo(cv, "SEM ANESTESIA", 540, 1190, -4, T["sem"] - .05, t, dur=T["perna2"] - T["sem"] - .2, tam=58)


# ------------------------------------------------------------------ 5) a perna salva; o mancar
def cena_salva(cv, t, T):
    a = janela(t, T["perna2"] + .05, T["menino2"] - .3)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    chao(cv)
    w = prog(t, T["mancou"] - .2, T["menino2"] - .2)
    x = lerp(540, 300, e_inout(prog(t, T["perna2"], T["mancou"] - .2))) + 420 * w
    if w > 0:                                             # passo desigual: a perna direita da tela pisa curto
        ph = (t - T["mancou"]) * 7.5
        bob = -12 * max(0.0, math.sin(ph)) ** 2
        sw = 26 * math.sin(ph)
        crianca(cv, x, CHAO + bob, 1.0, pe_e=(-sw, min(0, -18 * math.sin(ph))), pe_d=(sw * .5, min(0, 18 * math.sin(ph))),
                rot=2.5 * math.sin(ph), muleta=prog(t, T["mancou"] - .2, T["mancou"] + .1))
    else:
        crianca(cv, x, CHAO, 1.0)
        anel_perna(cv, x, CHAO, 1.0, VERDE, janela(t, T["salva"] - .1, T["mancou"] - .3), t, pulsa=False)
    cv.restore()
    chip(cv, "PERNA SALVA", 540, 1180, VERDE, janela(t, T["salva"] - .1, T["mancou"] - .25), 54,
         esc=lerp(1.25, 1, e_out(prog(t, T["salva"] - .1, T["salva"] + .2))))
    chip(cv, "MANCOU", 540, 1180, PAPEL, janela(t, T["mancou"] - .05, T["menino2"] - .3), 52)


# ------------------------------------------------------------------ 6) o menino era Joseph Smith
def igreja(cv, x, y, s, a):
    """Prédio genérico de época, com torre: sem símbolo religioso específico."""
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    caixa(cv, rr(-150, -230, 150, 0, 6), "#E9E2D2", PAPEL_B, 5)
    cv.drawPath(caminho([(-170, -226), (0, -330), (170, -226)]), paint("#B9A88A"))
    caixa(cv, rr(-44, -430, 44, -300, 4), "#E9E2D2", PAPEL_B, 5)
    cv.drawPath(caminho([(-54, -426), (0, -540), (54, -426)]), paint("#B9A88A"))
    cv.drawRRect(rr(-34, -110, 34, 0, 30), paint(COURO_E))
    for dx in (-100, 100):
        cv.drawRRect(rr(dx - 26, -180, dx + 26, -96, 22), paint("#6E8FAE"))
    cv.restore(); cv.restore()


def cena_joseph(cv, t, T):
    a = janela(t, T["menino2"] - .2, T["hoje2"] - .3)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    chao(cv)
    g = e_inout(prog(t, T["menino2"] + .2, T["joseph"] + .1))
    x = lerp(540, 330, e_inout(prog(t, T["fundaria"] - .2, T["igreja"])))
    crianca(cv, x, CHAO, 1.0, a=1 - g)
    if g > 0:
        cv.saveLayerAlpha(None, int(255 * g)); pessoa(cv, x, CHAO, lerp(.9, 1.15, g)); cv.restore()
    igreja(cv, 790, CHAO - 4, .95, e_out(prog(t, T["igreja"] - .2, T["igreja"] + .25)))
    cv.restore()
    chip(cv, "JOSEPH SMITH", 540, 1180, OURO, janela(t, T["joseph"] - .1, T["hoje2"] - .3), 56,
         esc=lerp(.8, 1, e_back(prog(t, T["joseph"] - .1, T["joseph"] + .3))))
    chip(cv, "IGREJA MÓRMON", 790, 470, "#FFFFFF", janela(t, T["igreja"] - .05, T["hoje2"] - .3), 42, PAPEL_B)


# ------------------------------------------------------------------ 7) HOJE: antibiótico e, quando precisa, cirurgia
def capsula(cv, x, y, s, a, rot=-30):
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.rotate(rot); cv.scale(s, s)
    cv.drawRRect(rr(-130, -54, 130, 54, 54), paint("#000000", int(80 * a), blur=12))
    cv.save(); cv.clipRect(skia.Rect(-140, -60, 0, 60)); cv.drawRRect(rr(-130, -54, 130, 54, 54), paint(OURO, int(255 * a))); cv.restore()
    cv.save(); cv.clipRect(skia.Rect(0, -60, 140, 60)); cv.drawRRect(rr(-130, -54, 130, 54, 54), paint("#F4F7FA", int(255 * a))); cv.restore()
    cv.drawRRect(rr(-130, -54, 130, 54, 54), paint("#0B1824", int(200 * a), "stroke", 5))
    cv.drawRRect(rr(-96, -36, 60, -20, 8), paint("#FFFFFF", int(110 * a)))
    cv.restore()


def cena_hoje(cv, t, T):
    a = janela(t, T["hoje2"] - .2, T["crianca"] - .3)
    if a <= 0:
        return
    b = e_back(prog(t, T["antibiotico"] - .2, T["antibiotico"] + .25))
    capsula(cv, 320, 740 + 8 * math.sin(t * 3), max(b, .01), a)
    chip(cv, "ANTIBIÓTICO", 320, 960, OURO, a * prog(t, T["antibiotico"] - .2, T["antibiotico"]), 48)
    c = e_back(prog(t, T["cirurgia"] - .35, T["cirurgia"] + .1))
    if c > .02:
        cruz(cv, 770, 740, 220 * c, a)
    chip(cv, "CIRURGIA QUANDO PRECISA", 540, 1180, "#FFFFFF",
         a * prog(t, T["precisa"] - .2, T["precisa"] + .05), 46, OURO)


# ------------------------------------------------------------------ 8) o alerta: pronto-socorro
def cena_alerta(cv, t, T):
    a = janela(t, T["crianca"] - .2, T["manda"] - .4)
    if a <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    chao(cv)
    ap = e_inout(prog(t, T["apoia"] - .15, T["apoia"] + .3))
    crianca(cv, 360, CHAO, 1.0, pe_d=(10 * ap, -80 * ap), rot=-2 * ap)
    termometro(cv, 500, 600, .3 + .7 * e_out(prog(t, T["febre2"] - .1, T["febre2"] + .5)),
               prog(t, T["febre2"] - .2, T["febre2"]), esc=1.8)
    k = prog(t, T["dor"] - .1, T["dor"] + .1)
    if k > 0:
        raio(cv, 470, CHAO - 120 - 40 * ap, k, 1.3 * (1 + .1 * math.sin(t * 11)))
    p = e_back(prog(t, T["pronto"] - .2, T["pronto"] + .2))
    if p > .02:
        cruz(cv, 780, 700, 230 * p, 1)
    cv.restore()
    chip(cv, "FEBRE + DOR NO OSSO", 540, 1180, CORAL, janela(t, T["febre2"] - .1, T["apoia"] - .25), 48)
    chip(cv, "NÃO APOIA A PERNA", 540, 1180, CORAL, janela(t, T["apoia"] - .1, T["pronto"] - .2), 48)
    chip(cv, "PRONTO-SOCORRO", 540, 1180, "#FFFFFF", janela(t, T["pronto"] - .1, T["manda"] - .4), 56, CORAL, glow=.7,
         esc=lerp(1.25, 1, e_out(prog(t, T["pronto"] - .1, T["pronto"] + .2))))


# ------------------------------------------------------------------ quadro
def faixa_epoca(cv, t, T):
    t_sai = T["medicos"] - .25
    for s, t0, t1, cor in (("NO PASSADO", t_sai + .55, T["mil1"] - .35, PAPEL),
                           ("1813", T["mil1"] - .1, T["hoje1"] - .35, PAPEL),
                           ("NOME DE HOJE", T["hoje1"] - .1, T["cirurgiao"] - .35, OURO),
                           ("NO PASSADO", T["cirurgiao"] - .15, T["hoje2"] - .35, PAPEL),
                           ("HOJE", T["hoje2"] - .1, T["manda"] - .45, OURO)):
        chip(cv, s, 540, 300, cor, janela(t, t0, t1, .2, .2), 46)


FONTE_DEPOIS = .9                                        # o aviãozinho já passou da área da fonte
FONTE1, FONTE2 = "Desenho ilustrativo: não é retrato", "Fonte: Wirthlin, BYU Studies, 1981"


def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    for cena in (cena_menino, cena_febre, cena_osteo, cena_cirurgia, cena_salva, cena_joseph, cena_hoje, cena_alerta):
        cena(cv, t, T)
    faixa_epoca(cv, t, T)
    t_sai = T["medicos"] - .25
    capa(cv, t, t_sai, *ep["gancho"])
    a = prog(t, t_sai + .5, t_sai + .9) * (1 - prog(t, T["manda"] - .3, T["manda"]))
    if a > 0:
        cv.drawRRect(rr(330, 150, 750, 204, 27), paint("#FFFFFF", int(28 * a)))
        texto(cv, "HISTÓRIA NO OSSO", 540, 190, F_BLACK, 32, OURO, int(255 * a))
    interface(cv, t, T, blocos, DESTAQUE)
    a = prog(t, T["manda"] + FONTE_DEPOIS, T["manda"] + FONTE_DEPOIS + .3)
    if a > 0:
        texto(cv, FONTE1, 540, 1276, F_BLACK, 34, "#FFFFFF", int(255 * a), contorno=6)
        texto(cv, FONTE2, 540, 1324, F_BLACK, 32, "#9CC9FF", int(255 * a), contorno=6)


def sons(T):
    ev = [(T["menino"], "pop", .45), (T["perna1"], "shimmer", .3), (T["medicos"], "whoosh", .3),
          (T["amputar"], "thump", .6), (T["mil1"] - .1, "whoosh", .3), (T["tifoide"], "pop", .45),
          (T["infeccao"], "thump", .5), (T["osteo"], "shimmer", .4), (T["cirurgiao"] - .1, "whoosh", .3),
          (T["nathan"], "pop", .5), (T["sem"], "thump", .6), (T["salva"], "ping", .45),
          (T["menino2"], "whoosh", .3), (T["joseph"], "pop", .5), (T["igreja"], "pop", .35),
          (T["hoje2"], "shimmer", .35), (T["antibiotico"], "pop", .45), (T["cirurgia"], "pop", .45),
          (T["febre2"], "pop", .4), (T["dor"], "thump", .5), (T["apoia"], "whoosh", .3), (T["pronto"], "ping", .5)]
    t0, t1 = T["tirou"] - .05, T["doente"] + .4
    ev += [(t0 + (t1 - t0) * i / 6, "tick", .3) for i in range(6)]
    ev += [(T["mancou"] + i / 1.2, "tick", .25) for i in range(3)]
    return ev + [(T["manda"] + .05, "whoosh", .5)]


def tempos_previa(T):
    return (0.0, T["perna1"] + .3, T["amputar"] + .3, T["tifoide"] + .4, T["osso1"] + .2, T["osteo"] + .4,
            T["nathan"] + .2, T["pedacos"] + .3, T["doente"] + .3, T["anestesia"] + .2, T["salva"] + .2,
            T["mancou"] + .3, T["vida"], T["joseph"] + .3, T["mormon"], T["antibiotico"] + .3, T["cirurgia"] + .2,
            T["febre2"] + .3, T["apoia"] + .3, T["pronto"] + .3, T["manda"] + .5, T["manda"] + 1.6)


render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=1.8)
