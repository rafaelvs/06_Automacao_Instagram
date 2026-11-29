# -*- coding: utf-8 -*-
"""QUAL DOS DOIS? — perna em O ("PERNA EM O: / FASE OU AVALIAÇÃO?").

A gramática do jogo é a da série (cf_qualdosdois_pe_chato / cf_qualdosdois_dor_crescimento): dois cartões lado a
lado (A azul, B laranja), a voz pergunta, as letras pulsam quando ditas, 2 s de contagem SEM voz (anel 2-1,
tique-taque, luz que alterna em ritmo de relógio e APAGA no fim, terminando na opção que NÃO é a resposta) e a
revelação. A opção que não é a resposta só apaga para 45%: nunca X, nunca vermelho, nunca deboche. Aqui é UMA
rodada só (o roteiro aprovado tem um único "A? Ou B?"), sem bônus.

O recheio dos cartões são as pernas de desenho do cf_pernas_x_o (vista de frente, pele lisa, short azul, sem
rosto, nada de osso), sob um céu de dia com chão (o cartão do cf_qualdosdois_dor_crescimento).
  * "Duas crianças, a MESMA CURVA": A tem as duas pernas em O (v = 0,8 nas duas); B tem a perna da DIREITA com
    a MESMA curva (v = 0,8) e a da esquerda reta. No "curva" um tracejado dourado IDÊNTICO acompanha a borda de
    dentro da perna da direita de cada cartão: é literalmente a mesma curva, e a revelação não é contradita (a pista já está
    no desenho: o B tem uma perna reta).
  * "Qual merece avaliação? A? Ou B?": a pergunta fica escrita no lugar da legenda durante a contagem.
  * "B!": marca laranja + thump; A apaga para 45%. "só de um LADO": contorno laranja na perna curva e branco
    fino na reta (comparação) + "SÓ DE UM LADO". "AUMENTOU": a curva da perna da direita cresce (0,8 -> 1,35),
    com o contorno antigo tracejado ao lado; "dois ANOS": "DEPOIS DOS 2 ANOS" sob o "AUMENTOU".
  * "E a A?": B apaga para 45%, A volta. "Um ano e MEIO": "1 ANO E MEIO". "as DUAS pernas IGUAIS": as duas
    pernas ganham contorno branco juntas e um "=" entre os joelhos + "AS DUAS IGUAIS". "ANDANDO bem": as
    pernas marcam passo no lugar. "costuma ser FASE": marca dourada + "COSTUMA SER FASE". "ENDIREITA
    sozinha": a curva de A diminui devagar (0,8 -> 0,15).
  * "Na dúvida, avalie.": os dois cartões juntos, a 100%, e o selo "NA DÚVIDA, AVALIE" entre eles.
Sem régua, sem medida, sem número de centímetros; as idades são as da fala.

Render próprio (como o da série): a contagem é SILÊNCIO inserido no áudio depois do `comprimir()`, a legenda
karaokê muda durante a contagem e a trilha cai para ~15% nela. Âncoras das letras por TOKEN ('A?', 'B?',
'B!'); sem exatamente 1 'B?' seguido de 'B!', o render aborta. O karaokê não mostra a 1ª frase: ela é o
próprio gancho escrito (que pulsa quando cada metade é dita).

Peças por IMPORT: fundo, paleta, texto (cf_alongamento); comprimir/alinhar/blocos (cf_fratura_cola); legenda e
interface (cf_comum); cartão, selo da letra, anel da contagem, brilhos, sol, selo da série e mix do jogo
(cf_qualdosdois_dor_crescimento); pernas de frente (cf_pernas_x_o). Todo texto desenhado está em ep["tela"],
no gancho, no roteiro (karaokê) ou na interface.
"""
import math
import os
import re

import numpy as np
import skia

from . import som, voz as _voz
from .base import codificar, previas as _previas
from .cf_alongamento import (BG_OUT, CX, F_BLACK, OURO, W, C, clamp, e_back, e_in_back, e_inout, e_out, fundo,
                             lerp, paint, prog, texto)
from .cf_comum import interface, legenda
from .cf_fratura_cola import alinhar, comprimir, montar_blocos
from .cf_pernas_x_o import (PE_L, K_PISO, YA, bz, bz_t, eixo, meia, pe, pele_perna, perna_path, shorts)
from .cf_qualdosdois_dor_crescimento import (CART_A, CART_B, CHAO_H, COR_A, COR_B, FUNDO_CARTAO, anel_contagem,
                                             ancoras_jogo, balanco, brilhos_borda, bump, cartao, mixar_jogo,
                                             selo_serie, sol)

# ------------------------------------------------------------------ roteiro -> tempos
ANCORAS = {
    "perna": ("perna", 1), "fase1": ("fase", 1), "avaliacao0": ("avaliação", 1),
    "duas1": ("duas", 1), "criancas": ("crianças", 1), "mesma": ("mesma", 1), "curva1": ("curva", 1),
    "qual": ("qual", 1), "avaliacao1": ("avaliação", 2), "a1": ("tok:A?", 1), "b1": ("tok:B?", 1),
    "resp": ("tok:B!", 1), "curva2": ("curva", 2), "so": ("só", 1), "lado": ("lado", 1),
    "aumentou": ("aumentou", 1), "depois": ("depois", 1), "anos": ("anos", 1),
    "a2": ("tok:A?", 2), "ano": ("ano", 1), "meio": ("meio", 1), "duas2": ("duas", 2),
    "iguais": ("iguais", 1), "andando": ("andando", 1), "bem": ("bem", 1), "costuma": ("costuma", 1),
    "fase2": ("fase", 2), "endireita": ("endireita", 1), "sozinha": ("sozinha", 1),
    "duvida": ("dúvida", 1), "avalie": ("avalie", 1), "manda": ("manda", 1), "perninha": ("perninha", 1),
}
DESTAQUE = {"curva", "mesma", "merece", "avaliação", "só", "lado", "aumentou", "anos", "iguais", "andando",
            "fase", "endireita", "sozinha", "dúvida", "avalie"}
CONTAGEM = 2.0                     # segundos de palpite (o anel_contagem importado usa os mesmos 2 s)

T_LADO, T_AUMENTOU, T_DEPOIS = "SÓ DE UM LADO", "AUMENTOU", "DEPOIS DOS 2 ANOS"
T_IDADE, T_IGUAIS, T_FASE = "1 ANO E MEIO", "AS DUAS IGUAIS", "COSTUMA SER FASE"
T_DUVIDA = "NA DÚVIDA, AVALIE"

V_FASE = 0.8                       # a curva MODERADA da fase (a mesma do cf_pernas_x_o)
V_PIORA = 1.35                     # a curva que AUMENTOU (bem mais que a da fase, sem caricatura)
V_RETA = 0.0


def _alfa(a):
    p = skia.Paint(); p.setAlphaf(clamp(a)); return p


def inserir_contagem(voz, pal, dur=CONTAGEM):
    """Insere `dur` s de silêncio logo depois do token 'B?' (no áudio JÁ comprimido) e empurra o tempo das
    palavras seguintes. -> (voz, pal, início da contagem). (adaptado do piloto: aqui é UMA rodada)"""
    idx = [i for i, p in enumerate(pal) if p["tok"] == "B?"]
    if len(idx) != 1:
        raise SystemExit(f"ERRO: o jogo precisa de exatamente 1 'B?' no roteiro (achei {len(idx)}).")
    i = idx[0]
    if i + 1 >= len(pal) or pal[i + 1]["tok"] != "B!":
        raise SystemExit("ERRO: depois do 'B?' vem a resposta 'B!' — roteiro fora do jogo.")
    x = pal[i]["t"] + pal[i]["d"] + 0.05
    voz = np.concatenate([voz[:int(x * som.SR)], np.zeros(int(dur * som.SR), voz.dtype), voz[int(x * som.SR):]])
    novas = [dict(p, t=p["t"] + (dur if p["t"] > x else 0.0)) for p in pal]
    return voz, novas, x


# ------------------------------------------------------------------ pernas de frente no cartão
# o mundo do cf_pernas_x_o (quadris em y 470, tornozelos em 950, pés até ~1030) vai para o cartão: o ponto
# (540, 1000) do mundo cai em (cx, Y_PES) e a escala é S_PERNAS. Os pés pousam no chão do cartão.
S_PERNAS = 0.80
Y_PES = 1150


def _no_cartao(cv, cx):
    cv.translate(cx, Y_PES); cv.scale(S_PERNAS, S_PERNAS); cv.translate(-540, -1000)


def _perna_e_pe(sgn, v):
    pth, e = perna_path(sgn, v)
    pf, _ = _pe_path(e[2][0], -sgn)
    return skia.Op(pth, pf, skia.PathOp.kUnion_PathOp) or pth, e


def _pe_path(x, lado):
    from .cf_pernas_x_o import pe_forma
    return pe_forma(x, YA, lado)


def tracejado_lateral(sgn, v, pr=1.0, folga=16, s0=0.12, s1=0.93):
    """A linha que acompanha a borda de DENTRO da perna (o lado do vão do O: é onde a curva se vê)."""
    e = eixo(sgn, v)
    p = skia.Path(); n = 30
    for i in range(n + 1):
        s = lerp(s0, s1, i / n)
        cx, cy = bz(e, s); tx, ty = bz_t(e, s); nx, ny = -ty, tx; w = meia(s) + folga
        (p.moveTo if i == 0 else p.lineTo)(cx + sgn * nx * w, cy + sgn * ny * w)
    if pr < 1:
        m = skia.PathMeasure(p, False); seg = skia.Path()
        m.getSegment(0, m.getLength() * max(0.001, pr), seg, True); p = seg
    return p


def desenha_traco(cv, pth, a, t, cor=OURO):
    if a <= 0:
        return
    k = 1 / S_PERNAS
    cv.drawPath(pth, paint(cor, int(70 * a), "stroke", 18 * k, blur=10 * k))
    for c, al, lw in ((FUNDO_CARTAO, 170, 10.5), (cor, 255, 6)):
        pt = paint(c, int(al * a), "stroke", lw * k)
        pt.setPathEffect(skia.DashPathEffect.Make([22 * k, 13 * k], -t * 22 * k))
        cv.drawPath(pth, pt)


def par(cv, cx, vE, vD, t, passo=(0.0, 0.0), contorno=((0.0, "#FFFFFF", 4.0), (0.0, "#FFFFFF", 4.0)),
        fantasma=None, fant_a=0.0, tracos=(), igual=0.0):
    """O par de pernas no cartão (centro x = cx). `passo`: quanto cada pé sobe (px do mundo) ao marcar passo;
    `contorno`: (alfa, cor, largura) por perna (esquerda, direita); `fantasma`: v antigo da perna da DIREITA,
    tracejado em branco; `tracos`: [(sgn, v, progresso, alfa)] tracejados dourados por fora da perna;
    `igual`: o sinal '=' entre os joelhos (as duas iguais)."""
    cv.save(); _no_cartao(cv, cx)
    k = (0.92 / S_PERNAS) ** 0.6
    vs = (vE, vD)
    for i, sgn in enumerate((-1, 1)):                            # sombras no chão (encolhem com o pé no ar)
        ax = eixo(sgn, vs[i])[2][0]; enc = 1 - 0.35 * clamp(passo[i] / 20)
        cv.drawOval(skia.Rect(ax - 62 * enc, YA + 52, ax + 62 * enc, YA + 104), paint("#000000", int(70 * enc), blur=12))
    if fantasma is not None and fant_a > 0:
        g, _ = perna_path(1, fantasma)
        pg = paint("#FFFFFF", int(220 * fant_a), "stroke", 4.0)
        pg.setPathEffect(skia.DashPathEffect.Make([14, 10], -t * 18))
        cv.drawPath(g, pg)
    for i, sgn in enumerate((-1, 1)):
        cv.save(); cv.translate(0, -passo[i])
        pth, e = perna_path(sgn, vs[i])
        pe(cv, e[2][0], -sgn, k)
        pele_perna(cv, pth, e, k)
        a, cor, lw = contorno[i]
        if a > 0:
            uni, _ = _perna_e_pe(sgn, vs[i])
            cv.drawPath(uni, paint(cor, int(110 * a), "stroke", lw * 3.2, blur=7))
            cv.drawPath(uni, paint(cor, int(255 * a), "stroke", lw))
        cv.restore()
    shorts(cv, k)
    for sgn, v, pr, a in tracos:
        desenha_traco(cv, tracejado_lateral(sgn, v, pr), a, t)
    if igual > 0:                                                # '=' entre os joelhos (traços, não texto)
        e_ = e_back(clamp(igual)); y0 = 722
        for dy in (-15, 15):
            r = skia.RRect.MakeRectXY(skia.Rect(540 - 30 * e_, y0 + dy - 6, 540 + 30 * e_, y0 + dy + 6), 6, 6)
            cv.drawRRect(r, paint(FUNDO_CARTAO, int(200 * clamp(igual)), "stroke", 6))
            cv.drawRRect(r, paint("#FFFFFF", int(255 * clamp(igual))))
    cv.restore()


# ------------------------------------------------------------------ rótulos
def chip(cv, s, x, y, cor, a, tam=36, esc=1.0):
    """Rótulo centrado em x (y = linha de base), fundo escuro opaco e borda na cor."""
    if a <= 0:
        return
    f = skia.Font(F_BLACK, tam); lw = f.measureText(s)
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 22, -tam * 1.05, lw / 2 + 22, tam * 0.34), 16, 16)
    cv.drawRRect(rr, paint("#000000", int(90 * a), blur=8))
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(235 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 3))
    cv.drawString(s, -lw / 2, 0, f, paint(cor, int(255 * a)))
    cv.restore()


def chip_pop(cv, s, x, y, cor, t, t0, tam=36, ate=None):
    if t < t0 or (ate is not None and t > ate + 0.3):
        return
    a = prog(t, t0, t0 + 0.12) * (1 - (prog(t, ate, ate + 0.3) if ate is not None else 0.0))
    chip(cv, s, x, y, cor, a, tam, esc=max(0.01, e_back(prog(t, t0, t0 + 0.3))))


# ------------------------------------------------------------------ contagem
def em_contagem(t, T):
    return T["cont"] <= t < T["resp"] - 0.12


def luz_de(t, T, letra):
    """Luz da contagem: alterna a cada 0,5 s (B, A, B, A: termina na opção que NÃO é a resposta) e APAGA nos
    últimos 0,2 s. (do piloto, rodada 2)"""
    k = t - T["cont"]
    if not 0 <= k < CONTAGEM:
        return 0.0
    fase = int(k / 0.5)
    if ("B", "A")[fase % 2] != letra:
        return 0.0
    return clamp((k - fase * 0.5) / 0.05) * (1 - prog(k, CONTAGEM - 0.2, CONTAGEM - 0.05))


def saida_final(t, T):
    """0 -> 1 ANTES de o cartão final entrar (T['manda'] - 0,15): nada sob a CTA."""
    return prog(t, T["manda"] - 0.55, T["manda"] - 0.18)


# ------------------------------------------------------------------ estados dos cartões
def v_b(t, T):
    return lerp(V_FASE, V_PIORA, e_inout(prog(t, T["aumentou"] + 0.05, T["aumentou"] + 0.75)))


def v_a(t, T):
    return lerp(V_FASE, 0.15, e_inout(prog(t, T["endireita"], T["sozinha"] + 0.9)))


def passo_a(t, T):
    """'andando bem': marca passo no lugar (um pé de cada vez), do 'andando' até o 'costuma'."""
    t0, t1 = T["andando"] - 0.05, T["costuma"] + 0.1
    if not t0 <= t < t1:
        return 0.0, 0.0
    u = (t - t0) / 0.30
    i = int(u); f = u - i
    alt = 30.0 * math.sin(math.pi * f) * (1 - prog(t, t1 - 0.2, t1))
    return (alt, 0.0) if i % 2 == 0 else (0.0, alt)


def alfa_cartoes(t, T):
    """(alfa A, alfa B): a resposta B deixa o A a 45%; 'E a A?' inverte; 'Na dúvida' traz os dois."""
    a_a, a_b = 1.0, 1.0
    k1 = prog(t, T["resp"], T["resp"] + 0.3)
    a_a = lerp(1.0, 0.45, k1)
    k2 = prog(t, T["a2"] - 0.1, T["a2"] + 0.25)
    a_a = lerp(a_a, 1.0, k2); a_b = lerp(1.0, 0.45, k2)
    k3 = prog(t, T["duvida"] - 0.1, T["duvida"] + 0.25)
    a_a = lerp(a_a, 1.0, k3); a_b = lerp(a_b, 1.0, k3)
    return a_a, a_b


def entrada(t, t0):
    k = prog(t, t0, t0 + 0.45)
    return e_back(k), clamp(k * 3)


def cartoes(cv, t, T):
    sai = saida_final(t, T)
    if sai >= 1:
        return
    a_a, a_b = alfa_cartoes(t, T)
    luz_a, luz_b = luz_de(t, T, "A"), luz_de(t, T, "B")
    tr_a = prog(t, T["mesma"] + 0.05, T["curva1"] + 0.45) if t < T["qual"] + 0.4 else 0.0
    tr_alfa = 1 - prog(t, T["qual"], T["qual"] + 0.35)
    inc = (1 - sai)
    rot_q = balanco(t, T["qual"], amp=1.6, dur=0.9)

    # -------------------------------------------------------------- A
    e_a, al_a = entrada(t, 0.05)
    cxa = (CART_A[0] + CART_A[2]) / 2
    va = v_a(t, T)
    cont_a = 0.0
    if t >= T["duas2"]:
        cont_a = prog(t, T["duas2"], T["duas2"] + 0.2) * (1 - prog(t, T["endireita"], T["endireita"] + 0.4))
    ig = prog(t, T["iguais"], T["iguais"] + 0.3) * (1 - prog(t, T["endireita"], T["endireita"] + 0.4))
    marca_a = prog(t, T["fase2"], T["fase2"] + 0.2) * (1 - prog(t, T["duvida"] - 0.1, T["duvida"] + 0.2))

    def desenho_a(cv):
        par(cv, cxa, va, va, t, passo=passo_a(t, T),
            contorno=((cont_a, "#FFFFFF", 4.5), (cont_a, "#FFFFFF", 4.5)),
            tracos=[(1, V_FASE, tr_a, tr_alfa)] if tr_a > 0 and tr_alfa > 0 else (), igual=ig)

    def rotulos_a(cv):
        chip_pop(cv, T_IDADE, cxa, 560, "#FFFFFF", t, T["meio"] - 0.05, tam=34, ate=T["duvida"] - 0.1)
        chip_pop(cv, T_IGUAIS, cxa, 632, "#FFFFFF", t, T["iguais"], tam=34, ate=T["fase2"] - 0.05)
        chip_pop(cv, T_FASE, cxa, 632, OURO, t, T["fase2"], tam=34, ate=T["duvida"] - 0.1)

    def astros_a(cv):
        sol(cv, CART_A[2] - 66, CART_A[1] + 66, 28, 1.0, 15 + 10 * math.sin(t * 0.8))

    pulso_a = bump(t, T["duas1"], 0.35) + bump(t, T["a1"], 0.35) + bump(t, T["a2"], 0.35)
    cartao(cv, t, CART_A, "A", COR_A, desenho_a, alfa=al_a * a_a * inc, esc=e_a, rot=rot_q, pulso=pulso_a,
           luz=luz_a, marca=OURO, marca_a=marca_a, dia=1.0, astros=astros_a, por_cima=rotulos_a)

    # -------------------------------------------------------------- B
    e_b, al_b = entrada(t, 0.3)
    cxb = (CART_B[0] + CART_B[2]) / 2
    vb = v_b(t, T)
    lado = prog(t, T["lado"] - 0.05, T["lado"] + 0.2) * (1 - prog(t, T["a2"] - 0.1, T["a2"] + 0.2))
    fant = prog(t, T["aumentou"] + 0.05, T["aumentou"] + 0.3) * (1 - prog(t, T["a2"] - 0.1, T["a2"] + 0.2))
    marca_b = prog(t, T["resp"], T["resp"] + 0.15) * (1 - prog(t, T["duvida"] - 0.1, T["duvida"] + 0.2))
    rev = e_back(prog(t, T["resp"], T["resp"] + 0.3)) * (1 - prog(t, T["a2"] - 0.1, T["a2"] + 0.3))

    def desenho_b(cv):
        par(cv, cxb, V_RETA, vb, t, contorno=((lado, "#FFFFFF", 3.5), (lado, COR_B, 6.0)),
            fantasma=V_FASE if fant > 0 else None, fant_a=fant,
            tracos=[(1, V_FASE, tr_a, tr_alfa)] if tr_a > 0 and tr_alfa > 0 else ())

    def rotulos_b(cv):
        chip_pop(cv, T_LADO, cxb, 540, COR_B, t, T["so"] - 0.05, tam=34, ate=T["duvida"] - 0.1)
        chip_pop(cv, T_AUMENTOU, cxb, 612, COR_B, t, T["aumentou"], tam=34, ate=T["duvida"] - 0.1)
        if t >= T["anos"] - 0.1:
            a = prog(t, T["anos"] - 0.1, T["anos"] + 0.1) * (1 - prog(t, T["duvida"] - 0.1, T["duvida"] + 0.2))
            f = skia.Font(F_BLACK, 26); lw = f.measureText(T_DEPOIS)
            rr = skia.RRect.MakeRectXY(skia.Rect(cxb - lw / 2 - 16, 630, cxb + lw / 2 + 16, 668), 18, 18)
            cv.drawRRect(rr, paint(FUNDO_CARTAO, int(225 * a)))
            cv.drawRRect(rr, paint("#FFFFFF", int(200 * a), "stroke", 2))
            cv.drawString(T_DEPOIS, cxb - lw / 2, 658, f, paint("#FFFFFF", int(255 * a)))

    def astros_b(cv):
        sol(cv, CART_B[2] - 66, CART_B[1] + 66, 28, 1.0, 15 + 10 * math.sin(t * 0.8 + 1))

    pulso_b = bump(t, T["criancas"], 0.35) + bump(t, T["b1"], 0.35) + bump(t, T["resp"], 0.35)
    cartao(cv, t, CART_B, "B", COR_B, desenho_b, alfa=al_b * a_b * inc, esc=e_b * (1 + 0.04 * rev),
           dy=-14 * rev, rot=rot_q, pulso=pulso_b, luz=luz_b, marca=COR_B, marca_a=marca_b, dia=1.0,
           astros=astros_b, por_cima=rotulos_b)
    brilhos_borda(cv, CART_A, t, T["fase2"])


def selo_duvida(cv, t, T):
    """'Na dúvida, avalie.': selo dourado sobre os dois cartões (na faixa livre entre o selo da série e os
    cartões), sem cobrir as pernas nem as letras."""
    if t < T["duvida"] - 0.05:
        return
    a = prog(t, T["duvida"] - 0.05, T["duvida"] + 0.1) * (1 - saida_final(t, T))
    if a <= 0:
        return
    esc = e_back(prog(t, T["duvida"] - 0.05, T["duvida"] + 0.3)) * (1 + 0.08 * bump(t, T["avalie"], 0.35))
    chip(cv, T_DUVIDA, CX, 318, OURO, a, tam=54, esc=max(0.01, esc))


# ------------------------------------------------------------------ capa, selo
def capa_jogo(cv, t, T, l1, l2):
    """Gancho de 2 linhas, cada linha pulsa quando é dita ('perna' / 'fase'). FICA até a resposta (é a
    pergunta do jogo) e sai para CIMA no 'B!', antes de o selo da série entrar."""
    sai = e_inout(prog(t, T["resp"], T["resp"] + 0.3))
    if sai >= 1:
        return
    a = 1 - sai
    cv.drawRect(skia.Rect(0, 0, W, 360), paint(BG_OUT, 255, shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, 360)], [C(BG_OUT, int(235 * a)), C(BG_OUT, 0)])))
    pulso = 1 + 0.025 * math.sin(t * 5)
    cv.save(); cv.translate(CX, 205 - 170 * sai); cv.scale(pulso, pulso)
    for y, s, cor, t0 in ((0, l1, "#FFFFFF", T["perna"]), (88, l2, OURO, T["fase1"])):
        e = 1 + 0.06 * bump(t, t0, 0.35)
        cv.save(); cv.translate(0, y - 28); cv.scale(e, e)
        texto(cv, s, 0, 28, F_BLACK, 78, cor, int(255 * a), contorno=10)
        cv.restore()
    cv.restore()


# ------------------------------------------------------------------ quadro
def pergunta_fixa(blocos, T):
    """O bloco da pergunta ('QUAL MERECE AVALIAÇÃO? A? OU B?'), esticado para ficar na tela durante a contagem."""
    for b in blocos:
        if any(abs(p["t"] - T["avaliacao1"]) < 1e-6 for p in b):
            ult = dict(b[-1], d=max(b[-1]["d"], T["resp"] - b[-1]["t"]))
            return b[:-1] + [ult]
    raise SystemExit("ERRO: bloco da pergunta não achado.")


def juntar_palpite(blocos):
    """Junta 'QUAL MERECE AVALIAÇÃO?' + 'A?' + 'OU B?' num bloco só do karaokê (nunca sobra uma letra
    sozinha em ouro antes da contagem — achado do leitor às cegas no piloto)."""
    out = []
    for b in blocos:
        if out and (b[0]["tok"] == "A?" and out[-1][-1]["tok"].lower() == "avaliação?"
                    or (out[-1][-1]["tok"] == "A?" and b[0]["tok"].lower() == "ou")):
            out[-1] = out[-1] + b
        else:
            out.append(list(b))
    if sum(1 for b in out if [p["tok"] for p in b][-3:] == ["A?", "Ou", "B?"]) != 1:
        raise SystemExit("ERRO: o karaokê devia ter 1 bloco '... A? OU B?'.")
    return out


def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    cartoes(cv, t, T)
    anel_contagem(cv, t, T["cont"])
    selo_duvida(cv, t, T)
    capa_jogo(cv, t, T, ep["gancho"][0], ep["gancho"][1])
    selo_serie(cv, prog(t, T["resp"] + 0.35, T["resp"] + 0.7) * (1 - saida_final(t, T)))
    # karaokê: a 1ª frase já é o gancho escrito (não duplica); na contagem a pergunta fica escrita
    kara = [] if em_contagem(t, T) else [b for b in blocos if b[-1]["t"] >= T["duas1"] - 0.05]
    interface(cv, t, T, kara, DESTAQUE)
    if em_contagem(t, T):
        a = prog(t, T["cont"], T["cont"] + 0.2)
        cv.saveLayer(None, _alfa(a)) if a < 1 else cv.save()
        legenda(cv, [T["_pergunta"]], t, DESTAQUE)
        cv.restore()


# ------------------------------------------------------------------ som
def sons(T):
    ev = [(0.05, "pop", 0.5), (0.30, "pop", 0.45),
          (T["perna"], "tick", 0.3), (T["fase1"], "shimmer", 0.3),
          (T["duas1"], "pop", 0.45), (T["criancas"], "pop", 0.45), (T["mesma"] + 0.05, "whoosh", 0.3),
          (T["curva1"], "shimmer", 0.35), (T["qual"], "whoosh", 0.25), (T["a1"], "pop", 0.6), (T["b1"], "pop", 0.6)]
    ev += [(T["cont"] + 0.5 * i, "tick" if i % 2 == 0 else "click", 0.75 if i % 2 == 0 else 1.0) for i in range(4)]
    ev += [(T["resp"], "thump", 0.65), (T["resp"] + 0.02, "pop", 0.5),
           (T["so"], "pop", 0.45), (T["lado"], "tick", 0.5), (T["aumentou"], "whoosh", 0.35),
           (T["aumentou"] + 0.05, "pop", 0.4), (T["anos"], "tick", 0.4),
           (T["a2"], "whoosh", 0.4), (T["a2"] + 0.05, "pop", 0.5), (T["meio"], "pop", 0.4),
           (T["duas2"], "tick", 0.5), (T["iguais"], "pop", 0.5)]
    pa = T["andando"] - 0.05
    k = 0
    while pa + 0.3 * k < T["costuma"]:
        ev.append((pa + 0.3 * k + 0.28, "click", 0.35)); k += 1
    ev += [(T["fase2"], "ding", 0.45), (T["endireita"], "shimmer", 0.35),
           (T["duvida"] - 0.05, "whoosh", 0.4), (T["avalie"], "pop", 0.55),
           (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return (0.0, T["perna"] + 0.3, T["criancas"] + 0.2, T["curva1"] + 0.4, T["b1"] + 0.2, T["cont"] + 1.2,
            T["resp"] + 0.35, T["lado"] + 0.3, T["aumentou"] + 0.8, T["anos"] + 0.3, T["a2"] + 0.3,
            T["meio"] + 0.3, T["iguais"] + 0.3, T["andando"] + 0.2, T["fase2"] + 0.3, T["sozinha"] + 0.6,
            T["duvida"] + 0.3, T["avalie"] + 0.3, T["manda"] + 0.8, T["total"] - 0.1)


_PONTA = re.compile(r"[.,:;!?—…]+$")


def preparar(ep, tmp):
    roteiro = "\n".join(ep["roteiro"])
    voz_bruta, palavras = _voz.narrar(roteiro, _voz.RITMO_COMO_FUNCIONA, os.path.join(tmp, "voz"))
    palavras = [dict(p, w=_PONTA.sub("", p["w"])) for p in palavras]   # "O:" / "B!" com pontuação colada
    voz_c, pal, tirado = comprimir(voz_bruta, palavras, respiro_cta=0.6)
    pal = alinhar(pal, roteiro)
    voz_c, pal, cont = inserir_contagem(voz_c, pal)
    T = ancoras_jogo(pal, ANCORAS)
    T["cont"] = cont
    ordem = ("duas1", "mesma", "curva1", "qual", "b1", "cont", "resp", "so", "lado", "aumentou", "anos", "a2",
             "meio", "duas2", "iguais", "andando", "costuma", "fase2", "endireita", "sozinha", "duvida", "avalie",
             "manda")
    if any(T[a] >= T[b] for a, b in zip(ordem, ordem[1:])):
        raise SystemExit("ERRO: ordem do jogo fora do roteiro.")
    return voz_c, pal, T, tirado


def render(ep, mp4, tmp, previa=False):
    voz_c, pal, T, tirado = preparar(ep, tmp)
    print(f"{ep['id']}: silêncio cortado {tirado:.2f}s | contagem em {T['cont']:.2f}s | duração final {T['total']:.2f}s")
    blocos = juntar_palpite(montar_blocos(pal))
    T["_pergunta"] = pergunta_fixa(blocos, T)

    def quadro_t(cv, t):
        quadro(cv, t, T, blocos, ep)

    if previa:
        return _previas(quadro_t, tempos_previa(T), tmp, ep["id"]), T["total"]
    wav = os.path.join(tmp, f"{ep['id']}_mix.wav")
    som.gravar_wav(wav, mixar_jogo(voz_c, T["total"], sons(T), [(T["cont"], T["cont"] + CONTAGEM)]))
    codificar(quadro_t, T["total"], wav, mp4)
    return mp4, T["total"]
