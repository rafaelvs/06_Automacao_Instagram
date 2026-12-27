# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "LAUDO DE COLUNA: / NEM TUDO EXPLICA A DOR" (frente nova, item 2 da pauta aprovada em 12/12/2026).

1) quadro 0: a coluna lombar de perfil e a folha do laudo (esquema), com as duas palavras que assustam acesas;
2) cada palavra acende na folha e mostra no desenho o que é: protrusão = um ponto do disco avança para trás;
   abaulamento = o disco inteiro passa um pouco da borda da vértebra, dos dois lados;
3) "também são comuns em quem não sente dor": quatro pessoas em pé, sem sinal de dor, e os mesmos achados nelas;
4) o laudo se junta à história e ao exame físico: três cartões;
5) os sinais de pronto-socorro, um por vez, em tom sereno (âmbar, sem vermelho, sem piscar);
6) convite + cartão com a identificação da frente.
Nada de osso "gasto", de disco "se refazendo", de número na tela ou de dor desenhada como estrago."""
import math

import skia

from .cf_alongamento import C, CX, F_BLACK, F_SEMI, OURO, W, clamp, e_back, e_inout, e_out, fundo, lerp, paint, prog, texto
from .cf_comum import fazer_render, selo_como_funciona
from .cf_frente import cabe, capa_frente, interface_frente

ANCORAS = {
    "protrusao": ("protrusão", 1, False), "abaula": ("abaulamento", 1, False), "sua": ("sua", 1, False),
    "nem": ("nem", 1, False), "achados": ("achados", 1, False), "comuns": ("comuns", 1, False),
    "porisso": ("isso", 1, False), "historia": ("história", 1, False), "exame": ("exame", 1, False),
    "pronto": ("pronto-socorro", 1, False), "urinar": ("urinar", 1, False), "coxas": ("coxas", 1, False),
    "duas": ("duas", 1, False), "peito": ("peito", 1, False), "acidente": ("acidente", 1, False),
    "manda": ("manda", 1, False)}
DESTAQUE = {"protrusão", "abaulamento", "real", "nem", "tudo", "comuns", "não", "história", "exame", "físico",
            "pronto-socorro", "urinar", "evacuar", "coxas", "duas", "pernas", "peito", "acidente"}

MARFIM, MARFIM_B, MARFIM_L = "#F7EEDD", "#D5C3A2", "#8C7656"
DISCO, DISCO_L = "#8FB4CC", "#4D7188"
PAPEL, TINTA = "#F4F1EA", "#B9C2CB"
AMBAR = "#FFB547"
CORPO, CORPO_L = "#C9D6E2", "#7F95A8"

# vértebras L1-L5 de perfil: centro x, centro y, inclinação (barriga à esquerda, costas à direita)
VERT = [(318, 470, -9), (296, 588, -5), (288, 708, 1), (300, 828, 8), (332, 944, 16)]
S1 = (362, 1072, 24)                     # platô do sacro: só para o disco L5-S1
LV, AV = 148, 82


def _sombra(cv, x, y, l, h, a):
    cv.drawOval(skia.Rect(x - l, y - h, x + l, y + h), paint("#000000", int(90 * a), blur=14))


def vertebra(cv, x, y, inc, a):
    cv.save(); cv.translate(x, y); cv.rotate(inc)
    p = skia.Path()                                                   # processo espinhoso + arco, para trás
    p.moveTo(LV / 2 + 26, -16); p.cubicTo(LV / 2 + 78, -18, LV / 2 + 128, 4, LV / 2 + 150, 30)
    p.cubicTo(LV / 2 + 156, 46, LV / 2 + 132, 50, LV / 2 + 112, 42); p.cubicTo(LV / 2 + 84, 30, LV / 2 + 56, 22, LV / 2 + 26, 20)
    p.close()
    cv.drawPath(p, paint(MARFIM_B, int(255 * a))); cv.drawPath(p, paint(MARFIM_L, int(255 * a), "stroke", 3))
    cv.drawLine(LV / 2 - 4, -14, LV / 2 + 34, -6, paint(MARFIM_B, int(255 * a), "stroke", 20))     # pedículo
    c = skia.Path()                                                   # corpo: quina redonda e cintura leve
    c.moveTo(-LV / 2, -AV / 2 + 10); c.quadTo(-LV / 2, -AV / 2, -LV / 2 + 12, -AV / 2)
    c.lineTo(LV / 2 - 12, -AV / 2); c.quadTo(LV / 2, -AV / 2, LV / 2, -AV / 2 + 10)
    c.quadTo(LV / 2 - 9, 0, LV / 2, AV / 2 - 10); c.quadTo(LV / 2, AV / 2, LV / 2 - 12, AV / 2)
    c.lineTo(-LV / 2 + 12, AV / 2); c.quadTo(-LV / 2, AV / 2, -LV / 2, AV / 2 - 10)
    c.quadTo(-LV / 2 + 9, 0, -LV / 2, -AV / 2 + 10); c.close()
    sh = skia.GradientShader.MakeLinear([skia.Point(-LV / 2, 0), skia.Point(LV / 2, 0)],
                                        [C(MARFIM_B, int(255 * a)), C(MARFIM, int(255 * a)), C(MARFIM_B, int(255 * a))],
                                        [0.0, 0.42, 1.0])
    cv.drawPath(c, paint(MARFIM, int(255 * a), shader=sh)); cv.drawPath(c, paint(MARFIM_L, int(255 * a), "stroke", 3))
    cv.restore()


def disco(cv, i, a, protr=0.0, abaul=0.0, luz=0.0):
    """Disco abaixo de VERT[i]. `protr`: um PONTO avança para trás; `abaul`: a borda INTEIRA passa da vértebra."""
    (x0, y0, r0), (x1, y1, r1) = VERT[i], (VERT + [S1])[i + 1]
    x, y, r = (x0 + x1) / 2, (y0 + y1) / 2, (r0 + r1) / 2
    m = LV / 2 - 4; h = 15.5
    f = m + 20 * abaul; tr = m + 20 * abaul                            # frente (esquerda) e trás (direita)
    cv.save(); cv.translate(x, y); cv.rotate(r)
    p = skia.Path()
    p.moveTo(-m + 14, -h); p.lineTo(m - 14, -h)
    if protr > 0:
        p.quadTo(m, -h, m + 2, -h * 0.55); p.cubicTo(m + 40 * protr, -h * 0.8, m + 40 * protr, h * 0.8, m + 2, h * 0.55)
        p.quadTo(m, h, m - 14, h)
    else:
        p.cubicTo(tr + 4, -h, tr + 4, h, m - 14, h)
    p.lineTo(-m + 14, h); p.cubicTo(-f - 4, h, -f - 4, -h, -m + 14, -h); p.close()
    if luz > 0:
        cv.drawPath(p, paint(OURO, int(150 * a * luz), "stroke", 18, blur=12))
    cv.drawPath(p, paint(DISCO, int(255 * a)))
    if luz > 0:
        cv.drawPath(p, paint(OURO, int(235 * a * luz)))
    cv.drawPath(p, paint("#7A5200" if luz > 0.5 else DISCO_L, int(255 * a), "stroke", 3))
    cv.restore()
    s, c = math.sin(math.radians(r)), math.cos(math.radians(r))
    return x + (m + 24) * c, y + (m + 24) * s                          # ponta de trás, para a linha-guia


def sacro(cv, a):
    p = skia.Path()
    p.moveTo(286, 1004); p.lineTo(418, 1046); p.cubicTo(452, 1088, 478, 1140, 486, 1204)
    p.cubicTo(478, 1216, 462, 1212, 454, 1200); p.cubicTo(420, 1140, 352, 1090, 276, 1034)
    p.quadTo(272, 1008, 286, 1004); p.close()
    cv.drawPath(p, paint(MARFIM_B, int(255 * a))); cv.drawPath(p, paint(MARFIM_L, int(255 * a), "stroke", 3))


def coluna(cv, t, T, a):
    """Coluna lombar de perfil. Protrusão em L4-L5; abaulamento em L5-S1. -> (ponta do abaulado, ponta da protrusão)."""
    if a <= 0:
        return None
    _sombra(cv, 360, 1224, 150, 16, a)
    sacro(cv, a)
    lp = e_out(prog(t, T["protrusao"] - 0.1, T["protrusao"] + 0.45)); la = e_out(prog(t, T["abaula"] - 0.1, T["abaula"] + 0.45))
    for i in range(3):
        disco(cv, i, a)
    pp = disco(cv, 3, a, protr=1.0, luz=lp); pa = disco(cv, 4, a, abaul=1.0, luz=la)
    for v in VERT:
        vertebra(cv, *v, a)
    return pa, pp


FX0, FY0, FX1, FY1 = 582, 430, 1010, 1010                              # folha do laudo


def folha(cv, t, T, a, x0=FX0, y0=FY0, esc=1.0):
    """Folha do laudo (esquema, sem dado de ninguém). -> pontos de saída das linhas-guia."""
    if a <= 0:
        return None
    L, A = FX1 - FX0, FY1 - FY0
    cv.save(); cv.translate(x0, y0); cv.scale(esc, esc)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(8, 12, L + 8, A + 12), 18, 18), paint("#000000", int(110 * a), blur=12))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(0, 0, L, A), 18, 18), paint(PAPEL, int(255 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(0, 0, L, 78), 18, 18), paint("#23465C", int(255 * a)))
    cv.drawRect(skia.Rect(0, 50, L, 78), paint("#23465C", int(255 * a)))
    texto(cv, "LAUDO (ESQUEMA)", L / 2, 53, F_BLACK, 34, "#FFFFFF", int(255 * a))
    for i, (y, w) in enumerate(((116, .86), (146, .72), (326, .84), (356, .6), (500, .86), (530, .5))):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(28, y, 28 + (L - 56) * w, y + 13), 6, 6), paint(TINTA, int(235 * a)))
    for s, y, chave in (("PROTRUSÃO", 232, "protrusao"), ("ABAULAMENTO", 430, "abaula")):
        k = e_out(prog(t, T[chave] - 0.1, T[chave] + 0.3)); pulo = 1 + 0.07 * math.sin(math.pi * prog(t, T[chave] - 0.1, T[chave] + 0.45))
        cv.save(); cv.translate(L / 2, y); cv.scale(pulo, pulo)
        rr = skia.RRect.MakeRectXY(skia.Rect(-L / 2 + 22, -46, L / 2 - 22, 22), 12, 12)
        cv.drawRRect(rr, paint("#FFE7AE", int((70 + 185 * k) * a))); cv.drawRRect(rr, paint("#C98A12", int(255 * a * k), "stroke", 4))
        tam = cabe("ABAULAMENTO", F_BLACK, 46, L - 76); texto(cv, s, 0, tam * 0.13, F_BLACK, tam, "#3A2A08", int(255 * a)); cv.restore()
    cv.restore()
    return (x0 + 22 * esc, y0 + 220 * esc), (x0 + 22 * esc, y0 + 418 * esc)


def guia(cv, p0, p1, k, a):
    if k <= 0 or a <= 0:
        return
    p = skia.Path(); p.moveTo(*p0); p.quadTo((p0[0] + p1[0]) / 2, p0[1], *p1)
    med = skia.PathMeasure(p, False); seg = skia.Path(); med.getSegment(0, med.getLength() * k, seg, True)
    pt = paint(OURO, int(255 * a), "stroke", 6); pt.setPathEffect(skia.DashPathEffect.Make([16, 13], 0))
    cv.drawPath(seg, pt)
    if k >= 1:
        cv.drawCircle(*p1, 9, paint(OURO, int(255 * a)))


# ------------------------------------------------------------------ pessoas (desenho neutro, sem rosto)
def _tubo(cv, pts, larg, cor, a):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    pt = paint(cor, int(255 * a), "stroke", larg); pt.setStrokeJoin(skia.Paint.kRound_Join); cv.drawPath(p, pt)


def pessoa(cv, x, piso, esc, a, pose, tem, luz, roupa):
    """Adulto em pé, de frente. `tem`: o achado existe nessa coluna; `luz`: quanto ele já acendeu."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, piso); cv.scale(esc, esc)
    _sombra(cv, 0, 4, 74, 9, a)
    for s in (-1, 1):
        _tubo(cv, [(s * 24, -190), (s * 28, -96), (s * 30, -12)], 40, "#3C5A72", a); cv.drawOval(skia.Rect(s * 32 - 26, -20, s * 32 + 26, 4), paint("#22384A", int(255 * a)))
    bracos = {"solto": [[(-58, -356), (-76, -280), (-72, -206)], [(58, -356), (76, -280), (72, -206)]],
              "aceno": [[(-58, -356), (-76, -280), (-72, -206)], [(58, -356), (104, -404), (112, -476)]],
              "cintura": [[(-58, -356), (-104, -290), (-54, -222)], [(58, -356), (104, -290), (54, -222)]],
              "sacola": [[(-58, -356), (-72, -280), (-78, -200)], [(58, -356), (76, -280), (72, -206)]]}[pose]
    for b in bracos:
        _tubo(cv, b, 27, "#E3C4A4", a); _tubo(cv, b[:2], 33, roupa, a)
    if pose == "sacola":
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-112, -184, -48, -104), 8, 8), paint("#8FB08C", int(255 * a)))
        _tubo(cv, [(-98, -184), (-80, -206), (-62, -184)], 5, "#5E7C5B", a)
    p = skia.Path(); p.moveTo(-64, -372); p.quadTo(0, -396, 64, -372); p.lineTo(52, -186); p.quadTo(0, -174, -52, -186); p.close()
    cv.drawPath(p, paint(roupa, int(255 * a)))
    cv.drawRect(skia.Rect(-13, -410, 13, -378), paint("#E3C4A4", int(255 * a)))
    cv.drawOval(skia.Rect(-37, -488, 37, -398), paint("#E3C4A4", int(255 * a)))
    cab = skia.Path(); cab.moveTo(-40, -436); cab.cubicTo(-48, -512, 48, -512, 40, -436); cab.cubicTo(34, -452, 30, -462, 20, -468)
    cab.cubicTo(2, -458, -22, -458, -31, -464); cab.cubicTo(-36, -456, -38, -446, -40, -436); cab.close()
    cv.drawPath(cab, paint({"aceno": "#5A4636", "sacola": "#9AA3AB", "cintura": "#3A2C22", "solto": "#C9CED3"}[pose], int(255 * a)))
    for i in range(6):                                                # a coluna por cima da roupa, em esquema
        yy = -352 + i * 29
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-13, yy, 13, yy + 19), 5, 5), paint(MARFIM, int(245 * a)))
    if tem and luz > 0:
        cv.drawCircle(0, -221, 22 * luz, paint(OURO, int(130 * a * luz), blur=8))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-25, -226, 25, -215), 5, 5), paint(OURO, int(255 * a * luz)))
    cv.restore()


GENTE = [(168, "aceno", True, "#5B8DB0"), (416, "sacola", False, "#7C9A78"), (664, "cintura", True, "#8A7BA8"), (912, "solto", True, "#B08A5B")]


def rotulo(cv, s, y, a, cor="#FFFFFF", tam=44, fundo_cor="#0B1824", borda=OURO):
    if a <= 0:
        return
    tam = cabe(s, F_BLACK, tam, 900); w = skia.Font(F_BLACK, tam).measureText(s)
    rr = skia.RRect.MakeRectXY(skia.Rect(CX - w / 2 - 28, y - tam * 1.12, CX + w / 2 + 28, y + tam * 0.42), 18, 18)
    cv.drawRRect(rr, paint(fundo_cor, int(235 * a))); cv.drawRRect(rr, paint(borda, int(255 * a), "stroke", 3))
    texto(cv, s, CX, y, F_BLACK, tam, cor, int(255 * a))


# ------------------------------------------------------------------ os 3 cartões
def cartao_base(cv, x, y, l, h, k, a):
    cv.save(); cv.translate(x, y + (1 - k) * 60); cv.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k)
    rr = skia.RRect.MakeRectXY(skia.Rect(-l / 2, -h / 2, l / 2, h / 2), 26, 26)
    cv.drawRRect(rr, paint("#12293A", int(255 * a * k))); cv.drawRRect(rr, paint("#5E7F96", int(255 * a * k), "stroke", 3))


def ico_laudo(cv, a):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-62, -84, 62, 84), 10, 10), paint(PAPEL, int(255 * a)))
    cv.drawRect(skia.Rect(-62, -70, 62, -48), paint("#23465C", int(255 * a)))
    for y, w in ((-30, 96), (-6, 78), (46, 92), (66, 60)):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-48, y, -48 + w, y + 9), 4, 4), paint(TINTA, int(255 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-50, 12, 50, 34), 6, 6), paint("#FFD98A", int(255 * a)))


def ico_historia(cv, a):
    for dx, dy, l, h, cor, rabo in ((-18, -30, 136, 84, "#EAF2F8", -1), (26, 50, 118, 70, "#FFE7AE", 1)):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(dx - l / 2, dy - h / 2, dx + l / 2, dy + h / 2), 24, 24), paint(cor, int(255 * a)))
        p = skia.Path(); x = dx + rabo * l * 0.28; p.moveTo(x - 14, dy + h / 2 - 4); p.lineTo(x + 14, dy + h / 2 - 4); p.lineTo(x + rabo * 22, dy + h / 2 + 22); p.close()
        cv.drawPath(p, paint(cor, int(255 * a)))
        for i in range(3):
            cv.drawCircle(dx - 26 + i * 26, dy, 7, paint("#48657A", int(255 * a)))


def ico_exame(cv, a):
    """Martelo de reflexo batendo abaixo do joelho (perna de perfil, dobrada)."""
    cv.translate(-14, 0)
    _tubo(cv, [(-70, -34), (0, -34), (12, 74)], 40, "#E3C4A4", a); _tubo(cv, [(-70, -34), (-30, -34)], 48, "#3C5A72", a)
    cv.drawOval(skia.Rect(-4, 70, 58, 94), paint("#5E7F96", int(255 * a)))
    cv.save(); cv.translate(30, -6); cv.rotate(-30)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(8, -7, 92, 7), 6, 6), paint("#A9BCCF", int(255 * a)))
    p = skia.Path(); p.moveTo(-4, -24); p.lineTo(30, -10); p.lineTo(30, 10); p.lineTo(-4, 24); p.close()
    cv.drawPath(p, paint("#D9744F", int(255 * a))); cv.restore()


# ------------------------------------------------------------------ os sinais de pronto-socorro
def ico_vaso(cv, a):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-50, -74, 50, -18), 10, 10), paint("#EAF2F8", int(255 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-12, -64, 12, -54), 5, 5), paint("#9DB2C2", int(255 * a)))
    p = skia.Path(); p.moveTo(-64, -10); p.lineTo(64, -10); p.cubicTo(62, 34, 34, 46, 26, 72); p.lineTo(-26, 72); p.cubicTo(-34, 46, -62, 34, -64, -10); p.close()
    cv.drawPath(p, paint("#EAF2F8", int(255 * a))); cv.drawOval(skia.Rect(-64, -24, 64, 6), paint("#FFFFFF", int(255 * a)))
    cv.drawOval(skia.Rect(-44, -18, 44, 0), paint("#7FA5BF", int(255 * a)))


def _pernas(cv, a, acesa):
    """Quadril e coxas de frente, de calça. `acesa`: 'entre' (parte de dentro das coxas) ou 'duas' (as duas pernas)."""
    p = skia.Path(); p.moveTo(-58, -82); p.lineTo(58, -82); p.cubicTo(72, -30, 66, 30, 52, 88); p.lineTo(14, 88); p.lineTo(0, -8); p.lineTo(-14, 88); p.lineTo(-52, 88)
    p.cubicTo(-66, 30, -72, -30, -58, -82); p.close()
    cv.drawPath(p, paint(CORPO, int(255 * a)))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    if acesa == "entre":
        z = skia.Path(); z.moveTo(0, -52); z.cubicTo(34, -20, 34, 24, 22, 52); z.lineTo(-22, 52); z.cubicTo(-34, 24, -34, -20, 0, -52); z.close()
        cv.drawPath(z, paint(AMBAR, int(235 * a)))
    else:
        cv.drawRect(skia.Rect(-80, -40, 80, 96), paint(AMBAR, int(235 * a)))
    for i in range(-5, 6):                                            # pontinhos = dormência
        for j in range(-4, 7):
            x, y = i * 16 + (8 if j % 2 else 0), j * 15
            if (acesa == "entre" and abs(x) < 26 and -36 < y < 46) or (acesa == "duas" and y > -30):
                cv.drawCircle(x, y, 2.6, paint("#7A4A00", int(230 * a)))
    cv.restore(); cv.drawPath(p, paint(CORPO_L, int(255 * a), "stroke", 3))


def ico_peito(cv, a):
    p = skia.Path(); p.moveTo(-24, -84); p.lineTo(24, -84); p.lineTo(26, -62); p.cubicTo(62, -54, 82, -40, 84, 0); p.lineTo(74, 84); p.lineTo(-74, 84); p.lineTo(-84, 0)
    p.cubicTo(-82, -40, -62, -54, -26, -62); p.close()
    cv.drawPath(p, paint(CORPO, int(255 * a))); cv.drawPath(p, paint(CORPO_L, int(255 * a), "stroke", 3))
    for r, al in ((48, 70), (34, 130), (19, 255)):
        cv.drawCircle(6, 4, r, paint(AMBAR, int(al * a)))


def ico_acidente(cv, a):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-82, -2, 40, 46), 14, 14), paint(CORPO, int(255 * a)))
    p = skia.Path(); p.moveTo(-62, 0); p.lineTo(-40, -40); p.lineTo(10, -40); p.lineTo(28, 0); p.close(); cv.drawPath(p, paint(CORPO, int(255 * a)))
    q = skia.Path(); q.moveTo(-48, -4); q.lineTo(-34, -30); q.lineTo(4, -30); q.lineTo(16, -4); q.close(); cv.drawPath(q, paint("#4D7188", int(255 * a)))
    for x in (-52, 10):
        cv.drawCircle(x, 48, 17, paint("#22384A", int(255 * a))); cv.drawCircle(x, 48, 7, paint("#A9BCCF", int(255 * a)))
    s = skia.Path()
    for i in range(16):
        r = 34 if i % 2 == 0 else 16; g = math.pi * i / 8
        (s.moveTo if i == 0 else s.lineTo)(60 + r * math.cos(g), 12 + r * math.sin(g))
    s.close(); cv.drawPath(s, paint(AMBAR, int(255 * a)))


SINAIS = [("urinar", 200, 640, ico_vaso, "URINAR OU EVACUAR"), ("coxas", 540, 640, lambda c, a: _pernas(c, a, "entre"), "ENTRE AS COXAS"),
          ("duas", 880, 640, lambda c, a: _pernas(c, a, "duas"), "AS DUAS PERNAS"), ("peito", 370, 1000, ico_peito, "DOR NO PEITO"),
          ("acidente", 710, 1000, ico_acidente, "ACIDENTE GRAVE")]


def sinais(cv, t, T, a):
    k0 = e_out(prog(t, T["pronto"] - 0.15, T["pronto"] + 0.3))
    if a * k0 <= 0:
        return
    rr = skia.RRect.MakeRectXY(skia.Rect(96, 356, 984, 452), 24, 24)
    cv.drawRRect(rr, paint("#B4541C", int(255 * a * k0)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(126, 376, 182, 432), 10, 10), paint("#FFFFFF", int(255 * a * k0)))
    for r in (skia.Rect(148, 384, 160, 424), skia.Rect(134, 398, 174, 410)):
        cv.drawRect(r, paint("#B4541C", int(255 * a * k0)))
    texto(cv, "PRONTO-SOCORRO NA HORA", 580, 421, F_BLACK, cabe("PRONTO-SOCORRO NA HORA", F_BLACK, 54, 740), "#FFFFFF", int(255 * a * k0))
    for chave, x, y, ico, s in SINAIS:
        k = prog(t, T[chave] - 0.2, T[chave] + 0.25)
        if k <= 0:
            continue
        e = e_out(k)
        cartao_base(cv, x, y, 312, 316, e, a); cv.save(); cv.translate(0, -34); ico(cv, a * e); cv.restore()
        texto(cv, s, 0, 126, F_BLACK, cabe(s, F_BLACK, 32, 280), "#FFFFFF", int(255 * a * e)); cv.restore()


# ------------------------------------------------------------------ o quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    t_gente, t_cart, t_ps = T["achados"] - 0.35, T["porisso"] - 0.25, T["pronto"] - 0.35
    a1 = 1 - e_inout(prog(t, t_gente, t_gente + 0.4))
    if a1 > 0:                                                        # 1) coluna + laudo
        dx = -60 * (1 - a1)
        cv.save(); cv.translate(dx, 0)
        pontas = coluna(cv, t, T, a1)
        s = folha(cv, t, T, a1)
        guia(cv, s[0], pontas[1], e_inout(prog(t, T["protrusao"], T["protrusao"] + 0.5)), a1)
        guia(cv, s[1], pontas[0], e_inout(prog(t, T["abaula"], T["abaula"] + 0.5)), a1)
        k = prog(t, T["sua"], T["sua"] + 0.3) * (1 - prog(t, T["nem"] - 0.1, T["nem"] + 0.3))
        if k > 0:                                                     # "a sua dor é real": um halo calmo na lombar
            r = 120 + 10 * math.sin(t * 3.2)
            cv.drawCircle(330, 880, r, paint("#FF9E6B", int(120 * k * a1), "stroke", 10, blur=5))
            cv.drawCircle(330, 880, r * 0.62, paint("#FF9E6B", int(70 * k * a1), blur=24))
        cv.restore()
    a2 = e_out(prog(t, t_gente + 0.1, t_gente + 0.6)) * (1 - e_inout(prog(t, t_cart, t_cart + 0.35)))
    if a2 > 0:                                                        # 2) também em quem não tem dor
        for i, (x, pose, tem, cor) in enumerate(GENTE):
            k = e_out(prog(t, t_gente + 0.1 + i * 0.1, t_gente + 0.6 + i * 0.1))
            luz = e_back(prog(t, T["comuns"] + i * 0.12, T["comuns"] + 0.4 + i * 0.12)) if tem else 0
            pessoa(cv, x, 1170 + (1 - k) * 50, 1.18, a2 * k, pose, tem, clamp(luz, 0, 1.2), cor)
        rotulo(cv, "TAMBÉM EM QUEM NÃO TEM DOR", 470, a2 * e_out(prog(t, T["comuns"] - 0.1, T["comuns"] + 0.3)), tam=50)
    a3 = e_out(prog(t, t_cart + 0.1, t_cart + 0.5)) * (1 - e_inout(prog(t, t_ps, t_ps + 0.35)))
    if a3 > 0:                                                        # 3) laudo + história + exame físico
        for chave, x, ico in ((None, 190, ico_laudo), ("historia", 540, ico_historia), ("exame", 890, ico_exame)):
            ini = t_cart + 0.1 if chave is None else T[chave] - 0.15
            k = e_out(prog(t, ini, ini + 0.45))
            if k > 0:
                cartao_base(cv, x, 760, 292, 330, k, a3); cv.save(); cv.scale(1.25, 1.25); ico(cv, a3 * k); cv.restore(); cv.restore()
        for chave, x in (("historia", 365), ("exame", 715)):
            k = prog(t, T[chave] - 0.15, T[chave] + 0.2)
            if k > 0:
                p = paint(OURO, int(255 * a3 * k), "stroke", 12); cv.drawLine(x - 17, 760, x + 17, 760, p); cv.drawLine(x, 743, x, 777, p)
        rotulo(cv, "LAUDO + HISTÓRIA + EXAME FÍSICO", 1056, a3 * e_out(prog(t, T["exame"] - 0.1, T["exame"] + 0.3)), tam=44)
    sinais(cv, t, T, 1.0 if t >= t_ps else 0.0)                       # 4) pronto-socorro
    t_sai = T["achados"] - 0.5
    selo_como_funciona(cv, e_out(prog(t, t_sai + 0.4, t_sai + 0.9)) * (1 - prog(t, T["manda"] - 0.3, T["manda"] + 0.1)))
    capa_frente(cv, t, t_sai, *ep["gancho"])
    interface_frente(cv, t, T, blocos, DESTAQUE)


def sons(T):
    return [(T["protrusao"], "click", 0.5), (T["abaula"], "click", 0.5), (T["achados"] - 0.3, "whoosh", 0.4),
            (T["porisso"], "whoosh", 0.35), (T["historia"], "click", 0.45), (T["exame"], "click", 0.45), (T["pronto"], "whoosh", 0.4)]


def tempos_previa(T):
    return [0.0, T["abaula"] + 0.6, T["sua"] + 0.6, T["comuns"] + 1.0, T["exame"] + 0.6, T["duas"] + 0.6, T["acidente"] + 0.7, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa)
