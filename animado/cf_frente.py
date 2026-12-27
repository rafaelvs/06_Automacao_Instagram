# -*- coding: utf-8 -*-
"""Interface da FRENTE NOVA: gancho de 2 linhas que sempre cabe na margem e legenda mais alta. A identificação é a
linha única da casa (animado/base.rodape_cfm e cartao_id, 27/12/2026)."""
import math

import skia

from .base import cartao_id, rodape_cfm
from .cf_alongamento import BG_OUT, C, CX, F_BLACK, H, OURO, W, aviao, e_inout, larg_texto, paint, prog, texto
from .cf_comum import legenda


def cabe(s, fonte, tam, larg_max):
    """Tamanho de fonte que faz `s` caber em `larg_max` (o Roboto do runner e a Segoe do Windows têm larguras diferentes)."""
    w = larg_texto(s, fonte, tam)
    return tam if w <= larg_max else tam * larg_max / w


def capa_frente(cv, t, t_sai, linha1, linha2):
    """Gancho de 2 linhas do COMO FUNCIONA, com as linhas sempre dentro da margem (940 px, já com o pulso)."""
    sai = e_inout(prog(t, t_sai, t_sai + 0.5))
    if sai >= 1:
        return
    a = 1 - sai
    cv.drawRect(skia.Rect(0, 0, W, 360), paint(BG_OUT, 255, shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, 360)], [C(BG_OUT, int(235 * a)), C(BG_OUT, 0)])))
    pulso = 1 + 0.02 * math.sin(t * 5); tam = min(cabe(linha1, F_BLACK, 78, 940), cabe(linha2, F_BLACK, 78, 940))
    cv.save(); cv.translate(CX, 205 - 60 * sai); cv.scale(pulso, pulso)
    texto(cv, linha1, 0, 0, F_BLACK, tam, "#FFFFFF", int(255 * a), contorno=10)
    texto(cv, linha2, 0, 88, F_BLACK, tam, OURO, int(255 * a), contorno=10)
    cv.restore()


def interface_frente(cv, t, T, blocos, destaque, nota="", y_legenda=1395):
    """Mesma interface do COMO FUNCIONA (legenda karaokê, cartão final, aviãozinho), com a identificação da casa."""
    t_cta = T["manda"] - 0.15
    rodape_cfm(cv, t, t_cta)
    if t < t_cta:
        legenda(cv, blocos, t, destaque, y_base=y_legenda)
        return
    a = prog(t, t_cta, t_cta + 0.35)
    cv.drawRect(skia.Rect(0, 0, W, H), paint(BG_OUT, int(175 * a)))
    if t >= T["manda"] - 0.02:                    # antes disso o bloco ainda é o da fala anterior: não sobe para o centro
        legenda(cv, blocos, t, destaque, y_base=700, tam=92)
    aviao(cv, t, T["manda"] + 0.2)
    cartao_id(cv, a, y=1018, nota=nota)
