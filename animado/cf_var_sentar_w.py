# -*- coding: utf-8 -*-
"""CHAMA O VAR — "SENTAR EM W: PODE OU NÃO PODE?" (3 lances + sinais de alerta, série "Chama o VAR").

Motor de N lances (`jogo_*`: monitor, chip, carimbos, CHECANDO, TV desligando, render) do cf_var_tenis; HUD,
legenda, sons e mixagem do cf_var_pe_chato; a criança de frente (camiseta verde-água, bermuda azul, sem rosto),
as poses W / cruzada / de lado, a sala com o tapete de EVA, o telestrador do W e o antebraço do adulto IMPORTADOS
do cf_var_andar; o anel dourado que gira (a rotação da coxa) e a pegada do cf_pe_virado; o ícone do mancar e o
disco dos sinais do cf_var_correr_fratura. Desenho próprio: o relógio sem número, o chip AVALIAÇÃO e o fecho.

Lances (o VAR julga o LANCE, nunca a pessoa):
  1. criança que senta em W e troca de posição toda hora -> VALIDADO. Quadro 0 = o lance JÁ CONGELADO: a criança
     sentada em W no tapete, o W traçado em ciano nas pernas (traço, não letra), círculo e pausa. "VAR" rebobina
     (ela volta a ficar de pé com o bloco); "senta" = desce para o W; "W" = o traço corre pelas pernas; "troca" =
     cruzada; "posição" = de lado; "hora" = volta ao W; "pode?" congela. VALIDADO: "comum" = o traço do W fica
     verde; "quadril" = anel verde em volta do quadril e o visto (nada dentro da perna).
  2. corrigir a posição o dia inteiro -> ANULADO. O antebraço do adulto (manga teal, sem rosto) entra pela
     direita; "corrigir" = a mão tira a criança do W para a cruzada; "dia" = ela volta ao W e o relógio (sem
     número) gira; "inteiro" = corrige de novo; "precisa?" congela. ANULADO: X âmbar no relógio; "osso"/"quadril"
     = anéis dourados nas duas coxas; "girando" = as setinhas dos anéis giram; "sozinho" = a mão do adulto sai do
     quadro; "crescimento" = a criança se levanta e cresce, com a seta dourada para cima.
  3. só consegue sentar em W -> ANULADO. "consegue" = ela tenta cruzar as pernas e volta ao W, duas vezes; "W" =
     o traço do W; "lá?" congela. ANULADO: "merece" = o busto da profissional acende ao lado; "avaliação" = chip
     AVALIAÇÃO e o apito chega.
  Apito final e a TV desliga antes de "Manca"; no fundo escuro os três sinais âmbar entram GRANDES, cada um na
  sua palavra: "Manca" = perninhas com passo desigual (MANCA); "dor" = zigue-zague (DOR); "perna"/"dentro" = as
  duas pegadas, só uma gira para dentro e ganha contorno âmbar (SÓ UMA PERNA). "Avaliação" (2ª) = os sinais sobem,
  o busto acende, o apito chega e o chip AVALIAÇÃO; selo CHAMA O VAR; CTA.
Guardrails: criança sem rosto, sempre vestida, pele opaca de desenho; nenhum osso, exame, raio-x, régua ou
número; adulto só antebraço e mão; âmbar só em X, carimbo ANULADO e sinais; ciano = grafismo do VAR; verde =
VALIDADO. Todo texto desenhado está em ep["tela"] (inclui DESENHO ILUSTRATIVO no canto do monitor).
"""
import math

import skia

from . import cf_var_andar as AN
from . import cf_var_pe_chato as PC
from .cf_alongamento import CX, F_BLACK, F_SEMI, OURO, clamp, e_back, e_inout, e_out, lerp, lerpc, paint, prog, texto
from .cf_pe_virado import anel, pegada
from .cf_var_correr_fratura import disco, icone_mancar
from .cf_var_pe_chato import (AMBAR, CARTAO, CIANO, JX0, JX1, JY0, JY1, TEAL, VERDE, aplica, apito_icone, busto,
                              circulo_tele, janela, lerp3, marca_ok, marca_x, na_tela, ziguezague)
from .cf_var_tenis import Jogo, fazer_render_jogo, jogo_quadro, jogo_sons_base, lance_de, tempo_cena

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    # lance 1 — senta em W e troca de posição
    "chama": ("chama", 1, False), "var": ("var", 1, False), "crianca": ("criança", 1, False),
    "senta": ("senta", 1, False), "w1": ("w", 1, False), "troca": ("troca", 1, False),
    "posicao1": ("posição", 1, False), "hora": ("hora", 1, False), "pode": ("pode", 1, False),
    "validado": ("validado", 1, False), "comum": ("comum", 1, False), "prova": ("prova", 1, False),
    "quadril1": ("quadril", 1, False),
    # lance 2 — corrigir o dia inteiro
    "corrigir": ("corrigir", 1, False), "posicao2": ("posição", 2, False), "dia": ("dia", 1, False),
    "inteiro": ("inteiro", 1, False), "precisa": ("precisa", 1, False), "anulado1": ("anulado", 1, False),
    "osso": ("osso", 1, False), "quadril2": ("quadril", 2, False), "girando": ("girando", 1, False),
    "sozinho": ("sozinho", 1, False), "crescimento": ("crescimento", 1, False),
    # lance 3 — só consegue sentar em W
    "so": ("só", 1, False), "consegue": ("consegue", 1, False), "sentar": ("sentar", 1, False),
    "w2": ("w", 2, False), "la": ("lá", 1, False), "anulado2": ("anulado", 2, False),
    "merece": ("merece", 1, False), "avaliacao1": ("avaliação", 1, False),
    # fecho — sinais de alerta
    "manca": ("manca", 1, False), "dor": ("dor", 1, False), "perna": ("perna", 1, False),
    "dentro": ("dentro", 1, False), "avaliacao2": ("avaliação", 2, False), "manda": ("manda", 1, False),
}
FIM_DE = ("pode", "precisa", "la", "hora", "inteiro", "crescimento", "avaliacao1", "avaliacao2")
DESTAQUE = {"var", "w", "troca", "comum", "quadril", "corrigir", "inteiro", "girando", "sozinho", "crescimento",
            "consegue", "avaliação", "manca", "dor", "perna", "dentro"}

T_LANCE = ("LANCE 1", "LANCE 2", "LANCE 3")
T_ANUL = "ANULADO"
T_VALID = "VALIDADO"
T_AVAL = "AVALIAÇÃO"
T_ILUS = "DESENHO ILUSTRATIVO"
T_SINAIS = ("MANCA", "DOR", "SÓ UMA PERNA")

K1 = AN.K1
POS1 = AN.POS1


# ================================================================== utilidades
def seq_mono(chaves):
    """AN.seq com os tempos forçados a crescer (falas rápidas não invertem a ordem das poses)."""
    out, ult = [], -1e9
    for tk, p in chaves:
        tk = max(tk, ult + 0.04)
        out.append((tk, p)); ult = tk
    return out


def chip(cv, s, x, y, cor, a, tam=44, esc=1.0):
    """Rótulo solto num cartão escuro, centrado em x; y = linha de base."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    f = skia.Font(F_BLACK, tam); lw = f.measureText(s)
    rr = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 24, -tam * 1.05, lw / 2 + 24, tam * 0.36), 16, 16)
    cv.drawRRect(rr, paint("#000000", int(100 * a), blur=10))
    cv.drawRRect(rr, paint(CARTAO, int(235 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 4))
    cv.drawString(s, -lw / 2, 0, f, paint(cor, int(255 * a)))
    cv.restore()


def relogio(cv, x, y, r, giro, a, esc=1.0):
    """Relógio de parede SEM número: aro, quatro marquinhas e dois ponteiros (giro em voltas)."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawCircle(3, 5, r + 4, paint("#000000", int(90 * a), blur=8))
    cv.drawCircle(0, 0, r, paint("#EEF3F8", int(255 * a)))
    cv.drawCircle(0, 0, r, paint("#9CC9FF", int(255 * a), "stroke", 8))
    for i in range(4):
        ang = i * math.pi / 2
        cv.drawLine(0.74 * r * math.cos(ang), 0.74 * r * math.sin(ang), 0.88 * r * math.cos(ang),
                    0.88 * r * math.sin(ang), paint("#5E7186", int(255 * a), "stroke", 5))
    for comp, larg, vel in ((0.62, 7, 12.0), (0.42, 9, 1.0)):
        ang = -math.pi / 2 + 2 * math.pi * giro * vel
        pt = paint(CARTAO, int(255 * a), "stroke", larg); pt.setStrokeCap(skia.Paint.kRound_Cap)
        cv.drawLine(0, 0, comp * r * math.cos(ang), comp * r * math.sin(ang), pt)
    cv.drawCircle(0, 0, 7, paint(CARTAO, int(255 * a)))
    cv.restore()


def seta_cima(cv, x, y0, y1, a, cor=OURO, larg=10):
    """Seta reta para cima (crescimento), de y0 até y1 (y1 < y0)."""
    if a <= 0 or y1 >= y0:
        return
    cv.drawLine(x, y0, x, y1 + 10, paint(CARTAO, int(160 * a), "stroke", larg + 8))
    cv.drawLine(x, y0, x, y1 + 10, paint(cor, int(255 * a), "stroke", larg))
    PC.ponta(cv, x, y1, -math.pi / 2, 30, cor, a)


def tracar_w(cv, pose, pos, k, kk, a, cor=CIANO):
    """O W traçado nas pernas (ponta do pé, tornozelo, joelho, virilha, joelho, tornozelo, ponta do pé)."""
    jw = AN.juntas_mundo(pose, pos, k)
    AN.traco_tele(cv, [jw[n] for n in ("tE", "aE", "kE", "virilha", "kD", "aD", "tD")], kk, a, cor=cor, larg=11)


def w_ness(pose):
    """Quanto a pose está em W (joelhos juntos à frente, pés para fora): 1 = W, 0 = cruzada/de lado."""
    d = abs(pose["aE"][0] - AN.W_SENTA["aE"][0]) + abs(pose["aD"][0] - AN.W_SENTA["aD"][0])
    return clamp(1 - d / 90.0)


# ================================================================== LANCE 1 — senta em W e troca de posição
def pose_l1(ts, T):
    S = T["senta"]
    if ts < S:
        p = dict(AN.PE_BLOCO); p["pel"] = (0.0, -170 + 3 * math.sin(ts * 6))
        return p
    if ts < S + 0.7:
        p = AN.seq(ts, [(S, AN.PE_BLOCO), (S + 0.35, dict(AN.AGACHA, bloco=1.0)), (S + 0.7, AN.W_BLOCO)])
        p["bloco"] = 1.0
        return p
    tr, po, ho = T["troca"], T["posicao1"], T["hora"]
    if ts < tr + 0.02:
        p = dict(AN.W_BLOCO); b = 6 * math.sin((ts - S) * 7)
        p["mE"] = (p["mE"][0], p["mE"][1] + b); p["mD"] = (p["mD"][0], p["mD"][1] + b)
        return p
    return AN.seq(ts, seq_mono([(tr + 0.02, AN.W_BLOCO), (tr + 0.2, AN.CRUZADA), (po - 0.06, AN.CRUZADA),
                                (po + 0.12, AN.DE_LADO), (ho - 0.16, AN.DE_LADO), (ho - 0.02, AN.W_SENTA)]))


def traco_l1(ts, T):
    """(k, alfa) do traço do W no lance 1: 1º no "W", some na troca, volta inteiro em "hora"."""
    if ts < T["troca"] + 0.02:
        return prog(ts, T["w1"] - 0.12, T["w1"] + 0.22), prog(ts, T["w1"] - 0.12, T["w1"] - 0.02)
    if ts < T["hora"] - 0.02:
        return 1.0, 1 - prog(ts, T["troca"] + 0.02, T["troca"] + 0.12)
    return prog(ts, T["hora"] - 0.04, T["hora"] + 0.12), 1.0


CAM_Q0 = (1.38, 560.0, 880.0)
CAM_L1 = (1.0, 560.0, 790.0)
CAM_CHEC1 = (1.22, 690.0, 870.0)          # a criança à esquerda: o carimbo cabe à direita, sem tocar na cabeça


def cam_l1(t, T):
    if t < T["var"]:
        return CAM_Q0
    cam = lerp3(CAM_Q0, CAM_L1, e_inout(prog(t, T["var"], T["var"] + 0.55)))
    cam = lerp3(cam, CAM_Q0, e_inout(prog(t, T["w1"] - 0.3, T["w1"] + 0.2)))
    return lerp3(cam, CAM_CHEC1, e_inout(prog(t, T["pode_fim"], T["pode_fim"] + 0.4)))


def cena_l1(cv, t, T, ts):
    cam = cam_l1(t, T)
    pose = pose_l1(ts, T)
    cv.save(); aplica(cv, cam)
    AN.sala(cv, "eva")
    for (x, y, cor) in AN.CUBOS1:
        AN.cubo(cv, x, y, 26, cor)
    if ts >= T["troca"] + 0.02:
        AN.cubo(cv, 440, 985, 26, AN.CUBOS[1])               # o bloco que ela soltou
    AN.crianca(cv, pose, POS1, K1)
    kk, a = traco_l1(ts, T)
    verde = prog(t, T["comum"] - 0.05, T["comum"] + 0.25)
    tracar_w(cv, pose, POS1, K1, kk, a * max(w_ness(pose), verde), lerpc(CIANO, VERDE, verde))
    # "quadril": anel verde em volta do quadril (por fora, só um contorno)
    aq = janela(t, T["quadril1"] - 0.05, T["corrigir"] - 0.1, 0.2, 0.15)
    if aq > 0:
        jw = AN.juntas_mundo(pose, POS1, K1)
        cx_, cy_ = jw["pel"][0], jw["pel"][1] + 8
        kq = e_back(prog(t, T["quadril1"] - 0.05, T["quadril1"] + 0.25))
        rx, ry = 128 * kq, 50 * kq
        r = skia.Rect(cx_ - rx, cy_ - ry, cx_ + rx, cy_ + ry)
        cv.drawOval(r, paint(VERDE, int(120 * aq), "stroke", 22, blur=10))
        cv.drawOval(r, paint(VERDE, int(255 * aq), "stroke", 7))
    cv.restore()
    return dict(cam=cam, pose=pose, pos=POS1, k=K1)


# ================================================================== LANCE 2 — corrigir o dia inteiro
def pose_l2(ts, T):
    C, D, I = T["corrigir"], T["dia"], T["inteiro"]
    if ts < T["anulado1"]:
        return AN.seq(ts, seq_mono([(C + 0.15, AN.W_SENTA), (C + 0.5, AN.CRUZADA), (D - 0.1, AN.CRUZADA),
                                    (D + 0.12, AN.W_SENTA), (I - 0.05, AN.W_SENTA), (I + 0.25, AN.CRUZADA)]))
    A, G = T["anulado1"], T["crescimento"]
    return AN.seq(ts, seq_mono([(A + 0.2, AN.CRUZADA), (A + 0.5, AN.W_SENTA), (G - 0.05, AN.W_SENTA),
                                (G + 0.3, AN.AGACHA), (G + 0.6, AN.PE)]))


def k_l2(t, T):
    return K1 * lerp(1.0, 1.13, e_inout(prog(t, T["crescimento"] + 0.2, T["crescimento"] + 1.1)))


def mao_l2(ts, t, T):
    """(alfa/entrada, empurrão) do antebraço do adulto: entra em "corrigir", empurra na correção, sai em "sozinho"."""
    entra = e_out(prog(ts, T["corrigir"] - 0.2, T["corrigir"] + 0.2))
    sai = e_inout(prog(t, T["sozinho"] - 0.05, T["sozinho"] + 0.4))
    emp = 0.0
    for t0 in (T["corrigir"] + 0.15, T["inteiro"] - 0.05):
        emp = max(emp, math.sin(math.pi * prog(ts, t0, t0 + 0.4)))
    return entra * (1 - sai), emp


CAM_L2 = (1.02, 610.0, 850.0)
CAM_L2_OSSO = (1.5, 560.0, 950.0)          # perto das coxas: os anéis dourados
CAM_L2_CRESCE = (0.9, 600.0, 790.0)


def cam_l2(t, T):
    cheg = prog(t, T["precisa_fim"], T["anulado1"])
    s = 1 + (0.05 * e_inout(cheg) if t < T["anulado1"] else 0)
    cam = (CAM_L2[0] * s,) + CAM_L2[1:]
    cam = lerp3(cam, CAM_L2_OSSO, e_inout(prog(t, T["osso"] - 0.2, T["osso"] + 0.3)))
    return lerp3(cam, CAM_L2_CRESCE, e_inout(prog(t, T["crescimento"] - 0.1, T["crescimento"] + 0.6)))


def cena_l2(cv, t, T, ts):
    cam = cam_l2(t, T)
    pose = pose_l2(ts, T)
    k = k_l2(t, T)
    cv.save(); aplica(cv, cam)
    AN.sala(cv, "eva")
    for (x, y, cor) in AN.CUBOS1:
        AN.cubo(cv, x, y, 26, cor)
    AN.crianca(cv, pose, POS1, k)
    jw = AN.juntas_mundo(pose, POS1, k)
    # os anéis dourados nas coxas: "osso"/"quadril" acendem; "girando" a setinha gira; somem quando ela levanta
    a_an = janela(t, T["osso"] - 0.05, T["crescimento"] + 0.25, 0.2, 0.25)
    if a_an > 0:
        brilho = 0.35 + 0.65 * prog(t, T["girando"] - 0.1, T["girando"] + 0.15)
        for lado in ("E", "D"):
            h, kn = jw["h" + lado], jw["k" + lado]
            cx_, cy_ = lerp(h[0], kn[0], 0.9), lerp(h[1], kn[1], 0.9)
            kq = e_back(prog(t, T["quadril2"] - 0.1 if lado == "E" else T["quadril2"] + 0.05,
                             T["quadril2"] + 0.25 if lado == "E" else T["quadril2"] + 0.4))
            if kq <= 0:
                continue
            cv.save(); cv.translate(cx_, cy_)
            anel(cv, 0, 0, 56 * kq, 24 * kq, a_an, 0.35, "tras", t, T["girando"])
            anel(cv, 0, 0, 56 * kq, 24 * kq, a_an, brilho, "frente", t, T["girando"] + (0.3 if lado == "D" else 0))
            cv.restore()
    # crescimento: seta dourada para cima ao lado da criança
    a_c = prog(t, T["crescimento"] - 0.05, T["crescimento"] + 0.2) * (1 - prog(t, T["so"] - 0.25, T["so"] - 0.05))
    if a_c > 0:
        kc = e_out(prog(t, T["crescimento"], T["crescimento"] + 0.9))
        x = POS1[0] + 250
        seta_cima(cv, x, POS1[1] - 10, POS1[1] - 30 - 430 * kc, a_c, larg=12)
    # o antebraço do adulto (manga teal), pela direita, na altura do joelho
    a_m, emp = mao_l2(ts, t, T)
    if a_m > 0:
        kd = jw["kD"]
        dx = 520 * (1 - a_m)
        ponta = (kd[0] + 30 - 20 * emp + dx, kd[1] - 4 + dx * 0.3)
        pulso = (ponta[0] + 105, ponta[1] - 60)
        AN.antebraco_adulto(cv, pulso, -30.0, 560.0, 1.0, esc=1.15)
        AN.mao_adulto(cv, pulso, ponta, 1.0, lado=-1, esc=1.15)
    cv.restore()
    return dict(cam=cam, pose=pose, pos=POS1, k=k)


# ================================================================== LANCE 3 — só consegue sentar em W
def pose_l3(ts, T):
    tentativa = 0.0
    for t0 in (T["consegue"] - 0.05, T["sentar"] - 0.05):
        tentativa = max(tentativa, 0.42 * math.sin(math.pi * prog(ts, t0, t0 + 0.5)))
    return AN.mix(AN.W_SENTA, AN.CRUZADA, tentativa)


CAM_L3 = (1.12, 700.0, 860.0)            # a criança à esquerda; a profissional e o chip à direita


def cam_l3(t, T):
    cheg = prog(t, T["la_fim"], T["anulado2"])
    s = 1 + (0.05 * e_inout(cheg) if t < T["anulado2"] else 0)
    return (CAM_L3[0] * s,) + CAM_L3[1:]


def cena_l3(cv, t, T, ts):
    cam = cam_l3(t, T)
    pose = pose_l3(ts, T)
    cv.save(); aplica(cv, cam)
    AN.sala(cv, "eva")
    for (x, y, cor) in AN.CUBOS1:
        AN.cubo(cv, x, y, 26, cor)
    AN.crianca(cv, pose, POS1, K1)
    kk = prog(ts, T["w2"] - 0.08, T["w2"] + 0.35)
    tracar_w(cv, pose, POS1, K1, kk, prog(ts, T["w2"] - 0.08, T["w2"]) * w_ness(pose))
    cv.restore()
    return dict(cam=cam, pose=pose, pos=POS1, k=K1)


# ================================================================== cena / HUD
VEREDITOS = (("pode", "validado", T_VALID, VERDE), ("precisa", "anulado1", T_ANUL, AMBAR),
             ("la", "anulado2", T_ANUL, AMBAR))
JOGO = Jogo(VEREDITOS, (None, "corrigir", "so"), (1.35, 1.35, 1.35),
            ((790.0, 450.0), (790.0, 450.0), (790.0, 450.0)), T_LANCE, t_cap="pode")


def cena(cv, t, T):
    ts = tempo_cena(t, T, JOGO)
    k = lance_de(t, T, JOGO)
    info = (cena_l1, cena_l2, cena_l3)[k](cv, t, T, ts)
    info.update(lance=k, ts=ts)
    return info


def circulo_pernas(cv, t, T, info, pd, vd, seed, k0=0.0):
    """Círculo do telestrador nas pernas no 'pode?' congelado (pulsa no CHECANDO, sai depois do veredito)."""
    cam = info["cam"]; s = cam[0]
    jw = AN.juntas_mundo(info["pose"], info["pos"], info["k"])
    cx_, cy_ = na_tela(cam, jw["virilha"][0], (jw["kE"][1] + jw["virilha"][1]) / 2)
    k1 = max(k0, e_out(prog(t, T[pd] + 0.12, T[pd] + 0.47)))
    fora = 1 - prog(t, T[vd] + 0.3, T[vd] + 0.55)
    pul = 0.5 + 0.5 * math.sin(t * 8) if (t < T["var"] and pd == "pode") or T[pd + "_fim"] < t < T[vd] else 0.0
    circulo_tele(cv, cx_, cy_ + 10 * s, 250 * s, 135 * s, k1, k1 * fora, seed, pul)


def hud(cv, t, T, info):
    k = info["lance"]; cam = info["cam"]
    texto(cv, T_ILUS, JX0 + 28, JY1 - 26, F_SEMI, 24, "#FFFFFF", 150, centro=False, contorno=5)
    if k == 0:
        k0 = 1.0 if t < T["var"] else 0.0
        if t < T["var"] + 0.12:
            a0 = 1 - prog(t, T["var"], T["var"] + 0.12)
            jw = AN.juntas_mundo(info["pose"], info["pos"], info["k"])
            cx_, cy_ = na_tela(cam, jw["virilha"][0], (jw["kE"][1] + jw["virilha"][1]) / 2)
            circulo_tele(cv, cx_, cy_ + 10 * cam[0], 250 * cam[0], 135 * cam[0], 1.0, a0, 0.7,
                         0.5 + 0.5 * math.sin(t * 8))
        circulo_pernas(cv, t, T, info, "pode", "validado", 0.7)
        a_ok = janela(t, T["quadril1"] + 0.15, T["corrigir"] - 0.1, 0.12, 0.12)
        if a_ok > 0:
            jw = AN.juntas_mundo(info["pose"], info["pos"], info["k"])
            ox, oy = na_tela(cam, jw["pel"][0] + 175, jw["pel"][1] - 20)
            k_ok = e_back(prog(t, T["quadril1"] + 0.15, T["quadril1"] + 0.4))
            cv.save(); cv.translate(ox, oy); cv.scale(clamp(k_ok, 0, 1.2), clamp(k_ok, 0, 1.2))
            marca_ok(cv, 0, 0, 40, VERDE, a_ok); cv.restore()
    elif k == 1:
        circulo_pernas(cv, t, T, info, "precisa", "anulado1", 2.1)
        ts = info["ts"]
        a_r = janela(ts, T["dia"] - 0.1, 1e9, 0.2, 0.2) * (1 - prog(t, T["osso"] - 0.1, T["osso"] + 0.2))
        if a_r > 0:
            giro = ts - T["dia"]
            kr = clamp(e_back(prog(ts, T["dia"] - 0.1, T["dia"] + 0.2)), 0, 1.2)
            rx, ry = JX0 + 150, JY0 + 175
            relogio(cv, rx, ry, 78, giro * 0.25, a_r, kr)
            a_x = janela(t, T["anulado1"] + 0.05, 1e9, 0.1, 0.1)
            if a_x > 0:
                k_x = e_back(prog(t, T["anulado1"] + 0.05, T["anulado1"] + 0.3))
                cv.save(); cv.translate(rx + 66, ry + 62); cv.scale(clamp(k_x, 0, 1.2), clamp(k_x, 0, 1.2))
                marca_x(cv, 0, 0, 34, AMBAR, a_x * a_r); cv.restore()
    else:
        circulo_pernas(cv, t, T, info, "la", "anulado2", 4.3)
        a_b = prog(t, T["merece"] - 0.1, T["merece"] + 0.2)
        if a_b > 0:
            kb = clamp(e_back(prog(t, T["merece"] - 0.1, T["merece"] + 0.3)), 0, 1.2)
            acende = prog(t, T["merece"] + 0.1, T["merece"] + 0.4)
            bx, by = JX1 - 215, JY0 + 640
            cv.drawCircle(bx, by - 40, 170, paint(TEAL, int((25 + 45 * acende) * a_b), blur=50))
            busto(cv, bx, by, 1.7 * kb, lerpc("#4E9E94", TEAL, acende), a_b)
            ka = e_out(prog(t, T["avaliacao1"] - 0.05, T["avaliacao1"] + 0.4))
            if ka > 0:
                x = lerp(JX0 + 120, bx + 120, ka); y = lerp(JY0 + 120, by - 10, ka) - 60 * math.sin(math.pi * ka)
                apito_icone(cv, x, y, lerp(0.6, 0.85, ka), clamp(ka * 3), -14)
            kc = clamp(e_back(prog(t, T["avaliacao1"] - 0.05, T["avaliacao1"] + 0.25)), 0, 1.2)
            if kc > 0:
                chip(cv, T_AVAL, bx, by + 205, OURO, clamp(kc), tam=50, esc=kc)


# ---------- o fecho: os três sinais e a avaliação
def icone_dor(cv, x, y, a, t):
    ziguezague(cv, x, y + 6, 2.6 * (1 + 0.04 * math.sin(t * 7)), a)


def icone_uma_perna(cv, x, y, a, k_gira, t):
    """As duas pegadas de frente (vistas de cima): a da esquerda reta; a da direita gira a ponta para dentro e
    ganha o contorno âmbar."""
    pegada(cv, x - 46, y + 10, 0.0, 1.05, a, borda="#7D8FA3", borda_a=0.8)
    ang = -30.0 * e_inout(k_gira)
    pegada(cv, x + 46, y + 10, ang, 1.05, a, direita=True, borda=lerpc("#7D8FA3", AMBAR, k_gira),
           borda_a=0.8 + 0.2 * k_gira)


def fecho(cv, t, T):
    M = T["manca"]
    a = prog(t, M - 0.12, M + 0.1) * (1 - prog(t, T["manda"] - 0.35, T["manda"] - 0.1))
    if a <= 0:
        return
    sobe = e_inout(prog(t, T["avaliacao2"] - 0.1, T["avaliacao2"] + 0.35))
    y_ic = lerp(640, 500, sobe)
    pulso = 1 + 0.05 * math.sin(t * 8) * janela(t, T["dentro"] + 0.3, T["manda"], 0.1, 0.1)
    itens = ((205, 0, T["manca"]), (540, 1, T["dor"]), (865, 2, T["perna"]))
    for x, i, t0 in itens:
        k = clamp(e_back(prog(t, t0 - 0.08, t0 + 0.22)), 0, 1.2) * pulso
        if k <= 0:
            continue
        disco(cv, x, y_ic, 130, a, k)
        cv.save(); cv.translate(x, y_ic); cv.scale(k, k); cv.translate(-x, -y_ic)
        if i == 0:
            cv.save(); cv.translate(x, y_ic); cv.scale(1.45, 1.45); cv.translate(-x, -y_ic - 4)
            icone_mancar(cv, x, y_ic - 4, a, 1.0, t)
            cv.restore()
        elif i == 1:
            icone_dor(cv, x, y_ic, a, t)
        else:
            icone_uma_perna(cv, x, y_ic, a, prog(t, T["dentro"] - 0.1, T["dentro"] + 0.3), t)
        cv.restore()
        kr = clamp(e_out(prog(t, t0, t0 + 0.25)), 0, 1)
        chip(cv, T_SINAIS[i], x, y_ic + 200, AMBAR, a * kr, tam=32)
    a_b = prog(t, T["avaliacao2"] - 0.05, T["avaliacao2"] + 0.25) * (1 - prog(t, T["manda"] - 0.35, T["manda"] - 0.1))
    if a_b > 0:
        kb = e_back(prog(t, T["avaliacao2"] - 0.05, T["avaliacao2"] + 0.35))
        acende = prog(t, T["avaliacao2"] + 0.1, T["avaliacao2"] + 0.45)
        bx, by = CX - 190, 1010
        cv.drawCircle(bx, by - 40, 200, paint(TEAL, int((30 + 50 * acende) * a_b), blur=60))
        busto(cv, bx, by + 40 * (1 - clamp(kb)), 1.75 * clamp(kb, 0, 1.2), lerpc("#4E9E94", TEAL, acende), a_b)
        ka = e_out(prog(t, T["avaliacao2"], T["avaliacao2"] + 0.45))
        if ka > 0:
            x = lerp(140, bx + 165, ka); y = lerp(330, by + 25, ka) - 60 * math.sin(math.pi * ka)
            apito_icone(cv, x, y, lerp(0.7, 0.95, ka), a_b * clamp(ka * 3), -14)
        kc = clamp(e_back(prog(t, T["avaliacao2"] + 0.05, T["avaliacao2"] + 0.35)), 0, 1.2)
        if kc > 0:
            chip(cv, T_AVAL, CX + 215, by + 30, OURO, a_b * clamp(kc), tam=60, esc=kc)


def _extra_T(T):
    T["apito_f"] = T["manca"] - 1.0
    T["off"] = T["manca"] - 0.48


def _selo_serie_a(t, T):
    return prog(t, T["avaliacao2"] - 0.1, T["avaliacao2"] + 0.2)


def quadro(cv, t, T, blocos, ep):
    jogo_quadro(cv, t, T, blocos, ep, JOGO, cena, hud, fecho, DESTAQUE, _selo_serie_a)


# ================================================================== som
def sons(T):
    ev = jogo_sons_base(T, JOGO)
    S = T["senta"]
    ev += [(S + 0.6, "passinho", 0.32), (T["w1"] - 0.05, "whoosh", 0.25), (T["troca"] + 0.02, "pop", 0.25),
           (T["posicao1"] + 0.02, "pop", 0.25), (T["hora"] - 0.04, "pop", 0.28)]
    ev += [(T["comum"] + 0.05, "shimmer", 0.25), (T["quadril1"], "ping", 0.3), (T["quadril1"] + 0.2, "ding", 0.22)]
    ev += [(T["corrigir"] - 0.15, "whoosh", 0.3), (T["corrigir"] + 0.3, "click", 0.3), (T["dia"] - 0.05, "pop", 0.25),
           (T["inteiro"] + 0.1, "click", 0.3)]
    ev += [(T["dia"] + 0.1 + 0.18 * i, "tick", 0.22) for i in range(4)]
    ev += [(T["anulado1"] + 0.08, "pop", 0.3), (T["quadril2"], "click", 0.3), (T["girando"], "shimmer", 0.25),
           (T["sozinho"], "whoosh", 0.3), (T["crescimento"] + 0.1, "shimmer", 0.35)]
    ev += [(T["consegue"], "whoosh", 0.2), (T["sentar"], "whoosh", 0.2), (T["w2"] - 0.05, "whoosh", 0.25),
           (T["merece"], "pop", 0.3), (T["avaliacao1"] + 0.15, "ping", 0.3)]
    ev += [(T["manca"], "pop", 0.3), (T["dor"], "pop", 0.3), (T["perna"], "pop", 0.3), (T["dentro"] + 0.05, "click", 0.3),
           (T["avaliacao2"] + 0.1, "pop", 0.32), (T["avaliacao2"] + 0.2, "shimmer", 0.4), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["var"] + 0.25, T["crianca"] + 0.1, T["senta"] + 0.4, T["w1"] + 0.4, T["troca"] + 0.2,
            T["posicao1"] + 0.2, T["hora"] + 0.15, T["pode"] + 0.6, T["validado"] + 0.3, T["comum"] + 0.3,
            T["quadril1"] + 0.4, T["corrigir"] + 0.3, T["corrigir"] + 0.6, T["dia"] + 0.3, T["inteiro"] + 0.3,
            T["precisa"] + 0.6, T["anulado1"] + 0.4, T["quadril2"] + 0.3, T["girando"] + 0.3, T["sozinho"] + 0.3,
            T["crescimento"] + 0.5, T["crescimento"] + 1.1, T["so"] + 0.2, T["consegue"] + 0.25, T["w2"] + 0.4,
            T["la"] + 0.6, T["anulado2"] + 0.3, T["merece"] + 0.3, T["avaliacao1"] + 0.4, T["off"] + 0.1,
            T["manca"] + 0.3, T["dor"] + 0.3, T["perna"] + 0.2, T["dentro"] + 0.4, T["avaliacao2"] + 0.5,
            T["manda"] + 0.5, T["manda"] + 1.6]


VAOS = (("corrigir", 1, 0.45), ("anulado", 1, PC.VAO_CHECANDO), ("só", 1, 0.45), ("anulado", 2, PC.VAO_CHECANDO),
        ("manca", 1, 1.1))
render = fazer_render_jogo(quadro, ANCORAS, FIM_DE, VAOS, _extra_T, sons, tempos_previa, respiro_cta=0.8)
