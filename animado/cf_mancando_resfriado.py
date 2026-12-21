# -*- coding: utf-8 -*-
"""COMO FUNCIONA — criança que acorda mancando depois de um resfriado ("ACORDOU MANCANDO / DEPOIS DE UM
RESFRIADO?"): sinovite transitória do quadril e os sinais que mandam ao pronto-socorro.

Mesmo estilo das cenas aprovadas (fundo azul-petróleo, marfim, dourado, rótulos opacos, carimbo, checklist,
calendário sem número, legenda karaokê, CTA com aviãozinho). Reaproveita por import as pernas de desenho que
andam mancando na esteira (cf_crianca_mancando) e o encaixe ESQUEMÁTICO do quadril — concha marfim e haste com
bola (cf_quadril_bebe). O que cada palavra-âncora dispara:
  * quadro 0: o gancho e as pernas andando no lugar, mancando (apoio curto de um lado, pegadas com espaçamento
    desigual e clique de passo curto-longo).
  * "dias": um calendário sem número vira folhas; "resfriado": uma caixinha de lenço de papel.
  * "pode" (1º): as pernas vão para a esquerda; "inflamação": abre uma LUPA à direita com o encaixe esquemático
    (desenho ilustrativo), contorno âmbar = inflamação; "quadril": um círculo tracejado no quadril das pernas
    liga-se à lupa (rótulo QUADRIL) e entra o nome, SINOVITE TRANSITÓRIA. A faixa etária NÃO vai para a tela
    (nota do Dr.).
  * "líquido": líquido azul-claro enche a folga do encaixe e empurra a bola um pouco para fora, a cápsula
    incha; "dói": faísca ÂMBAR (não vermelha) junto do quadril e o rótulo DÓI PARA APOIAR.
  * "costuma": COSTUMA MELHORAR; o líquido escoa devagar e a bola volta ao lugar SEM clique (clique no quadril
    não é o que se quer ensinar); "semanas": calendário vira devagar; "repouso": as pernas PARAM e se
    marcam os checks REPOUSO e ACOMPANHAMENTO.
  * "mas": tudo o que é da parte boa sai, o fundo escurece; "febre": termômetro sem número + FEBRE num
    cartão de contorno vermelho; "pisar": a perna que manca SOBE e não desce mais, uma pegada VAZIA
    tracejada pulsa no chão + NÃO CONSEGUE PISAR; "pronto-socorro": carimbo vermelho que FICA até a CTA;
    o calendário vira e, no "mesmo", freia e PARA com o círculo à mão + NO MESMO DIA.
  * "pode" (2º) / "infecção": INFECÇÃO NA ARTICULAÇÃO e o círculo do quadril volta em VERMELHO pulsante;
    "espera": carimbo NÃO ESPERA.
  * Criança vestida (shorts), nada de osso realista, exame, sangue ou rosto; vermelho só no alarme.
A cena é PRESA ao roteiro pelas palavras-âncora (ANCORAS): roteiro sem elas = KeyError no render, em vez
de vídeo dessincronizado.
"""
import math

import skia

from .cf_alongamento import (F_BLACK, F_REG, OSSO_B, OSSO_C, OSSO_L, OURO, VERMELHO, H, W, C, clamp, e_back,
                             e_inout, e_out, fundo, lerp, paint, prog, texto)
from .cf_comum import capa, fazer_render, interface, selo_como_funciona
from .cf_crianca_mancando import (AZUL_CL, F_FRENTE, FUNDO_CARTAO, FUNDO_CHAO, GY, HX0, HY0, LANE_MAN, LANE_SAO,
                                  LARANJA, P_CICLO, PEG_VAZIA_X, S0_MAN, SD_MAN, SD_SAO, VEL, Y_CHAO, _alfa, _c,
                                  calendario_parado, carimbo_cor, chip, pe_no_ciclo, pegada, pernas, termometro,
                                  viradas_cal)
from .cf_fratura_cola import calendario
from .cf_quadril_bebe import BOCA, CONCHA, CORTE, INCL, _femur, caixa_check

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "acordou": ("acordou", 1, False), "dias": ("dias", 1, False), "resfriado": ("resfriado", 1, False),
    "pode1": ("pode", 1, False), "inflamacao": ("inflamação", 1, False), "quadril": ("quadril", 1, False),
    "liquido": ("líquido", 1, False), "doi": ("dói", 1, False), "apoiar": ("apoiar", 1, False),
    "costuma": ("costuma", 1, False), "semanas": ("semanas", 1, False), "repouso": ("repouso", 1, False),
    "acompanhamento": ("acompanhamento", 1, False), "mas": ("mas", 1, False), "febre": ("febre", 1, False),
    "pisar": ("pisar", 1, False), "pronto": ("pronto", 1, True), "mesmo": ("mesmo", 1, False),
    "pode2": ("pode", 2, False), "infeccao": ("infecção", 1, False), "espera": ("espera", 1, False),
    "manda": ("manda", 1, False),
}
DESTAQUE = {"mancando", "resfriado", "inflamação", "passageira", "quadril", "líquido", "dói", "apoiar",
            "melhorar", "repouso", "acompanhamento", "febre", "pisar", "nenhum", "pronto-socorro", "mesmo", "dia",
            "infecção", "espera"}

LIQ = "#6CC4F7"                          # o líquido (azul-claro: nada que lembre sangue ou pus)
AMBAR = "#FFB547"

# câmera: perto e no centro na 1ª frase; da 2ª em diante, à esquerda (a lupa e os rótulos ficam à direita)
LENTE_X, LENTE_Y, LENTE_R = 800, 735, 150
ENC_ESC = 0.64
ROW1, ROW2 = 462, 548


# ------------------------------------------------------------------ utilidades
def janela(t, t0, t1, d_in=0.25, d_out=0.3):
    return prog(t, t0, t0 + d_in) * (1 - prog(t, t1, t1 + d_out))


def faisca_cor(cv, x, y, r, a, cor=AMBAR):
    """(cópia do cf_crianca_mancando.faisca com a cor como parâmetro) — dor em ÂMBAR."""
    if a <= 0:
        return
    p = skia.Path()
    pts = [(x + r * math.cos(-math.pi / 2 + i * math.pi / 2), y + r * math.sin(-math.pi / 2 + i * math.pi / 2)) for i in range(4)]
    p.moveTo(*pts[0])
    for i in range(1, 5):
        p.quadTo(x, y, *pts[i % 4])
    p.close()
    cv.drawCircle(x, y, r * 0.9, paint(cor, int(90 * a), blur=18))
    cv.drawPath(p, paint(cor, int(255 * a)))
    cv.drawCircle(x, y, r * 0.16, paint("#FFF4DE", int(230 * a)))


def lenco(cv, x, y, a, esc=1.0):
    """Caixinha de lenço de papel (o resfriado), com o lenço saindo e balançando de leve."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-66, -18, 70, 50), 12, 12), paint("#000000", int(70 * a), blur=8))
    caixa = skia.RRect.MakeRectXY(skia.Rect(-70, -24, 70, 44), 12, 12)
    cv.drawRRect(caixa, paint("#6FA3DA", int(255 * a)))
    cv.drawRRect(caixa, paint("#2C5A8E", int(255 * a), "stroke", 3))
    for i in range(3):                                                  # bolinhas da estampa
        cv.drawCircle(-38 + i * 38, 20, 7, paint("#9CC9FF", int(200 * a)))
    cv.drawOval(skia.Rect(-34, -32, 34, -16), paint("#2C5A8E", int(255 * a)))
    p = skia.Path()                                                     # o lenço
    p.moveTo(-22, -24)
    p.cubicTo(-30, -60, -8, -70, -2, -96)
    p.cubicTo(12, -80, 30, -78, 28, -58)
    p.cubicTo(26, -44, 18, -34, 22, -24)
    p.close()
    cv.drawPath(p, paint("#FFFFFF", int(250 * a)))
    cv.drawPath(p, paint("#B9CBDD", int(255 * a), "stroke", 2.5))
    cv.restore()


# ------------------------------------------------------------------ marcha: anda mancando, PARA no repouso, perna sobe no "pisar"
def avanco(t, t_para, tau=0.22):
    if t <= t_para:
        return VEL * t
    return VEL * (t_para + tau * (1 - math.exp(-(t - t_para) / tau)))


def pose(t, T):
    fi = avanco(t, T["repouso"]) / (VEL * P_CICLO)
    xs, ys, ps, ch_s, fs = pe_no_ciclo(fi, 0.0, SD_SAO)
    xm, ym, pm, ch_m, fm = pe_no_ciclo(fi, S0_MAN, SD_MAN)
    dy = (-6 * math.sin(math.pi * fs) if ch_s else 0.0) + (18 * math.sin(math.pi * fm) if ch_m else 0.0)
    hip = (HX0, HY0 + dy)
    sao = (HX0 + xs, GY - ys, ps)
    man = (HX0 + xm, GY - ym, pm)
    k = e_inout(prog(t, T["repouso"] - 0.05, T["repouso"] + 0.55))     # repouso: as duas no chão, paradas
    if k > 0:
        hip = (HX0, lerp(hip[1], HY0 - 2, k))
        sao = (lerp(sao[0], HX0 - 12, k), lerp(sao[1], GY, k), lerp(sao[2], 0.0, k))
        man = (lerp(man[0], HX0 + 20, k), lerp(man[1], GY, k), lerp(man[2], 0.0, k))
    k = e_inout(prog(t, T["pisar"] - 0.05, T["pisar"] + 0.5))          # não consegue pisar: a perna sobe
    if k > 0:
        hip = (HX0, lerp(hip[1], HY0 - 4, k))
        sao = (lerp(sao[0], HX0 + 4, k), sao[1], sao[2])
        man = (lerp(man[0], HX0 + 52, k), lerp(man[1], GY - 88, k), lerp(man[2], 12.0, k))
    return hip, sao, man


def batidas(T):
    out = []
    for n in range(-8, 40):
        for fr, man in ((0.0, False), (S0_MAN, True)):
            ts = (n + fr) * P_CICLO
            if ts < T["repouso"]:
                out.append((ts, man))
    return out


def chao(cv, t, T):
    """(cópia adaptada do cf_crianca_mancando.chao) esteira com as pegadas desiguais; a esteira para no
    'repouso' e a pegada VAZIA tracejada pulsa a partir do 'pisar'."""
    G = avanco(t, T["repouso"])
    x0, x1 = HX0 - 520, HX0 + 520
    cv.saveLayer(skia.Rect(x0 - 10, Y_CHAO - 20, x1 + 10, Y_CHAO + FUNDO_CHAO + 20), None)
    sh = skia.GradientShader.MakeLinear([skia.Point(0, Y_CHAO), skia.Point(0, Y_CHAO + FUNDO_CHAO)],
                                        [_c("#FFFFFF", 40), _c("#FFFFFF", 8)])
    cv.drawRect(skia.Rect(x0, Y_CHAO, x1, Y_CHAO + FUNDO_CHAO), paint("#FFFFFF", 255, shader=sh))
    cv.drawLine(x0, Y_CHAO, x1, Y_CHAO, paint("#CFE3F5", 170, "stroke", 3))
    passo = 64; off = G % passo
    x = x0 - off
    while x < x1:
        cv.drawLine(x, Y_CHAO + FUNDO_CHAO - 4, x + 24, Y_CHAO + FUNDO_CHAO - 4, paint("#FFFFFF", 46, "stroke", 3))
        x += passo
    apaga = lerp(1.0, 0.45, prog(t, T["pisar"] + 0.2, T["pisar"] + 0.6))
    for ts, man in batidas(T):
        if ts > t:
            continue
        kr = (t - ts) / 0.4
        if kr < 1:
            rx = lerp(26, 92, e_out(kr)); xr = HX0 + F_FRENTE + 22 - (G - VEL * ts)
            cv.drawOval(skia.Rect(xr - rx, Y_CHAO - rx * 0.16, xr + rx, Y_CHAO + rx * 0.16),
                        paint("#FFFFFF" if not man else AMBAR, int(150 * (1 - kr)), "stroke", 3))
        xp = HX0 + F_FRENTE + 24 - (G - VEL * ts)
        if xp < x0 - 60 or xp > x1 + 60:
            continue
        k = t - ts
        esc = 0.72 * lerp(1.3, 1.0, e_out(clamp(k / 0.18)))
        pegada(cv, xp, LANE_MAN if man else LANE_SAO, esc, clamp(k / 0.08) * (0.42 if man else 0.95) * apaga, direita=man)
    k = prog(t, T["pisar"] + 0.25, T["pisar"] + 0.55)
    if k > 0:
        pul = 0.8 + 0.2 * math.cos((t - T["pisar"]) * 4.2)
        pegada(cv, PEG_VAZIA_X, LANE_MAN, 1.0, k * pul * (1 - prog(t, T["manda"] - 0.4, T["manda"] - 0.1)),
               direita=True, vazia=True, fase=-t * 18)
    masc = skia.Paint(AntiAlias=True)
    masc.setShader(skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)],
                                                  [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(255, 0, 0, 0),
                                                   skia.ColorSetARGB(255, 0, 0, 0), skia.ColorSetARGB(0, 0, 0, 0)],
                                                  [0.0, 0.2, 0.8, 1.0]))
    masc.setBlendMode(skia.BlendMode.kDstIn)
    cv.drawRect(skia.Rect(x0 - 10, Y_CHAO - 20, x1 + 10, Y_CHAO + FUNDO_CHAO + 20), masc)
    cv.restore()


def camera(t, T):
    k = e_inout(prog(t, T["pode1"] - 0.1, T["inflamacao"] + 0.4))
    return lerp(1.0, 0.8, k), lerp(540, 300, k), lerp(700, 790, k)


def aplica(cv, cam):
    s, cx, cy = cam
    cv.translate(cx, cy); cv.scale(s, s); cv.translate(-HX0, -HY0)


def na_tela(cam, x, y):
    s, cx, cy = cam
    return cx + s * (x - HX0), cy + s * (y - HY0)


# ------------------------------------------------------------------ o encaixe na lupa (líquido e inflamação)
def estado_liquido(t, T):
    enche = e_inout(prog(t, T["liquido"] - 0.05, T["liquido"] + 0.9))
    escoa = e_inout(prog(t, T["costuma"] + 0.2, T["acompanhamento"] + 0.8))
    return enche * (1 - escoa)


def encaixe(cv, t, T, a):
    """Encaixe esquemático do quadril (concha + haste com bola, desenho do cf_quadril_bebe) dentro da lupa."""
    if a <= 0:
        return
    liq = estado_liquido(t, T)
    inflam = prog(t, T["inflamacao"], T["inflamacao"] + 0.5) * (1 - e_inout(prog(t, T["costuma"] + 0.2, T["acompanhamento"] + 0.8)))
    cv.saveLayer(skia.Rect(LENTE_X - LENTE_R - 40, LENTE_Y - LENTE_R - 40, LENTE_X + LENTE_R + 40, LENTE_Y + LENTE_R + 40),
                 _alfa(a))
    disco = skia.Path(); disco.addCircle(LENTE_X, LENTE_Y, LENTE_R)
    cv.drawPath(disco, paint("#000000", 90, blur=14))
    cv.drawPath(disco, paint(FUNDO_CARTAO, 235))
    cv.save(); cv.clipPath(disco, skia.ClipOp.kIntersect, True)
    cv.translate(LENTE_X, LENTE_Y - 20); cv.scale(ENC_ESC, ENC_ESC)
    if liq > 0.01:                                                      # a cápsula incha
        r = lerp(166, 196, liq)
        cv.drawCircle(0, 4, r, paint(LIQ, int(45 * liq)))
        pd = paint(LIQ, int(210 * liq), "stroke", 5)
        pd.setPathEffect(skia.DashPathEffect.Make([18, 12], t * 20))
        cv.drawCircle(0, 4, r, pd)
        cv.save(); cv.clipPath(BOCA, skia.ClipOp.kIntersect, True)       # o líquido na folga
        cv.drawRect(skia.Rect(-130, -130, 130, CORTE + 10), paint(LIQ, int(240 * liq)))
        cv.restore()
    cv.save(); cv.translate(-8 * liq, 40 * liq); cv.rotate(INCL); _femur(cv); cv.restore()
    cv.drawPath(CONCHA, paint("#000000", 70, blur=14))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -166), skia.Point(0, CORTE)], [C(OSSO_C), C(OSSO_B)])
    pf = paint(OSSO_C, shader=sh); pf.setPathEffect(skia.CornerPathEffect.Make(22))
    cv.drawPath(CONCHA, pf)
    po = paint(OSSO_L, 160, "stroke", 2.5); po.setPathEffect(skia.CornerPathEffect.Make(22))
    cv.drawPath(CONCHA, po)
    if inflam > 0:                                                      # inflamação: contorno âmbar que pulsa
        pul = 0.75 + 0.25 * math.sin((t - T["inflamacao"]) * 5)
        r = skia.Rect(-112, -112, 112, 112)
        cv.drawArc(r, 172, 196, False, paint(LARANJA, int(140 * inflam * pul), "stroke", 24, blur=12))
        cv.drawArc(r, 172, 196, False, paint(AMBAR, int(255 * inflam), "stroke", 7))
    cv.restore()
    cv.drawPath(disco, paint(AZUL_CL, 255, "stroke", 4))
    cv.restore()


def lupa_ligacao(cv, cam, a, cor, raio_q=56):
    """Círculo tracejado no quadril das pernas e o fio até a lupa."""
    if a <= 0:
        return
    qx, qy = na_tela(cam, HX0 + 6, HY0 + 14)
    dx, dy = LENTE_X - qx, LENTE_Y - qy
    d = math.hypot(dx, dy) or 1.0
    ux, uy = dx / d, dy / d
    p0 = (qx + ux * raio_q, qy + uy * raio_q); p1 = (LENTE_X - ux * LENTE_R, LENTE_Y - uy * LENTE_R)
    cv.drawLine(p0[0], p0[1], p1[0], p1[1], paint(cor, int(220 * a), "stroke", 3))
    pd = paint(cor, int(255 * a), "stroke", 5)
    pd.setPathEffect(skia.DashPathEffect.Make([14, 9], 0))
    cv.drawCircle(qx, qy, raio_q, pd)


def circulo_infeccao(cv, t, T, cam, a):
    if a <= 0:
        return
    qx, qy = na_tela(cam, HX0 + 6, HY0 + 14)
    pul = 0.5 + 0.5 * math.sin((t - T["infeccao"]) * 7)
    r = 58 + 6 * pul
    cv.drawCircle(qx, qy, r, paint(VERMELHO, int(110 * a * (0.5 + 0.5 * pul)), "stroke", 16, blur=10))
    cv.drawCircle(qx, qy, r, paint(VERMELHO, int(255 * a), "stroke", 6))


# ------------------------------------------------------------------ cartão de alerta (febre, não consegue pisar)
CA_X0, CA_X1, CA_Y0, CA_Y1 = 476, 1046, 600, 860


def cartao_alerta(cv, t, T, a0):
    k = prog(t, T["febre"] - 0.1, T["febre"] + 0.25)
    a = k * a0
    if a <= 0:
        return
    dy = 30 * (1 - e_out(k))
    cv.save(); cv.translate(0, dy)
    rr = skia.RRect.MakeRectXY(skia.Rect(CA_X0, CA_Y0, CA_X1, CA_Y1), 24, 24)
    cv.drawRRect(rr, paint("#000000", int(90 * a), blur=12))
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(240 * a)))
    cv.drawRRect(rr, paint(VERMELHO, int(255 * a), "stroke", 4))
    f1 = skia.Font(F_BLACK, 46)
    termometro(cv, CA_X0 + 62, 690, lerp(0.2, 0.9, e_out(prog(t, T["febre"], T["febre"] + 0.9))), a, 0.95)
    cv.drawString("FEBRE", CA_X0 + 118, 712, f1, paint("#FFFFFF", int(255 * a)))
    kp = prog(t, T["pisar"], T["pisar"] + 0.3)
    if kp > 0:
        pegada(cv, CA_X0 + 66, 800, 0.5, kp * a, direita=True, vazia=True, fase=-t * 18)
        f2 = skia.Font(F_BLACK, 36)
        cv.drawString("NÃO CONSEGUE PISAR", CA_X0 + 118, 815, f2, paint("#FFFFFF", int(255 * a * kp)))
        cv.drawLine(CA_X0 + 30, 752, CA_X1 - 30, 752, paint("#41566B", int(255 * a * kp), "stroke", 2))
    cv.restore()


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    alerta = prog(t, T["mas"] - 0.1, T["mas"] + 0.4)
    if alerta > 0:                                                      # a parte do alarme: fundo mais escuro
        cv.drawRect(skia.Rect(0, 0, W, H), paint("#03070C", int(95 * alerta)))
    fim = 1 - prog(t, T["manda"] - 0.45, T["manda"] - 0.1)
    boa = 1 - prog(t, T["mas"] - 0.1, T["mas"] + 0.25)                  # tudo o que é da parte "passageira"
    cam = camera(t, T)
    hip, sao, man = pose(t, T)

    # ---------------- mundo: esteira e pernas
    if fim > 0:
        cv.saveLayer(skia.Rect(0, 300, W, 1260), _alfa(fim)) if fim < 1 else cv.save()
        aplica(cv, cam)
        chao(cv, t, T)
        cv.drawOval(skia.Rect(HX0 - 150, Y_CHAO - 10, HX0 + 170, Y_CHAO + 18), paint("#000000", 70, blur=10))
        pernas(cv, hip, sao, man, 0.0)
        cv.restore()

    # ---------------- 1ª frase: dias depois de um resfriado
    a1 = 1 - prog(t, T["pode1"] - 0.2, T["pode1"] + 0.15)
    a_cal = prog(t, T["dias"] - 0.05, T["dias"] + 0.2) * a1
    if a_cal > 0:
        ent = lerp(0.6, 1.0, e_back(prog(t, T["dias"], T["dias"] + 0.3)))
        cv.save(); cv.translate(880, 470); cv.scale(1.25 * ent, 1.25 * ent); cv.translate(-48, -46)
        calendario(cv, 0, 0, t, T["dias"], a_cal)
        cv.restore()
    a_l = prog(t, T["resfriado"] - 0.05, T["resfriado"] + 0.2) * a1
    if a_l > 0:
        lenco(cv, 190, 500, a_l, 1.15 * lerp(0.6, 1.0, e_back(prog(t, T["resfriado"], T["resfriado"] + 0.3))))

    # ---------------- 2ª a 4ª frase: a lupa no quadril
    a_lupa = prog(t, T["inflamacao"] - 0.05, T["inflamacao"] + 0.3) * boa
    lupa_ligacao(cv, cam, prog(t, T["quadril"], T["quadril"] + 0.3) * boa, AMBAR if t < T["costuma"] + 1.0 else "#E2D3B6")
    encaixe(cv, t, T, a_lupa)
    texto(cv, "desenho ilustrativo", LENTE_X, LENTE_Y + LENTE_R + 38, F_REG, 24, "#FFFFFF", int(170 * a_lupa))
    qx, qy = na_tela(cam, HX0 + 6, HY0 + 14)
    chip(cv, "QUADRIL", qx, qy - 92, AMBAR, prog(t, T["quadril"], T["quadril"] + 0.3) * boa, tam=34)
    a_f = prog(t, T["doi"] - 0.03, T["doi"] + 0.12) * (1 - prog(t, T["costuma"] - 0.1, T["costuma"] + 0.3))
    if a_f > 0:
        pis = 0.75 + 0.25 * math.cos((t - T["doi"]) * 14)
        r = 40 * lerp(0.4, 1.0, e_back(prog(t, T["doi"], T["doi"] + 0.3))) * (0.92 + 0.08 * pis)
        faisca_cor(cv, qx + 92, qy + 6 + 6 * math.sin(t * 2.3), r, a_f * pis)

    # linha 1 de rótulos
    chip(cv, "INFLAMAÇÃO PASSAGEIRA", 540, ROW1, "#FFFFFF", janela(t, T["inflamacao"], T["liquido"] - 0.25), tam=44,
         borda=LARANJA)
    chip(cv, "LÍQUIDO NA ARTICULAÇÃO", 540, ROW1, "#FFFFFF", janela(t, T["liquido"], T["costuma"] - 0.25), tam=44,
         borda=AZUL_CL)
    chip(cv, "COSTUMA MELHORAR", 540, ROW1, "#FFFFFF", janela(t, T["costuma"], T["mas"] - 0.2), tam=44, borda=OURO)
    # linha 2 de rótulos
    chip(cv, "SINOVITE TRANSITÓRIA", 540, ROW2, AZUL_CL, janela(t, T["quadril"] + 0.35, T["doi"] - 0.25), tam=34)
    chip(cv, "DÓI PARA APOIAR", 540, ROW2, AMBAR, janela(t, T["doi"], T["costuma"] - 0.25), tam=36)
    a_ck = janela(t, T["repouso"] - 0.1, T["mas"] - 0.2)
    if a_ck > 0:
        f = skia.Font(F_BLACK, 34)
        xa = 130
        caixa_check(cv, xa, ROW2 + 2, T["repouso"] + 0.1, t, a_ck, tam=42)
        texto(cv, "REPOUSO", xa + 56, ROW2, F_BLACK, 34, "#FFFFFF", int(255 * a_ck), centro=False, contorno=6)
        xb = xa + 56 + f.measureText("REPOUSO") + 50
        a_b = a_ck * prog(t, T["acompanhamento"] - 0.1, T["acompanhamento"] + 0.15)
        caixa_check(cv, xb, ROW2 + 2, T["acompanhamento"] + 0.1, t, a_b, tam=42)
        texto(cv, "ACOMPANHAMENTO", xb + 56, ROW2, F_BLACK, 34, "#FFFFFF", int(255 * a_b), centro=False, contorno=6)
    a_sem = janela(t, T["semanas"] - 0.1, T["mas"] - 0.2)
    if a_sem > 0:                                                       # uma ou duas semanas: folhas devagar
        devagar = T["semanas"] + (t - T["semanas"]) * 0.42
        cv.save(); cv.translate(920, ROW1 - 70); cv.scale(0.85, 0.85)
        calendario(cv, 0, 0, devagar, T["semanas"], a_sem)
        cv.restore()

    # ---------------- 5ª e 6ª frase: o alarme
    cartao_alerta(cv, t, T, fim)
    a_cal2 = prog(t, T["pronto"], T["pronto"] + 0.2) * fim
    calendario_parado(cv, 510, 900, t, T["pronto"], T["mesmo"], a_cal2, esc=1.3)
    chip(cv, "NO MESMO DIA", 840, 1000, "#FFFFFF", prog(t, T["mesmo"], T["mesmo"] + 0.25) * fim, tam=42,
         borda=VERMELHO)
    chip(cv, "INFECÇÃO NA ARTICULAÇÃO", 540, ROW2 + 16, "#FFFFFF",
         prog(t, T["infeccao"] - 0.05, T["infeccao"] + 0.25) * fim, tam=40, borda=VERMELHO)
    circulo_infeccao(cv, t, T, cam, prog(t, T["infeccao"], T["infeccao"] + 0.3) * fim)
    carimbo_cor(cv, "PRONTO-SOCORRO", 540, 452, -4, T["pronto"], t, dur=T["manda"] - T["pronto"] - 0.1, tam=62)
    carimbo_cor(cv, "NÃO ESPERA", 790, 1130, -5, T["espera"], t, dur=T["manda"] - T["espera"] - 0.1, tam=54)

    capa(cv, t, T["pode1"] - 0.1, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["pode1"] + 0.3, T["pode1"] + 0.7) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


def sons(T):
    ev = []
    for n in range(0, 40):                                  # passos: o ouvido pega o ritmo curto-longo
        for fr, g in ((0.0, 0.40), (S0_MAN, 0.22)):
            ts = (n + fr) * P_CICLO
            if 0.05 < ts < min(T["inflamacao"], T["repouso"]) - 0.1:
                ev.append((ts, "click", g))
    ev += [(T["dias"], "whoosh", 0.3)] + [(T["dias"] + 0.2 * i, "tick", 0.2) for i in range(4)]
    ev += [(T["resfriado"], "pop", 0.45), (T["pode1"], "whoosh", 0.45), (T["inflamacao"], "shimmer", 0.45),
           (T["quadril"], "pop", 0.45), (T["liquido"], "whoosh", 0.35), (T["doi"], "pop", 0.55),
           (T["costuma"], "ding", 0.45), (T["semanas"], "whoosh", 0.25), (T["repouso"] + 0.1, "ping", 0.4),
           (T["acompanhamento"] + 0.1, "ping", 0.4),
           (T["mas"], "whoosh", 0.45), (T["febre"], "thump", 0.7), (T["pisar"] + 0.1, "pop", 0.5)]
    viradas, parou = viradas_cal(T["pronto"], T["mesmo"])
    ev += [(T["pronto"], "thump", 0.9)] + [(tv, "tick", 0.22) for tv in viradas]
    ev += [(T["mesmo"], "ding", 0.5), (parou, "tick", 0.45), (T["infeccao"], "whoosh", 0.35),
           (T["espera"], "thump", 0.8), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return (0.0, T["resfriado"] + 0.6, T["quadril"] + 0.9, T["liquido"] + 1.0, T["doi"] + 0.6,
            T["repouso"] + 0.6, T["acompanhamento"] + 0.9, T["febre"] + 0.5, T["pisar"] + 0.9, T["mesmo"] + 1.2,
            T["infeccao"] + 0.6, T["espera"] + 0.7, T["manda"] + 1.0)


# respiro antes da CTA: o quadro do alarme (carimbos, pegada vazia, calendário parado) fica ~2 s.
render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=2.0)
