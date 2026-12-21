# -*- coding: utf-8 -*-
"""COMO FUNCIONA — torcicolo congênito do bebê ("CABEÇA SEMPRE DE LADO: / TORCICOLO NO BEBÊ?").

Mesmo estilo das cenas aprovadas (fundo azul-petróleo com partículas, dourado, rótulos em caixa opaca
com fio, carimbo, legenda karaokê, CTA com aviãozinho). Pedido do Dr.: bebê desenhado VESTIDO, sem
rosto realista; o músculo (esternocleidomastóideo) só ESQUEMÁTICO.
  * Bebê de DESENHO, busto de frente, no padrão do cf_andador/cf_cotovelo_baba: pele lisa e opaca no
    tom PELE, macacão verde-água com gola, proporção de bebê (ombros estreitos, cabeça grande e
    levemente oval) e SEM rosto (só orelhas e cabelo). Nada translúcido, nenhum osso, nenhum exame.
  * A cabeça E o pescoço inclinam de verdade (18 graus, girando na base do pescoço) desde o quadro 0:
    a orelha do lado do músculo curto desce para o ombro. Revisão do chat principal (21/12): com a
    cabeça redonda girando no alto do pescoço, a inclinação não se via. Um tracejado branco marca o
    meio e um tracejado âmbar, o eixo da cabeça; o arco liga os dois (a capa se entende sozinha).
  * Músculo = uma faixa âmbar (nunca vermelho) de trás da orelha até a base do pescoço, do lado para
    onde a cabeça inclina; do outro lado, a mesma faixa só em contorno marfim tracejado, para comparar.
    "Mais curto": dois traços de aperto na faixa. "Puxa": seta ao longo da faixa e a cabeça inclina
    um pouco mais. "Carocinho": um caroço oval na faixa com anel dourado.
  * Fisioterapia: a cabeça volta só EM PARTE em direção ao meio, devagar (sem "DEPOIS", sem brilho
    de sucesso, sem carimbo de resultado). Nenhum número de semanas ou de chance na tela.
  * Sinais de alerta (a parte mais importante): o bebê esmaece e entra um cartão âmbar com triângulo
    desenhado (a exclamação é forma, não texto), três linhas que entram na hora de cada palavra e o
    selo opaco PRONTO-SOCORRO, que fica até a CTA.
Âncoras (palavra -> o que dispara):
  inclinada: arco âmbar da inclinação + "CABEÇA INCLINADA" · lado: "SEMPRE PARA O MESMO LADO"
  pode: a capa sai · torcicolo: "TORCICOLO CONGÊNITO" no alto · músculo: a faixa acende e
  "MÚSCULO DO PESCOÇO" · curto: traços de aperto + "MAIS CURTO" · puxa: seta ao longo da faixa,
  a cabeça inclina mais, "PUXA A CABEÇA" · muitos: "EM MUITOS BEBÊS" · carocinho: caroço + rótulo
  "CAROCINHO" · quanto/cedo: "QUANTO MAIS CEDO" · fisioterapia: "FISIOTERAPIA" no alto e a cabeça
  começa a voltar em parte · resposta: "MELHOR COSTUMA SER A RESPOSTA" · cirurgia: "A MAIORIA NÃO
  PRECISA DE CIRURGIA" · apareceu: cartão de alerta · repente/febre/queda: cada linha · pronto:
  selo PRONTO-SOCORRO · manda: cartão final com a CTA.
A cena é PRESA ao roteiro pelas palavras-âncora (ANCORAS): roteiro sem elas = KeyError no render,
em vez de vídeo dessincronizado. Todo texto desenhado está em ep["tela"].
"""
import math

import skia

from .cf_alongamento import (F_BLACK, F_SEMI, OURO, OSSO_C, PELE, C, clamp, e_back, e_inout, e_out, fundo, lerp,
                             paint, prog, texto)
from .cf_comum import capa, fazer_render, interface, selo_como_funciona

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "inclinada": ("inclinada", 1, False), "lado": ("lado", 1, False), "pode": ("pode", 1, False),
    "torcicolo": ("torcicolo", 1, False), "musculo": ("músculo", 1, False), "curto": ("curto", 1, False),
    "puxa": ("puxa", 1, False), "muitos": ("muitos", 1, False), "carocinho": ("carocinho", 1, False),
    "quanto": ("quanto", 1, False), "cedo": ("cedo", 1, False), "fisioterapia": ("fisioterapia", 1, False),
    "resposta": ("resposta", 1, False), "maioria": ("maioria", 1, False), "cirurgia": ("cirurgia", 1, False),
    "apareceu": ("apareceu", 1, False), "repente": ("repente", 1, False), "febre": ("febre", 1, False),
    "queda": ("queda", 1, False), "pronto": ("pronto", 1, True), "manda": ("manda", 1, False),
}
DESTAQUE = {"cabeça", "inclinada", "lado", "torcicolo", "congênito", "músculo", "pescoço", "curto", "puxa",
            "carocinho", "cedo", "fisioterapia", "resposta", "maioria", "cirurgia", "repente", "febre",
            "queda", "pronto-socorro"}

# rótulos (todos estão em ep["tela"])
R_INCL, R_LADO = "CABEÇA INCLINADA", "SEMPRE PARA O MESMO LADO"
R_TORC, R_MUSC, R_CURTO, R_PUXA = "TORCICOLO CONGÊNITO", "MÚSCULO DO PESCOÇO", "MAIS CURTO", "PUXA A CABEÇA"
R_MUITOS, R_CAROCO = "EM MUITOS BEBÊS", "CAROCINHO"
R_FISIO, R_CEDO, R_RESP = "FISIOTERAPIA", "QUANTO MAIS CEDO", "MELHOR COSTUMA SER A RESPOSTA"
R_CIRURGIA = "A MAIORIA NÃO PRECISA DE CIRURGIA"
R_ALERTA = ("APARECEU DE REPENTE", "COM FEBRE", "DEPOIS DE UMA QUEDA")
R_PS = "PRONTO-SOCORRO"
R_ILUSTR = "desenho ilustrativo"

# ------------------------------------------------------------------ paleta (= cf_andador)
FUNDO_CARTAO = "#0B1824"
AZUL = "#9CC9FF"
AMBAR, AMBAR_ESC, AMBAR_CL = "#FFA53A", "#C46F12", "#FFD08A"
PELE_CL, PELE_ESC, PELE_LINHA = "#F7CDB8", "#DA987E", "#B9765E"
ROUPA, ROUPA_CL, ROUPA_ESC, ROUPA_LINHA = "#6FC7B1", "#9EE0CF", "#3F9A85", "#2C7464"
CABELO = "#4A3426"
TONS_PELE = (PELE_ESC, PELE, PELE_CL, PELE, PELE_ESC)
TONS_ROUPA = (ROUPA_ESC, ROUPA, ROUPA_CL, ROUPA, ROUPA_ESC)

# geometria do bebê (tela 1080 x 1920)
PX, PY = 540.0, 850.0              # pivô da inclinação: BASE do pescoço (cabeça e pescoço inclinam juntos)
R_CAB, RY_CAB = 150.0, 162.0       # cabeça de bebê: grande em relação aos ombros, levemente oval
CAB_Y = -205.0                     # centro da cabeça em relação ao pivô
BASE_ESQ, BASE_DIR = (514.0, 872.0), (566.0, 872.0)     # base do pescoço / esterno (onde a faixa prende)
MAST = (-138.0, -170.0)            # atrás da orelha (local, em relação ao pivô; lado esquerdo da tela)
S1, S2, S3 = 1030, 1110, 1190      # linhas de base dos rótulos de baixo (acima da legenda)


# ------------------------------------------------------------------ utilidades (as mesmas do cf_andador/cf_quadril_bebe)
def camada(cv, a):
    if a >= 0.999:
        cv.save(); return
    p = skia.Paint(); p.setAlphaf(clamp(a)); cv.saveLayer(None, p)


def janela(t, t0, t1, d_in=0.25, d_out=0.3):
    return prog(t, t0, t0 + d_in) * (1 - prog(t, t1, t1 + d_out))


def _pele(cv, pth, p0, p1, a, tons=TONS_PELE, linha=3.0, cor_linha=PELE_LINHA):
    sh = skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [C(c) for c in tons],
                                        [0.0, 0.22, 0.5, 0.78, 1.0])
    cv.drawPath(pth, paint(tons[1], int(255 * a), shader=sh))
    if linha:
        cv.drawPath(pth, paint(cor_linha, int(230 * a), "stroke", linha))


def ponta(cv, x, y, ang, tam, cor, a):
    p = skia.Path()
    p.moveTo(x + tam * math.cos(ang), y + tam * math.sin(ang))
    p.lineTo(x + tam * 0.75 * math.cos(ang + 2.45), y + tam * 0.75 * math.sin(ang + 2.45))
    p.lineTo(x + tam * 0.75 * math.cos(ang - 2.45), y + tam * 0.75 * math.sin(ang - 2.45))
    p.close()
    cv.drawPath(p, paint(cor, int(255 * a)))


def seta_pts(cv, pts, cor, a, larg=7, tam=22):
    if a <= 0 or len(pts) < 2:
        return
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    cv.drawPath(p, paint(cor, int(90 * a), "stroke", larg + 8, blur=6))
    cv.drawPath(p, paint(cor, int(255 * a), "stroke", larg))
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ponta(cv, x1, y1, math.atan2(y1 - y0, x1 - x0), tam, cor, a)


def chip(cv, s, x, y, cor, a, tam=40, borda=None, fundo_cor=FUNDO_CARTAO):
    """Rótulo em caixa opaca centrado em x; y = linha de base."""
    if a <= 0:
        return
    f = skia.Font(F_BLACK, tam); lw = f.measureText(s)
    rr = skia.RRect.MakeRectXY(skia.Rect(x - lw / 2 - 24, y - tam * 1.05, x + lw / 2 + 24, y + tam * 0.34), 16, 16)
    cv.drawRRect(rr, paint(fundo_cor, int(228 * a)))
    cv.drawRRect(rr, paint(borda or cor, int(255 * a), "stroke", 3))
    cv.drawString(s, x - lw / 2, y, f, paint(cor, int(255 * a)))


def rotulo_fio(cv, s, cx, y, xa, ya, cor, a, tam=40):
    """Caixa opaca centrada em cx com um fio que sai do ponto (xa, ya) e chega no topo da caixa."""
    if a <= 0:
        return
    f = skia.Font(F_BLACK, tam); lw = f.measureText(s)
    topo = y - tam * 1.05
    cv.drawLine(xa, ya, cx, topo, paint(cor, int(210 * a), "stroke", 2.5))
    cv.drawCircle(xa, ya, 7, paint(cor, int(255 * a)))
    chip(cv, s, cx, y, cor, a, tam=tam)


# ------------------------------------------------------------------ estado da cabeça
INCL_0, INCL_PUXA, INCL_FISIO = 18.0, 22.0, 10.0      # graus (positivo = inclina para a ESQUERDA da tela)


def inclinacao(t, T):
    g = INCL_0
    g = lerp(g, INCL_PUXA, e_inout(prog(t, T["puxa"], T["puxa"] + 0.6)))
    g = lerp(g, INCL_FISIO, e_inout(prog(t, T["fisioterapia"], T["resposta"] + 1.2)))   # volta só EM PARTE
    return g


def na_cabeca(g, lx, ly):
    """Ponto local da cabeça (relativo ao pivô) -> tela, com a cabeça inclinada `g` graus."""
    r = math.radians(-g)
    return PX + lx * math.cos(r) - ly * math.sin(r), PY + lx * math.sin(r) + ly * math.cos(r)


# ------------------------------------------------------------------ o bebê
def _macacao():
    """Ombros ESTREITOS de bebê (o macacão é bem mais estreito que no adulto; a cabeça domina)."""
    p = skia.Path()
    p.moveTo(486, 846)
    p.cubicTo(440, 852, 382, 862, 362, 902)
    p.cubicTo(344, 942, 340, 1040, 342, 1110)
    p.lineTo(738, 1110)
    p.cubicTo(740, 1040, 736, 942, 718, 902)
    p.cubicTo(698, 862, 640, 852, 594, 846)
    p.cubicTo(576, 884, 504, 884, 486, 846)
    p.close()
    return p


def _pescoco():
    """Pescoço curto (local, em relação ao pivô): inclina junto com a cabeça; a base fica sob a gola."""
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-54, -96, 54, 34), 30, 30)); return p


MACACAO, PESCOCO = _macacao(), _pescoco()


def corpo(cv, g):
    """Pescoço (inclinado) + ombros com macacão; o busto se dissolve embaixo (camada própria)."""
    cv.saveLayer(skia.Rect(150, 600, 930, 1130), None)
    cv.save(); cv.translate(PX, PY); cv.rotate(-g)
    _pele(cv, PESCOCO, (-56, 0), (56, 0), 1.0)
    cv.restore()
    cv.drawPath(MACACAO, paint("#000000", 70, blur=12))
    sh_y = skia.GradientShader.MakeLinear([skia.Point(0, 1000), skia.Point(0, 1112)],
                                          [C("#000000", 0), C("#000000", 255)])
    _pele(cv, MACACAO, (338, 0), (742, 0), 1.0, tons=TONS_ROUPA, cor_linha=ROUPA_LINHA)
    gola = skia.Path(); gola.moveTo(478, 844); gola.cubicTo(504, 896, 576, 896, 602, 844)
    cv.drawPath(gola, paint(ROUPA_CL, 255, "stroke", 12))
    cv.drawPath(gola, paint(ROUPA_LINHA, 200, "stroke", 2.5))
    for yy in (950, 1010):                                           # botõezinhos
        cv.drawCircle(540, yy, 7, paint(ROUPA_CL)); cv.drawCircle(540, yy, 7, paint(ROUPA_LINHA, 200, "stroke", 2))
    m = paint("#000000", 255, shader=sh_y); m.setBlendMode(skia.BlendMode.kDstOut)   # o busto some embaixo
    cv.drawRect(skia.Rect(150, 1000, 930, 1130), m)
    cv.restore()


def cabeca(cv, g):
    """Cabeça grande e levemente oval, SEM rosto (orelhas e cabelo), inclinada `g` graus em torno da base do
    pescoço: a orelha da esquerda da tela DESCE para o ombro, a da direita sobe."""
    cv.save(); cv.translate(PX, PY); cv.rotate(-g); cv.translate(0, CAB_Y)
    for s in (-1, 1):
        orl = skia.Path(); orl.addOval(skia.Rect(s * R_CAB - 18, -30, s * R_CAB + 18, 30))
        _pele(cv, orl, (s * R_CAB - 19, 0), (s * R_CAB + 19, 0), 1.0, linha=2.4)
        cv.drawArc(skia.Rect(s * R_CAB - 9, -16, s * R_CAB + 9, 16), 90 - s * 90 - 60, 120, False,
                   paint(PELE_LINHA, 170, "stroke", 2.4))
    cab = skia.Path(); cab.addOval(skia.Rect(-R_CAB, -RY_CAB, R_CAB, RY_CAB))
    cv.drawOval(skia.Rect(-R_CAB + 4, -RY_CAB + 8, R_CAB + 4, RY_CAB + 8), paint("#000000", 60, blur=10))
    _pele(cv, cab, (-R_CAB, 0), (R_CAB, 0), 1.0)
    cv.save(); cv.clipPath(cab, skia.ClipOp.kIntersect, True)
    cv.drawOval(skia.Rect(-132, -190, 132, -88), paint(CABELO))
    cv.restore()
    top = skia.Path(); top.moveTo(-8, -158)
    top.cubicTo(-6, -204, 44, -200, 36, -174); top.cubicTo(32, -160, 12, -166, 18, -180)
    cv.drawPath(top, paint(CABELO, 255, "stroke", 9))
    cv.restore()


def faixa_pts(g, lado=-1, encurta=0.0, n=18):
    """Pontos da faixa do músculo: de trás da orelha até a base do pescoço do lado `lado` (-1 = esquerda)."""
    x0, y0 = na_cabeca(g, abs(MAST[0]) * lado, MAST[1])
    x1, y1 = BASE_ESQ if lado == -1 else BASE_DIR
    # leve curva para fora do pescoço
    mx, my = (x0 + x1) / 2 + lado * (14 - 8 * encurta), (y0 + y1) / 2
    return [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u * u * x1,
             (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u * u * y1) for u in (k / n for k in range(n + 1))]


def _caminho(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    return p


def musculos(cv, t, T, g, a_base):
    """Faixa âmbar do lado curto (esquerda da tela) e contorno tracejado do outro lado."""
    a = prog(t, T["musculo"] - 0.05, T["musculo"] + 0.3) * a_base
    if a <= 0:
        return
    # lado normal: só contorno marfim tracejado
    pd = paint(OSSO_C, int(170 * a), "stroke", 4); pd.setPathEffect(skia.DashPathEffect.Make([14, 10], 0))
    cv.drawPath(_caminho(faixa_pts(g, 1)), pd)
    # lado curto: faixa âmbar
    enc = prog(t, T["curto"], T["curto"] + 0.4)
    pts = faixa_pts(g, -1, enc)
    p = _caminho(pts)
    pulso = 0.5 + 0.5 * math.sin((t - T["musculo"]) * 6) if t < T["muitos"] else 0.0
    cv.drawPath(p, paint(AMBAR, int((90 + 60 * pulso) * a), "stroke", 40, blur=10))
    pp = paint(AMBAR_ESC, int(255 * a), "stroke", 30); pp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(p, pp)
    pp = paint(AMBAR, int(255 * a), "stroke", 22); pp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(p, pp)
    for k in (0.3, 0.5, 0.7):                                        # estrias esquemáticas
        i = int(k * (len(pts) - 1)); (xa, ya), (xb, yb) = pts[i - 1], pts[i + 1]
        L = math.hypot(xb - xa, yb - ya) or 1; nx, ny = -(yb - ya) / L, (xb - xa) / L
        cv.drawLine(pts[i][0] - nx * 7, pts[i][1] - ny * 7, pts[i][0] + nx * 7, pts[i][1] + ny * 7,
                    paint(AMBAR_CL, int(200 * a), "stroke", 2.5))
    # "mais curto": dois traços de aperto apontando para o meio da faixa
    ka = janela(t, T["curto"], T["muitos"] - 0.3, 0.25, 0.3) * a_base
    if ka > 0:
        for u, sgn in ((0.12, 1), (0.88, -1)):
            i = int(u * (len(pts) - 1)); (x, y) = pts[i]
            j = min(len(pts) - 1, i + 1) if sgn > 0 else max(0, i - 1)
            ang = math.atan2(pts[j][1] - y, pts[j][0] - x)
            osc = 6 * math.sin((t - T["curto"]) * 7)
            seta_pts(cv, [(x - 46 * math.cos(ang) - osc * math.cos(ang), y - 46 * math.sin(ang) - osc * math.sin(ang)),
                          (x - 8 * math.cos(ang), y - 8 * math.sin(ang))], OURO, ka, larg=5, tam=16)
    # "puxa": seta ao longo da faixa, de cima (cabeça) para baixo (base do pescoço)
    kp = janela(t, T["puxa"] - 0.05, T["muitos"] - 0.3, 0.2, 0.3) * a_base
    if kp > 0:
        cresce = e_out(prog(t, T["puxa"] - 0.05, T["puxa"] + 0.5))
        desl = [(x - 46, y - 6) for x, y in pts]
        seta_pts(cv, desl[2:2 + max(2, int((len(desl) - 4) * cresce))], OURO, kp, larg=6, tam=22)
    # carocinho: caroço oval no meio da faixa
    kc = e_back(prog(t, T["carocinho"] - 0.1, T["carocinho"] + 0.35))
    if kc > 0:
        x, y = pts[len(pts) // 2]
        ac = clamp(kc * 1.5) * a_base
        anel = 0.5 + 0.5 * math.sin((t - T["carocinho"]) * 5)
        cv.drawCircle(x, y, 38 + 6 * anel, paint(OURO, int(110 * ac), "stroke", 10, blur=8))
        cv.drawCircle(x, y, 36 + 4 * anel, paint(OURO, int(255 * ac), "stroke", 4))
        cv.save(); cv.translate(x, y); cv.rotate(-60); cv.scale(kc, kc)
        r = skia.Rect(-20, -14, 20, 14)
        cv.drawOval(r, paint(AMBAR_ESC, int(255 * ac)))
        cv.drawOval(skia.Rect(-16, -11, 14, 9), paint(AMBAR_CL, int(255 * ac)))
        cv.restore()


def arco_inclinacao(cv, t, T, g):
    """Linha do meio tracejada + arco âmbar da inclinação."""
    a = (1 - prog(t, T["apareceu"] - 0.3, T["apareceu"]))
    if a <= 0:
        return
    pd = paint("#FFFFFF", int(120 * a), "stroke", 3.5); pd.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
    cv.drawLine(PX, PY + 10, PX, PY + CAB_Y - RY_CAB - 70, pd)
    # eixo da cabeça (tracejado âmbar), inclinado junto: o ângulo entre os dois tracejados É a inclinação
    pe = paint(AMBAR, int(200 * a), "stroke", 4); pe.setPathEffect(skia.DashPathEffect.Make([16, 12], 0))
    cv.drawLine(*na_cabeca(g, 0, -40), *na_cabeca(g, 0, CAB_Y - RY_CAB - 70), pe)
    r = -CAB_Y + RY_CAB + 55                                          # o arco passa acima da cabeça
    pts = [(PX + r * math.cos(math.radians(-90 - g * k / 16)), PY + r * math.sin(math.radians(-90 - g * k / 16)))
           for k in range(17)]
    pulso = 1 + 0.3 * math.sin(t * 6) * prog(t, T["inclinada"], T["inclinada"] + 0.2) * (1 - prog(t, T["pode"], T["pode"] + 0.3))
    seta_pts(cv, pts, AMBAR, a, larg=8 * pulso, tam=26)


# ------------------------------------------------------------------ rótulos
def rotulos(cv, t, T, g):
    fim_a = T["pode"] - 0.1
    chip(cv, R_INCL, 540, S2, AMBAR, janela(t, T["inclinada"], fim_a, 0.25, 0.3), tam=42)
    chip(cv, R_LADO, 540, S3, "#FFFFFF", janela(t, T["lado"], fim_a, 0.25, 0.3), tam=40, borda=AMBAR)

    k = e_back(prog(t, T["torcicolo"] - 0.05, T["torcicolo"] + 0.4))
    a_t = clamp(k * 1.5) * (1 - prog(t, T["fisioterapia"] - 0.4, T["fisioterapia"] - 0.1))
    cv.save(); cv.translate(540, 312); cv.scale(lerp(0.75, 1.0, k), lerp(0.75, 1.0, k))
    chip(cv, R_TORC, 0, 0, OURO, a_t, tam=52)
    cv.restore()

    pts = faixa_pts(g, -1)
    xm, ym = pts[len(pts) // 2]
    fim_b = T["muitos"] - 0.25
    rotulo_fio(cv, R_MUSC, 560, S1 + 0, xm, ym, AMBAR, janela(t, T["musculo"] + 0.1, fim_b, 0.25, 0.3))
    chip(cv, R_CURTO, 540, S2, "#FFFFFF", janela(t, T["curto"], fim_b, 0.25, 0.3), tam=40, borda=AMBAR)
    chip(cv, R_PUXA, 540, S3, "#FFFFFF", janela(t, T["puxa"], fim_b, 0.25, 0.3), tam=40, borda=OURO)

    fim_c = T["quanto"] - 0.2
    chip(cv, R_MUITOS, 540, S2, "#FFFFFF", janela(t, T["muitos"], fim_c, 0.25, 0.3), tam=40, borda=AZUL)
    rotulo_fio(cv, R_CAROCO, 250, S1, xm, ym, OURO, janela(t, T["carocinho"] + 0.1, fim_c, 0.25, 0.3), tam=44)

    k = e_back(prog(t, T["fisioterapia"] - 0.05, T["fisioterapia"] + 0.4))
    a_f = clamp(k * 1.5) * (1 - prog(t, T["apareceu"] - 0.35, T["apareceu"] - 0.05))
    cv.save(); cv.translate(540, 312); cv.scale(lerp(0.75, 1.0, k), lerp(0.75, 1.0, k))
    chip(cv, R_FISIO, 0, 0, AZUL, a_f, tam=52)
    cv.restore()
    fim_d = T["cirurgia"] - 0.25
    chip(cv, R_CEDO, 540, S2, OURO, janela(t, T["cedo"] - 0.1, fim_d, 0.25, 0.3), tam=42)
    chip(cv, R_RESP, 540, S3, "#FFFFFF", janela(t, T["resposta"] - 0.1, fim_d, 0.25, 0.3), tam=38, borda=AZUL)
    kc = e_out(prog(t, T["cirurgia"] - 0.05, T["cirurgia"] + 0.4))
    chip(cv, R_CIRURGIA, 540 + 60 * (1 - kc), S3 - 30, "#FFFFFF",
         kc * (1 - prog(t, T["apareceu"] - 0.35, T["apareceu"] - 0.05)), tam=40, borda=OURO)

    # "desenho ilustrativo" discreto enquanto o bebê aparece (depois que a capa sai)
    a_i = janela(t, T["pode"], T["apareceu"] - 0.3, 0.4, 0.3)
    if a_i > 0:
        f = skia.Font(F_SEMI, 26); lw = f.measureText(R_ILUSTR)
        cv.drawString(R_ILUSTR, 1040 - lw, 392, f, paint("#FFFFFF", int(150 * a_i)))


# ------------------------------------------------------------------ sinais de alerta
def triangulo(cv, x, y, tam, a):
    """Triângulo âmbar com exclamação DESENHADA (forma, não texto)."""
    p = skia.Path()
    p.moveTo(x, y - tam); p.lineTo(x + tam * 1.1, y + tam * 0.8); p.lineTo(x - tam * 1.1, y + tam * 0.8); p.close()
    pf = paint(AMBAR, int(255 * a)); pf.setPathEffect(skia.CornerPathEffect.Make(14))
    cv.drawPath(p, paint(AMBAR, int(120 * a), blur=14))
    cv.drawPath(p, pf)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - 8, y - tam * 0.45, x + 8, y + tam * 0.28), 7, 7),
                 paint(FUNDO_CARTAO, int(255 * a)))
    cv.drawCircle(x, y + tam * 0.52, 9, paint(FUNDO_CARTAO, int(255 * a)))


def alerta(cv, t, T):
    t0 = T["apareceu"] - 0.15
    if t < t0:
        return
    k = e_out(prog(t, t0, t0 + 0.4))
    a = clamp(k * 1.5) * (1 - prog(t, T["manda"] - 0.3, T["manda"] - 0.05))
    if a <= 0:
        return
    camada(cv, a)
    cv.translate(0, 80 * (1 - k))
    rr = skia.RRect.MakeRectXY(skia.Rect(90, 300, 990, 1220), 34, 34)
    cv.drawRRect(rr, paint("#000000", 110, blur=20))
    cv.drawRRect(rr, paint(FUNDO_CARTAO, 240))
    cv.drawRRect(rr, paint(AMBAR, 255, "stroke", 5))
    trem = 0.0
    kt = t - T["apareceu"]
    if 0 <= kt < 0.4:
        trem = 6 * math.sin(kt * 60) * (1 - kt / 0.4)
    triangulo(cv, 540 + trem, 420, 70, 1.0)
    for i, (chave, s) in enumerate(zip(("repente", "febre", "queda"), R_ALERTA)):
        y = 620 + i * 130
        kk = e_out(prog(t, T[chave] - 0.08, T[chave] + 0.3))
        if kk <= 0:
            cv.drawCircle(160, y - 16, 14, paint(AMBAR, 90, "stroke", 3))
            continue
        cv.drawCircle(160, y - 16, 14 + 4 * (1 - kk), paint(AMBAR, 255))
        texto(cv, s, 210 + 40 * (1 - kk), y, F_BLACK, 56, "#FFFFFF", int(255 * kk), centro=False)
    # selo opaco PRONTO-SOCORRO (fica até a CTA)
    kp = t - T["pronto"]
    if kp >= 0:
        esc = lerp(1.7, 1.0, e_out(clamp(kp / 0.18))); ap = clamp(kp / 0.08)
        cv.save(); cv.translate(540, 1080); cv.rotate(-4); cv.scale(esc, esc)
        f = skia.Font(F_BLACK, 82); lw = f.measureText(R_PS)
        r = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 34, -84, lw / 2 + 34, 34), 16, 16)
        cv.drawRRect(r, paint(AMBAR, int(120 * ap), blur=18))
        cv.drawRRect(r, paint(AMBAR, int(255 * ap)))
        cv.drawRRect(r, paint(AMBAR_CL, int(255 * ap), "stroke", 4))
        cv.drawString(R_PS, -lw / 2, 0, f, paint(FUNDO_CARTAO, int(255 * ap)))
        cv.restore()
    cv.restore()


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    g = inclinacao(t, T)
    a_bebe = 1 - 0.8 * prog(t, T["apareceu"] - 0.3, T["apareceu"] + 0.1)
    a_bebe *= 1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.05)
    if a_bebe > 0:
        camada(cv, a_bebe)
        corpo(cv, g)
        cabeca(cv, g)
        arco_inclinacao(cv, t, T, g)
        musculos(cv, t, T, g, 1.0 - prog(t, T["apareceu"] - 0.3, T["apareceu"]))
        cv.restore()
    rotulos(cv, t, T, g)
    alerta(cv, t, T)

    capa(cv, t, T["pode"] - 0.1, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["pode"] + 0.3, T["pode"] + 0.7) * (1 - prog(t, T["torcicolo"] - 0.3, T["torcicolo"] - 0.05)))
    interface(cv, t, T, blocos, DESTAQUE)


def sons(T):
    return [(0.05, "whoosh", 0.35), (T["inclinada"], "whoosh", 0.35), (T["lado"], "pop", 0.4),
            (T["pode"], "whoosh", 0.4), (T["torcicolo"], "pop", 0.5), (T["musculo"], "shimmer", 0.4),
            (T["curto"], "pop", 0.35), (T["puxa"], "whoosh", 0.4), (T["muitos"], "whoosh", 0.3),
            (T["carocinho"], "ping", 0.5), (T["quanto"], "whoosh", 0.3), (T["fisioterapia"], "pop", 0.45),
            (T["resposta"], "whoosh", 0.25), (T["cirurgia"], "ding", 0.5),
            (T["apareceu"] - 0.15, "whoosh", 0.5), (T["apareceu"], "thump", 0.6),
            (T["repente"], "pop", 0.45), (T["febre"], "pop", 0.45), (T["queda"], "pop", 0.45),
            (T["pronto"] - 0.02, "thump", 0.9), (T["manda"] + 0.05, "whoosh", 0.5)]


def tempos_previa(T):
    return (0.0, T["lado"] + 0.6, T["torcicolo"] + 0.6, T["curto"] + 0.5, T["puxa"] + 0.6,
            T["carocinho"] + 0.6, T["cedo"] + 0.5, T["resposta"] + 0.6, T["cirurgia"] + 0.7,
            T["febre"] + 0.4, T["pronto"] + 0.8, T["manda"] + 1.6)


render = fazer_render(quadro, ANCORAS, sons, tempos_previa)
