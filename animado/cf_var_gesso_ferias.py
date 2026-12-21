# -*- coding: utf-8 -*-
"""CHAMA O VAR — "GESSO NAS FÉRIAS: / PODE OU NÃO PODE?" (4 lances + sinais de alerta, série "Chama o VAR").

Motor de N lances do cf_var_tenis (relógio congelado no 'pode?', chip, CHECANDO, cortes de lance, sons de base,
render com vãos); o quadro do motor (`jogo_quadro`) está COPIADO aqui só para o carimbo do lance 3 ter outro
tamanho (SÓ COM LIBERAÇÃO não cabe no corpo 88). Perna de criança, bermuda e camiseta do cf_var_pe_chato; gesso
abaixo do joelho (dedos de fora) do cf_var_correr_fratura; floco de neve do cf_var_gesso. Desenho próprio: a
piscina em corte com escadinha, o saco plástico, a praia, o avião, o carrinho de passeio e os sinais do fecho.

Lances (o VAR julga o LANCE, nunca a pessoa):
  1. piscina com saco plástico no gesso -> ANULADO. Quadro 0: a criança JÁ dentro da piscina (corte lateral,
     água pela coxa), o saco transparente amarrado acima do gesso, círculo do telestrador no saco. "VAR":
     rebobina; "Entrar": a criança sai da borda e desce a escadinha; "piscina": anéis na superfície; "saco": o
     saco sobe pela perna; "plástico": o elástico fecha com brilho; "gesso": um brilho corre o gesso; "pode?":
     congela. ANULADO: "entra" = gotas e setas brancas passando pelo elástico; "água" = a água sobe DENTRO do
     saco; "forro"/"úmido" = o gesso escurece de baixo para cima; "machuca" = círculo âmbar na borda de cima do
     gesso, onde ele encosta na pele (nada desenhado na pele).
  2. gesso na areia da praia -> ANULADO. Praia (céu, mar, areia, guarda-sol); "areia" = grãozinhos pulam em
     volta dos pés; "praia" = o guarda-sol abre e o sol acende; "pode?": congela. ANULADO: "grão" = a câmera
     chega na ponta do gesso e cinco grãos sobem da areia; "entra" = os grãos entram pela borda do gesso e somem;
     "vira ferida" = SÓ um círculo âmbar na borda do gesso (nenhuma ferida desenhada).
  3. avião logo depois de engessar -> SÓ COM LIBERAÇÃO (carimbo e chip amarelos, nem ANULADO nem VALIDADO).
     Telão de céu com nuvens; "Avião" = o avião decola; "engessar" = cartão com a perninha e o gesso que vai
     se enrolando; "pode?": congela. "Só ... liberação" = carimbo; o avião vai para o canto; "primeiros dias" =
     calendário vira as folhas; "incha" = halo âmbar pulsando nos dedos que saem do gesso; "Pergunte" = o busto de
     quem engessou acende com um balão de conversa (três pontinhos, sem texto); "companhia aérea" = balão no
     avião também.
  4. passear com a perna apoiada para cima -> VALIDADO. Parque; criança sentada no carrinho de puxar, a perna
     engessada esticada para a frente; "Passear" = árvores passam e as rodas giram; "perna" = contorno branco;
     "apoiada" = a almofada entra embaixo da panturrilha; "cima" = a perna sobe na almofada e uma seta sobe;
     "pode?": congela. VALIDADO: contorno verde e visto.
  Apito final e a TV desliga; "Dedos" = três discos com o pé engessado; "roxos" = dedinhos arroxeados (lilás de
  desenho); "frios" = floco de neve; "dormentes" = faíscas de formigamento; "pronto-socorro" = placa âmbar com
  cruz branca e PRONTO-SOCORRO NA HORA; "hora" = os sinais pulsam e o selo CHAMA O VAR acende; CTA.
Guardrails: pele OPACA de desenho; nenhum osso, exame, número, régua ou medição; nenhum rosto; nenhuma marca ou
logo (avião sem nome); sem sangue, sem ferida desenhada, sem vermelho (âmbar só em círculos, halos e alerta);
ciano = grafismo do VAR; verde = VALIDADO; amarelo = SÓ COM LIBERAÇÃO. Todo texto desenhado está em ep["tela"].
"""
import math

import numpy as np
import skia

from . import cf_var_pe_chato as PC
from .cf_alongamento import CX, F_BLACK, F_SEMI, clamp, e_back, e_inout, e_out, lerp, paint, prog, texto
from .cf_var_correr_fratura import GK_NORMAL, gesso, gesso_path, perna_k
from .cf_var_gesso import _icone_floco
from .cf_var_pe_chato import (AMBAR, CARTAO, CIANO, JAN, JAN_R, JCX, JCY, JX0, JX1, JY0, JY1, TEAL, VERDE, Pe, _c,
                              _transf, aplica, busto, calendario, canela, capa, carimbo_cor, circulo_tele,
                              corpo_baixo, fundo, icone_pausa, icone_rebobina, interface_var, janela, joelho, lerp3,
                              marca_ok, moldura, na_tela, poli, rr_path, ruido_vhs, selo_serie, selo_var,
                              short_perna, sombra_pe, uniao, vinheta)
from .cf_var_tenis import (Jogo, chip_estado, congelado, estrela_impacto, fazer_render_jogo, jogo_sons_base,
                           lance_de, rotulo_lance, tempo_cena)

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    # lance 1 — piscina
    "chama": ("chama", 1, False), "var": ("var", 1, False), "entrar": ("entrar", 1, False),
    "piscina": ("piscina", 1, False), "saco": ("saco", 1, False), "plastico": ("plástico", 1, False),
    "gesso1": ("gesso", 1, False), "pode1": ("pode", 1, False), "anulado1": ("anulado", 1, False),
    "entra1": ("entra", 1, False), "agua": ("água", 1, False), "forro": ("forro", 1, False),
    "umido": ("úmido", 1, False), "machuca": ("machuca", 1, False), "pele": ("pele", 1, False),
    # lance 2 — praia
    "gesso2": ("gesso", 2, False), "areia": ("areia", 1, False), "praia": ("praia", 1, False),
    "pode2": ("pode", 2, False), "anulado2": ("anulado", 2, False), "grao": ("grão", 1, False),
    "entra2": ("entra", 2, False), "vira": ("vira", 1, False), "ferida": ("ferida", 1, False),
    # lance 3 — avião
    "aviao": ("avião", 1, False), "logo": ("logo", 1, False), "engessar": ("engessar", 1, False),
    "pode3": ("pode", 3, False), "so": ("só", 1, False), "liberacao": ("liberação", 1, False),
    "primeiros": ("primeiros", 1, False), "dias": ("dias", 1, False), "membro": ("membro", 1, False),
    "incha": ("incha", 1, False), "pergunte": ("pergunte", 1, False), "engessou": ("engessou", 1, False),
    "companhia": ("companhia", 1, False), "aerea": ("aérea", 1, False),
    # lance 4 — passeio com a perna para cima
    "passear": ("passear", 1, False), "perna": ("perna", 1, False), "apoiada": ("apoiada", 1, False),
    "cima": ("cima", 1, False), "pode4": ("pode", 4, False), "validado": ("validado", 1, False),
    # sinais de alerta
    "dedos": ("dedos", 1, False), "roxos": ("roxos", 1, False), "frios": ("frios", 1, False),
    "dormentes": ("dormentes", 1, False), "hora": ("hora", 1, False), "manda": ("manda", 1, False),
}
FIM_DE = ("pode1", "pode2", "pode3", "pode4", "pele", "ferida", "aerea", "validado", "hora")
DESTAQUE = {"var", "piscina", "saco", "água", "úmido", "machuca", "areia", "grão", "ferida", "avião", "liberação",
            "incha", "pergunte", "perna", "apoiada", "cima", "roxos", "frios", "dormentes", "pronto-socorro", "hora"}

T_LANCE = ("LANCE 1", "LANCE 2", "LANCE 3", "LANCE 4")
T_ANUL = "ANULADO"
T_VALID = "VALIDADO"
T_LIB = "SÓ COM LIBERAÇÃO"
T_SINAIS = ("ROXOS", "FRIOS", "DORMENTES")
T_PS = "PRONTO-SOCORRO NA HORA"
T_ILUS = "DESENHO ILUSTRATIVO"

AMARELO = "#FFD84D"                                   # SÓ COM LIBERAÇÃO (nem âmbar do ANULADO, nem verde)
MOLHADO, MOLHADO_ESC = "#A3A099", "#85827A"           # gesso úmido (cinza-bege, nunca vermelho)
INTERIOR = "#3E352E"
AGUA, AGUA_ESC, AGUA_CL = "#3FA9E0", "#2A7FB0", "#BFE9FF"
AZULEJO, REJUNTE = "#CDEBF5", "#A9D3E3"
BORDA, BORDA_ESC = "#F4F1EA", "#CFC8BA"
CROMO, CROMO_ESC = "#DCE4EC", "#8E9CAA"
SACO, SACO_BORDA, ELAST = "#E6F6FF", "#7FB8DC", "#5E9CC8"
CEU_A, CEU_B = "#8FD0F5", "#E2F4FF"
MAR, MAR_CL = "#3FA3CF", "#7FCBEA"
AREIA, AREIA_CL, AREIA_ESC = "#EAD2A0", "#F4E3BF", "#CDB07A"
GRAO, GRAO_LINHA = "#E9C98C", "#8E6A36"
GSOL_A, GSOL_B = "#FFFFFF", "#5FC4B6"                 # guarda-sol branco e teal (nada de vermelho)
AV, AV_ESC, AV_JAN = "#F7FAFC", "#B8C6D3", "#7FB9E0"
GRAMA, GRAMA_CL, GRAMA_ESC = "#6DBE6A", "#8ED48A", "#4C9C4B"
CAMINHO, CAMINHO_ESC = "#E6DCC8", "#C9BCA2"
CARRO, CARRO_CL, CARRO_ESC = "#4F86C6", "#79A6DA", "#33639C"
RODA, RODA_CUBO = "#2E3440", "#C9D3DD"
ALMOF, ALMOF_CL, ALMOF_ESC = "#F2C14E", "#F8DA8A", "#C99A2C"
ROXO_DEDO = "#8C6CC4"                                 # dedinhos arroxeados (lilás de desenho)

ESC3 = PC.ESC3
Y3 = PC.Y3
Y_T = PC.Y_TORN3
HIP_Y = PC.HIP3_Y


def _pe_largo(pe, larg):
    pc, _ = PC.pe_paths(pe)
    pt = skia.Paint(); pt.setStyle(skia.Paint.kStroke_Style); pt.setStrokeWidth(larg)
    pt.setStrokeJoin(skia.Paint.kRound_Join)
    out = skia.Path(); pt.getFillPath(pc, out)
    return uniao(pc, out)


def eixo_canela(hip, pe):
    s = pe.esc
    kx, ky = joelho(hip[0], hip[1], pe.ax, pe.ay, PC.L1 * PC.LK * s, PC.L2 * PC.LK * s)
    dx, dy = pe.ax - kx, pe.ay - ky; L = math.hypot(dx, dy) or 1.0
    return (kx, ky), (dx / L, dy / L)


def brilho_corre(cv, path, k, a=1.0):
    """Uma faixa branca que corre o gesso (sem texto)."""
    if not 0 < k < 1:
        return
    b = path.getBounds()
    x = lerp(b.left() - 80, b.right() + 80, k)
    cv.save(); cv.clipPath(path, skia.ClipOp.kIntersect, True)
    sh = skia.GradientShader.MakeLinear([skia.Point(x - 60, 0), skia.Point(x + 60, 0)],
                                        [_c("#FFFFFF", 0), _c("#FFFFFF", int(200 * a)), _c("#FFFFFF", 0)])
    cv.drawRect(b.makeOutset(40, 40), paint("#FFFFFF", shader=sh))
    cv.restore()


def gesso_umido(cv, gp, k, t):
    """O gesso escurece de baixo para cima (forro úmido): manchas cinza-bege, nada de vermelho."""
    if k <= 0:
        return
    b = gp.getBounds()
    y = lerp(b.bottom() + 10, b.top() - 10, k)
    cv.save(); cv.clipPath(gp, skia.ClipOp.kIntersect, True)
    cv.clipRect(skia.Rect(b.left() - 50, y, b.right() + 50, b.bottom() + 50), skia.ClipOp.kIntersect, True)
    cv.drawRect(b.makeOutset(40, 40), paint(MOLHADO, 225))
    rng = np.random.default_rng(5)
    for _ in range(14):
        cx = float(rng.uniform(b.left(), b.right())); cy = float(rng.uniform(b.top(), b.bottom()))
        r = float(rng.uniform(14, 34))
        cv.drawOval(skia.Rect(cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), paint(MOLHADO_ESC, 200, blur=4))
    cv.restore()
    # a frente úmida, ondulada
    cv.save(); cv.clipPath(gp, skia.ClipOp.kIntersect, True)
    w = [(b.left() - 20 + i * 12, y + 5 * math.sin(i * 0.9 + t * 4)) for i in range(int((b.width() + 40) / 12) + 2)]
    cv.drawPath(poli(w, False), paint(MOLHADO_ESC, 230, "stroke", 4))
    cv.restore()


# ================================================================== LANCE 1 — a piscina (em corte, com escadinha)
Y_DECK = Y3 - 400.0                 # a borda da piscina
Y_W = Y_DECK + 24.0                 # a superfície da água
WALL_X = 470.0                      # a parede da piscina (à esquerda é a borda)
X1 = 600.0                          # quadril quando a criança já está na água
ESCADA = (515.0, 560.0)             # os dois corrimãos


def piscina_fundo(cv):
    # céu claro
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 300), skia.Point(0, Y_DECK)], [_c(CEU_A), _c(CEU_B)])
    cv.drawRect(skia.Rect(-600, -400, 2200, Y_DECK), paint(CEU_A, shader=sh))
    # parede do fundo da piscina (azulejos) e o piso dela
    cv.drawRect(skia.Rect(WALL_X, Y_DECK, 2200, Y3 + 40), paint(AZULEJO))
    x = WALL_X
    while x < 2200:
        cv.drawLine(x, Y_DECK, x, Y3 + 40, paint(REJUNTE, 255, "stroke", 3)); x += 70
    y = Y_DECK + 70
    while y < Y3 + 40:
        cv.drawLine(WALL_X, y, 2200, y, paint(REJUNTE, 255, "stroke", 3)); y += 70
    cv.drawRect(skia.Rect(WALL_X, Y3, 2200, 1700), paint("#B6DCEA"))
    cv.drawLine(WALL_X, Y3, 2200, Y3, paint(REJUNTE, 255, "stroke", 5))
    # a borda da esquerda (bloco do deck) e a pedra da borda ao longo do fundo
    cv.drawRect(skia.Rect(-600, Y_DECK, WALL_X, 1700), paint("#D8D2C6"))
    for yy in range(int(Y_DECK) + 60, 1700, 60):
        cv.drawLine(-600, yy, WALL_X, yy, paint("#C4BDAF", 255, "stroke", 3))
    cv.drawRect(skia.Rect(-600, Y_DECK - 18, 2200, Y_DECK + 8), paint(BORDA))
    cv.drawLine(-600, Y_DECK + 8, 2200, Y_DECK + 8, paint(BORDA_ESC, 255, "stroke", 4))
    cv.drawLine(WALL_X, Y_DECK, WALL_X, 1700, paint(BORDA_ESC, 255, "stroke", 5))
    # a escadinha (corrimãos cromados que curvam sobre a borda + degraus)
    for x in ESCADA:
        p = skia.Path(); p.moveTo(x - 70, Y_DECK - 4); p.cubicTo(x - 70, Y_DECK - 120, x, Y_DECK - 120, x, Y_DECK - 40)
        p.lineTo(x, Y3 - 40)
        cv.drawPath(p, paint(CROMO_ESC, 255, "stroke", 16))
        cv.drawPath(p, paint(CROMO, 255, "stroke", 9))
    for yy in (Y_DECK + 90, Y_DECK + 190, Y_DECK + 290):
        cv.drawRect(skia.Rect(ESCADA[0] - 6, yy, ESCADA[1] + 6, yy + 12), paint(CROMO_ESC))


def piscina_agua(cv, t, aneis):
    """A água por cima de tudo o que está dentro da piscina (translúcida), superfície ondulada e anéis."""
    top = []
    for i in range(80):
        x = WALL_X + i * 22
        top.append((x, Y_W + 5 * math.sin(x * 0.03 + t * 3)))
    p = poli(top + [(WALL_X + 79 * 22, 1700), (WALL_X, 1700)])
    cv.drawPath(p, paint(AGUA, 105))
    cv.save(); cv.clipPath(p, skia.ClipOp.kIntersect, True)
    for i in range(7):                               # reflexos ondulados
        y = Y_W + 70 + i * 70
        w = [(WALL_X + j * 30, y + 8 * math.sin(j * 0.7 + t * 2 + i)) for j in range(60)]
        cv.drawPath(poli(w, False), paint(AGUA_CL, 55, "stroke", 5))
    cv.restore()
    cv.drawPath(poli(top, False), paint("#FFFFFF", 230, "stroke", 5))
    for (x, k) in aneis:
        if 0 < k < 1:
            r = 40 + 160 * k
            cv.drawOval(skia.Rect(x - r, Y_W - r * 0.16, x + r, Y_W + r * 0.16), paint("#FFFFFF", int(230 * (1 - k)), "stroke", 5))


def saco_path(hip, pe):
    """O saco plástico: envolve o gesso todo (com os dedos) e fecha num elástico logo acima do gesso."""
    s = pe.esc; g = GK_NORMAL * s
    (kx, ky), (ux, uy) = eixo_canela(hip, pe)
    x0, y0 = kx + ux * 10 * s, ky + uy * 10 * s
    cano = canela(x0, y0, pe.ax, pe.ay, PC.R_JOE * g + 19 * s, PC.R_TOR * g + 24 * s, PC.BOJO * g)
    return uniao(cano, _pe_largo(pe, 46 * s)), (x0, y0), (ux, uy), PC.R_JOE * g + 19 * s


def saco(cv, hip, pe, k, elast, t):
    """Saco transparente (desenho): brilho branco, borda azul e o elástico; aparece subindo do pé (`k`)."""
    if k <= 0:
        return None
    sp, tie, (ux, uy), rw = saco_path(hip, pe)
    b = sp.getBounds()
    cv.save()
    y_corte = lerp(b.bottom() + 10, b.top() - 30, e_inout(k))
    cv.clipRect(skia.Rect(b.left() - 80, y_corte, b.right() + 80, b.bottom() + 80), skia.ClipOp.kIntersect, True)
    cv.drawPath(sp, paint(SACO, 95))
    cv.save(); cv.clipPath(sp, skia.ClipOp.kIntersect, True)
    for i in range(4):                               # vincos e brilhos do plástico
        off = -60 + i * 40
        p = skia.Path()
        p.moveTo(tie[0] + off, tie[1] + 40); p.cubicTo(tie[0] + off + 30, tie[1] + 160, tie[0] + off - 10, tie[1] + 260,
                                                      tie[0] + off + 20, tie[1] + 380)
        cv.drawPath(p, paint("#FFFFFF", 150 if i % 2 == 0 else 80, "stroke", 6 if i % 2 == 0 else 3))
    cv.restore()
    cv.drawPath(sp, paint(SACO_BORDA, 230, "stroke", 3.5))
    cv.restore()
    if elast > 0:                                    # elástico + franzido de plástico acima dele
        nx, ny = -uy, ux
        e = clamp(elast, 0, 1.2)
        w = rw * lerp(1.25, 1.0, e_out(clamp(elast)))
        p0 = (tie[0] + nx * w, tie[1] + ny * w); p1 = (tie[0] - nx * w, tie[1] - ny * w)
        for i in range(5):
            u = (i + 0.5) / 5
            bx, by = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
            fr = poli([(bx - nx * 10, by - ny * 10), (bx - ux * 36 * e + nx * 3, by - uy * 36 * e), (bx + nx * 10, by + ny * 10)])
            cv.drawPath(fr, paint(SACO, int(150 * clamp(e))))
            cv.drawPath(fr, paint(SACO_BORDA, int(220 * clamp(e)), "stroke", 2.5))
        cv.drawLine(*p0, *p1, paint(CARTAO, int(120 * clamp(e)), "stroke", 15))
        cv.drawLine(*p0, *p1, paint(ELAST, int(255 * clamp(e)), "stroke", 10))
    return sp, tie, (ux, uy), rw


def gotas_entrando(cv, tie, u, rw, k, a, t):
    """Gotas e setas brancas passando pelo elástico, de fora para dentro do saco."""
    if a <= 0:
        return
    ux, uy = u; nx, ny = -uy, ux
    for i, off in enumerate((-0.6, 0.0, 0.6)):
        f = ((t * 1.3 + i * 0.33) % 1.0)
        bx, by = tie[0] + nx * rw * off, tie[1] + ny * rw * off
        x = bx + ux * lerp(-70, 90, f); y = by + uy * lerp(-70, 90, f)
        aa = a * math.sin(math.pi * f)
        cv.save(); cv.translate(x, y); cv.rotate(math.degrees(math.atan2(uy, ux)) - 90)
        gota = skia.Path(); gota.moveTo(0, -20); gota.cubicTo(10, -6, 13, 4, 0, 13); gota.cubicTo(-13, 4, -10, -6, 0, -20)
        cv.scale(1, -1)
        cv.drawPath(gota, paint("#FFFFFF", int(255 * aa)))
        cv.drawPath(gota, paint(AGUA_ESC, int(255 * aa), "stroke", 3))
        cv.restore()
    # seta branca entrando
    sx0, sy0 = tie[0] - ux * 110 + (-uy) * (rw + 46), tie[1] - uy * 110 + ux * (rw + 46)
    sx1, sy1 = tie[0] + ux * 40 + (-uy) * (rw - 20), tie[1] + uy * 40 + ux * (rw - 20)
    kk = clamp(k)
    ex, ey = lerp(sx0, sx1, kk), lerp(sy0, sy1, kk)
    cv.drawLine(sx0, sy0, ex, ey, paint(CARTAO, int(150 * a), "stroke", 14))
    cv.drawLine(sx0, sy0, ex, ey, paint("#FFFFFF", int(255 * a), "stroke", 7))
    PC.ponta(cv, ex, ey, math.atan2(sy1 - sy0, sx1 - sx0), 24, "#FFFFFF", a)


def agua_no_saco(cv, sp, nivel):
    """A água que entrou fica no fundo do saco (azul mais forte) e sobe com `nivel`."""
    if nivel <= 0:
        return
    b = sp.getBounds()
    y = lerp(b.bottom(), b.bottom() - 150, nivel)
    cv.save(); cv.clipPath(sp, skia.ClipOp.kIntersect, True)
    cv.drawRect(skia.Rect(b.left() - 20, y, b.right() + 20, b.bottom() + 20), paint(AGUA_ESC, 70))
    cv.drawLine(b.left() - 20, y, b.right() + 20, y, paint("#FFFFFF", 220, "stroke", 4))
    cv.restore()


def estado_l1(ts, t, T):
    e = {}
    E = T["entrar"]
    kx = e_inout(prog(ts, E - 0.05, E + 0.6))
    ky = e_inout(prog(ts, E + 0.3, T["pode1"] - 0.08))
    e["hip"] = (X1 + lerp(-230.0, 0.0, kx), HIP_Y + lerp(-(Y3 - Y_DECK), 0.0, ky) + 4 * math.sin(ts * 3))
    e["passo"] = math.sin(math.pi * kx)
    e["saco"] = prog(ts, T["saco"] - 0.1, T["plastico"] + 0.05)
    e["elast"] = e_back(prog(ts, T["plastico"] - 0.05, T["plastico"] + 0.25))
    e["brilho"] = prog(ts, T["gesso1"] - 0.05, T["gesso1"] + 0.5)
    e["aneis"] = [(X1 - 60, prog(ts, T["piscina"] + 0.05 * i, T["piscina"] + 0.9 + 0.05 * i)) for i in range(2)] + \
                 [(X1 + 60, prog(ts, T["piscina"] + 0.25, T["piscina"] + 1.15))]
    e["entra"] = janela(t, T["entra1"] - 0.08, T["gesso2"] - 0.1, 0.15, 0.2)
    e["entra_k"] = e_out(prog(t, T["entra1"] - 0.08, T["entra1"] + 0.35))
    e["agua"] = e_inout(prog(t, T["agua"] - 0.05, T["forro"] + 0.1))
    e["umido"] = e_inout(prog(t, T["forro"] - 0.05, T["machuca"] - 0.05))
    e["borda"] = janela(t, T["machuca"] - 0.05, T["gesso2"] - 0.05, 0.15, 0.2)
    return e


def cena_l1(cv, t, T, cam, ts):
    e = estado_l1(ts, t, T)
    cv.save(); aplica(cv, cam)
    piscina_fundo(cv)
    hip = e["hip"]
    yt = hip[1] - HIP_Y + Y_T
    lift = 46 * e["passo"]
    perto = Pe(hip[0] + 30, yt - lift, -8 * e["passo"], 0, 0.25, ESC3)
    longe = Pe(hip[0] - 4 + PC.LONGE_DX, yt + PC.LONGE_DY, 0, 0, 0.25, ESC3)
    hip_p = (hip[0] - 18, hip[1]); hip_l = (hip[0] - 18 + PC.LONGE_DX, hip[1] + PC.LONGE_DY)
    kl, _ = perna_k(cv, hip_l, longe, GK_NORMAL, longe=True)
    short_perna(cv, hip_l, kl, ESC3, longe=True)
    kp, _ = perna_k(cv, hip_p, perto, GK_NORMAL)
    gp, topo, _ = gesso_path(hip_p, perto)
    gesso(cv, gp)
    brilho_corre(cv, gp, e["brilho"])
    corpo_baixo(cv, hip_p, ESC3)
    short_perna(cv, hip_p, kp, ESC3)
    info_s = saco(cv, hip_p, perto, e["saco"], e["elast"], t)
    if info_s is not None:
        agua_no_saco(cv, info_s[0], e["agua"])
    piscina_agua(cv, t, e["aneis"])
    gesso_umido(cv, gp, e["umido"], t)          # por cima da água: o escurecido do gesso tem de ser lido
    if info_s is not None and e["entra"] > 0:
        gotas_entrando(cv, info_s[1], info_s[2], info_s[3], e["entra_k"], e["entra"], t)
    cv.restore()
    return {"e": e, "pe": perto, "topo": topo, "gp": gp, "hip": hip_p}


def cam_l1(ts, t, T, e):
    hx, hy = e["hip"]
    dy = hy - HIP_Y
    base = (1.15, 590.0 + 0.4 * (hx - X1), 900.0 + 0.8 * dy)
    cheg = prog(t, T["pode1_fim"], T["anulado1"])
    if t < T["anulado1"]:
        base = (base[0] * (1 + 0.05 * e_inout(cheg)),) + base[1:]
    return base


# ================================================================== LANCE 2 — a praia
X2 = 470.0
Y_HORIZ = 760.0
Y_AREIA = 850.0


def praia(cv, t, ts, T, e):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 300), skia.Point(0, Y_HORIZ)], [_c(CEU_A), _c(CEU_B)])
    cv.drawRect(skia.Rect(-600, -400, 2200, Y_HORIZ), paint(CEU_A, shader=sh))
    if e["sol"] > 0:
        cv.drawCircle(150, 470, 170, paint("#FFF4C2", int(120 * e["sol"]), blur=50))
        cv.drawCircle(150, 470, 70, paint("#FFE57A", int(255 * e["sol"])))
    cv.drawRect(skia.Rect(-600, Y_HORIZ, 2200, Y_AREIA), paint(MAR))
    for i in range(6):
        y = Y_HORIZ + 12 + i * 14
        x0 = -600 + ((ts * 40 * (1 + i % 2)) % 160)
        while x0 < 2200:
            cv.drawLine(x0, y, x0 + 70, y, paint(MAR_CL, 200, "stroke", 4)); x0 += 160
    sh = skia.GradientShader.MakeLinear([skia.Point(0, Y_AREIA), skia.Point(0, 1400)], [_c(AREIA_CL), _c(AREIA)])
    cv.drawRect(skia.Rect(-600, Y_AREIA, 2200, 1700), paint(AREIA, shader=sh))
    w = [(-600 + i * 40, Y_AREIA + 6 * math.sin(i * 0.8 + ts * 2)) for i in range(72)]
    cv.drawPath(poli(w, False), paint("#FFFFFF", 220, "stroke", 7))
    rng = np.random.default_rng(3)
    for _ in range(260):
        x = float(rng.uniform(-300, 1500)); y = float(rng.uniform(Y_AREIA + 20, 1500))
        cv.drawCircle(x, y, float(rng.uniform(1.5, 3.5)), paint(AREIA_ESC, 200))
    # guarda-sol (abre em "praia")
    k = clamp(e["guarda"], 0, 1.15)
    if k > 0:
        px, py = 900.0, 640.0
        cv.drawLine(px, py, px + 30, Y3 - 10, paint("#8E9AA6", 255, "stroke", 10))
        cv.save(); cv.translate(px, py); cv.scale(k, k)
        cv.drawOval(skia.Rect(-60, Y3 - 10 - py - 30, 260, Y3 - 10 - py + 30), paint("#000000", 40, blur=10))
        cop = skia.Path(); cop.moveTo(-230, 40); cop.quadTo(0, -170, 230, 40)
        for i in range(6):
            x0 = -230 + i * 460 / 6
            gom = skia.Path(); gom.moveTo(0, -120); gom.lineTo(x0, 40); gom.lineTo(x0 + 460 / 6, 40); gom.close()
            cv.save(); cv.clipPath(cop, skia.ClipOp.kIntersect, True)
            cv.drawPath(gom, paint(GSOL_A if i % 2 == 0 else GSOL_B))
            cv.restore()
        cv.drawPath(cop, paint("#3E9C90", 255, "stroke", 4))
        cv.restore()


def grao(cv, x, y, r, a):
    cv.drawCircle(x, y, r, paint(GRAO, int(255 * a)))
    cv.drawCircle(x, y, r, paint(GRAO_LINHA, int(255 * a), "stroke", 2.4))
    cv.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.3, paint("#FFF3D6", int(220 * a)))


def estado_l2(ts, t, T):
    e = {}
    e["sprinkle"] = prog(ts, T["areia"] - 0.05, T["areia"] + 0.7)
    e["guarda"] = e_back(prog(ts, T["praia"] - 0.12, T["praia"] + 0.3))
    e["sol"] = prog(ts, T["praia"] - 0.05, T["praia"] + 0.3)
    e["zoom"] = e_inout(prog(t, T["grao"] - 0.3, T["grao"] + 0.25))
    e["sobe"] = e_out(prog(t, T["grao"] - 0.05, T["grao"] + 0.35))
    e["entra"] = e_inout(prog(t, T["entra2"] - 0.1, T["entra2"] + 0.4))
    e["graos_a"] = janela(t, T["grao"] - 0.1, T["vira"] + 0.2, 0.1, 0.2) * (1 - prog(e["entra"], 0.75, 1.0))
    e["ferida"] = janela(t, T["vira"] - 0.05, T["aviao"] - 0.05, 0.15, 0.2)
    return e


def cena_l2(cv, t, T, cam, ts):
    e = estado_l2(ts, t, T)
    cv.save(); aplica(cv, cam)
    praia(cv, t, ts, T, e)
    hip = (X2, HIP_Y)
    perto = Pe(X2 + 30, Y_T, 0, 0, 0.25, ESC3)
    longe = Pe(X2 - 4 + PC.LONGE_DX, Y_T + PC.LONGE_DY, 0, 0, 0.25, ESC3)
    hip_p = (hip[0] - 18, hip[1]); hip_l = (hip[0] - 18 + PC.LONGE_DX, hip[1] + PC.LONGE_DY)
    sombra_pe(cv, longe, Y3 + PC.LONGE_DY, 0.6, longe.arco)
    sombra_pe(cv, perto, Y3, 0.6, perto.arco)
    kl, _ = perna_k(cv, hip_l, longe, GK_NORMAL, longe=True)
    short_perna(cv, hip_l, kl, ESC3, longe=True)
    kp, _ = perna_k(cv, hip_p, perto, GK_NORMAL)
    gp, topo, _ = gesso_path(hip_p, perto)
    gesso(cv, gp)
    # a fresta da ponta do gesso (onde os dedos saem): traço escuro
    cv.save(); cv.clipPath(gp, skia.ClipOp.kIntersect, True)
    a0 = perto.ponto(63, -40); a1 = perto.ponto(63, 56)
    cv.drawLine(*a0, *a1, paint(INTERIOR, 200, "stroke", 4))
    cv.restore()
    corpo_baixo(cv, hip_p, ESC3)
    short_perna(cv, hip_p, kp, ESC3)
    # "areia": grãozinhos pulam em volta dos pés
    sp = e["sprinkle"]
    if 0 < sp < 1:
        for i in range(9):
            ang = math.radians(-160 + i * 18)
            d = 60 + 90 * sp
            x = perto.ax + 40 + d * math.cos(ang); y = Y3 - 10 + d * math.sin(ang) * 0.8 + 140 * sp * sp
            grao(cv, x, y, 6, 1 - sp)
    # "grão": cinco grãos sobem da areia e entram pela borda da ponta do gesso
    alvo = perto.ponto(66, 12)
    if e["graos_a"] > 0:
        for i in range(5):
            x0 = alvo[0] + 30 + 22 * i; y0 = Y3 + 6
            xs, ys = x0 - 10 * i, y0 - 70 - 18 * (i % 2)
            x = lerp(x0, xs, e["sobe"]); y = lerp(y0, ys, e["sobe"])
            ke = clamp(e["entra"] * 1.3 - i * 0.07)
            x = lerp(x, alvo[0] + 6, ke); y = lerp(y, alvo[1] - 26 + 13 * i, ke)
            grao(cv, x, y, lerp(11, 6, ke), e["graos_a"])
    cv.restore()
    return {"e": e, "pe": perto, "topo": topo, "alvo": alvo, "hip": hip_p}


CAM_L2 = (1.3, 520.0, 930.0)


def cam_l2(t, T):
    perto = Pe(X2 + 30, Y_T, 0, 0, 0.25, ESC3)
    ax, ay = perto.ponto(66, 12)
    z = e_inout(prog(t, T["grao"] - 0.3, T["grao"] + 0.25))
    base = lerp3(CAM_L2, (2.1, ax + 30, ay - 60), z)
    cheg = prog(t, T["pode2_fim"], T["anulado2"])
    if t < T["anulado2"]:
        base = (base[0] * (1 + 0.05 * e_inout(cheg)),) + base[1:]
    return base


# ================================================================== LANCE 3 — o avião (telão)
def nuvem(cv, x, y, s, a):
    for dx, dy, r in ((-60, 10, 46), (-10, -14, 60), (50, 6, 48), (95, 18, 34), (-100, 22, 30)):
        cv.drawCircle(x + dx * s, y + dy * s, r * s, paint("#FFFFFF", int(235 * a)))


def aviaozao(cv, x, y, esc, ang, a):
    """Avião de perfil, sem nome, sem logo: fuselagem branca, janelinhas, asa e cauda teal."""
    if a <= 0:
        return
    aa = int(255 * a)
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(esc, esc)
    cv.drawOval(skia.Rect(-190, 50, 190, 70), paint("#000000", int(30 * a), blur=10))
    cauda = poli([(-150, -10), (-196, -96), (-160, -96), (-104, -14)])
    cv.drawPath(cauda, paint(TEAL, aa)); cv.drawPath(cauda, paint("#3E9C90", aa, "stroke", 3))
    asa_t = poli([(-20, 0), (40, -54), (66, -54), (40, 4)])
    cv.drawPath(asa_t, paint(AV_ESC, aa))
    fus = rr_path(-180, -28, 190, 30, 29)
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -28), skia.Point(0, 30)], [_c("#FFFFFF"), _c(AV), _c(AV_ESC)], [0, 0.5, 1])
    cv.drawPath(fus, paint(AV, aa, shader=sh))
    cv.drawPath(fus, paint("#8E9CAA", aa, "stroke", 3))
    cv.drawLine(-170, 8, 180, 8, paint(TEAL, aa, "stroke", 5))
    for i in range(9):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-120 + i * 30, -12, -106 + i * 30, 0), 4, 4), paint(AV_JAN, aa))
    cv.drawPath(poli([(152, -14), (176, -14), (186, -2), (152, -2)]), paint(AV_JAN, aa))
    asa = poli([(-10, 10), (60, 10), (-30, 86), (-62, 86)])
    cv.drawPath(asa, paint("#C9D4DE", aa)); cv.drawPath(asa, paint("#8E9CAA", aa, "stroke", 3))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-4, 36, 50, 56), 10, 10), paint("#9AA8B5", aa))
    cv.drawPath(poli([(-176, 0), (-150, 2), (-150, 24), (-170, 20)]), paint(TEAL, aa))
    cv.restore()


def balao(cv, x, y, esc, a, t, lado=1):
    """Balão de conversa SEM texto: três pontinhos que piscam em sequência."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    rr = rr_path(-70, -44, 70, 34, 26)
    cauda = poli([(-24 * lado, 30), (-50 * lado, 66), (2 * lado, 32)])
    corpo_ = uniao(rr, cauda)
    cv.drawPath(corpo_, paint("#000000", int(90 * a), blur=10))
    cv.drawPath(corpo_, paint("#FFFFFF", int(250 * a)))
    cv.drawPath(corpo_, paint(TEAL, int(255 * a), "stroke", 4))
    for i in range(3):
        k = 0.5 + 0.5 * math.sin(t * 7 - i * 0.9)
        cv.drawCircle(-32 + 32 * i, -5 - 5 * k, 10, paint(CARTAO, int(255 * a * (0.5 + 0.5 * k))))
    cv.restore()


def perninha_gesso(cv, x, y, esc, a, enrola=1.0, dedos_cor=None, dedos_a=0.0):
    """Perninha de criança (bermuda, perna, pé) com gesso abaixo do joelho e os dedos de fora; o gesso pode
    estar se enrolando (`enrola`: 0..1, de cima para baixo). Devolve o pé (Pe)."""
    pe = Pe(x - 10, y + 100 * esc / 0.62, 0, 0, 0.2, esc)
    hip = (x - 16, pe.ay - (PC.L1 + PC.L2 - 4) * PC.LK * esc)
    joe, corpo = perna_k(cv, hip, pe, GK_NORMAL)
    if dedos_cor and dedos_a > 0:
        dedos_tinta(cv, pe, dedos_cor, dedos_a)
    short_perna(cv, hip, joe, esc)
    gp, topo, _ = gesso_path(hip, pe)
    if enrola > 0:
        b = gp.getBounds()
        cv.save()
        cv.clipRect(skia.Rect(b.left() - 40, b.top() - 10, b.right() + 40, lerp(b.top() - 10, b.bottom() + 10, enrola)),
                    skia.ClipOp.kIntersect, True)
        gesso(cv, gp, a)
        cv.restore()
    return pe, gp


def dedos_tinta(cv, pe, cor, a):
    """Pinta SÓ os dedinhos (o que sai do gesso) com um véu de cor (lilás = arroxeado; desenho)."""
    pc, dinhos = PC.pe_paths(pe)
    zona = _transf(rr_path(60, -200, 300, 200, 0), pe.m())
    for p in [pc] + list(dinhos):
        q = skia.Op(p, zona, skia.PathOp.kIntersect_PathOp)
        if q:
            cv.drawPath(q, paint(cor, int(200 * a)))


def cartao_perna(cv, x, y, esc, a, enrola, incha, t):
    if a <= 0:
        return None
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-150, -170, 150, 170), 26, 26)
    cv.drawRRect(rr, paint("#000000", int(90 * a), blur=12))
    cv.drawRRect(rr, paint("#EEF3F8", int(245 * a)))
    cv.save(); cv.clipRRect(rr, True)
    pe, gp = perninha_gesso(cv, 0, -40, 0.85, a, enrola)
    brilho_corre(cv, gp, prog(enrola, 0.6, 1.0) if enrola < 1 else 0)
    cv.restore()
    cv.drawRRect(rr, paint(TEAL, int(255 * a), "stroke", 4))
    if incha > 0:                                  # halo âmbar pulsando nos dedos + setinhas para fora
        dx, dy = pe.ponto(92, 16)
        pul = 1 + 0.12 * math.sin(t * 7)
        r = 48 * pul
        cv.drawOval(skia.Rect(dx - r, dy - r * 0.8, dx + r, dy + r * 0.8), paint(AMBAR, int(90 * incha), blur=8))
        cv.drawOval(skia.Rect(dx - r, dy - r * 0.8, dx + r, dy + r * 0.8), paint(AMBAR, int(255 * incha), "stroke", 5))
        for ang in (-50, 0, 50):
            c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            r0, r1 = r + 8, r + 8 + 26 * pul
            cv.drawLine(dx + r0 * c, dy + r0 * s_ * 0.8, dx + r1 * c, dy + r1 * s_ * 0.8, paint(AMBAR, int(255 * incha), "stroke", 6))
    cv.restore()
    return pe


def estado_l3(ts, t, T):
    e = {}
    A = T["aviao"]
    e["voo"] = e_inout(prog(ts, A - 0.15, T["pode3"] - 0.05))
    e["canto"] = e_inout(prog(t, T["so"] + 0.3, T["liberacao"] + 0.6))
    e["cartao"] = e_back(prog(ts, T["logo"] - 0.1, T["engessar"] + 0.1))
    e["enrola"] = e_inout(prog(ts, T["engessar"] - 0.05, T["engessar"] + 0.55))
    e["cal"] = janela(t, T["primeiros"] - 0.15, T["pergunte"] - 0.05, 0.15, 0.25)
    e["viradas"] = [T["dias"] - 0.05 + 0.22 * i for i in range(2)]
    e["incha"] = janela(t, T["incha"] - 0.08, T["passear"] - 0.1, 0.15, 0.2)
    e["busto"] = e_back(prog(t, T["pergunte"] - 0.1, T["pergunte"] + 0.25))
    e["balao1"] = janela(t, T["engessou"] - 0.25, T["passear"] - 0.1, 0.15, 0.2)
    e["balao2"] = janela(t, T["companhia"] - 0.1, T["passear"] - 0.1, 0.15, 0.2)
    return e


def pos_aviao(e, ts):
    k = e["voo"]
    x = lerp(-160, 600, k); y = lerp(1120, 640, k) - 60 * math.sin(math.pi * k)
    ang = lerp(-18, -10, k)
    esc = 1.15
    if e["canto"] > 0:
        c = e["canto"]
        x, y, ang, esc = lerp(x, 830, c), lerp(y, 470, c), lerp(ang, -4, c), lerp(esc, 0.7, c)
    return x, y + 6 * math.sin(ts * 3), ang, esc


def cena_l3(cv, t, T, ts):
    e = estado_l3(ts, t, T)
    sh = skia.GradientShader.MakeLinear([skia.Point(0, JY0), skia.Point(0, JY1)], [_c(CEU_A), _c(CEU_B)])
    cv.drawRect(skia.Rect(JX0, JY0, JX1, JY1), paint(CEU_A, shader=sh))
    for i, (x0, y0, s) in enumerate(((300, 450, 1.0), (820, 640, 0.8), (150, 860, 0.9), (700, 1020, 1.2), (980, 380, 0.7))):
        x = (x0 - ts * (30 + 12 * i)) % 1400 - 180
        nuvem(cv, x, y0, s, 0.9)
    px, py, ang, esc = pos_aviao(e, ts)
    aviaozao(cv, px, py, esc, ang, 1.0)
    # rastro do avião
    if e["voo"] > 0 and e["canto"] < 1:
        for i in range(3):
            cv.drawLine(px - 230 * esc - 40 * i, py + 30 + 12 * i, px - 330 * esc - 90 * i, py + 70 + 26 * i,
                        paint("#FFFFFF", int(150 * (1 - e["canto"])), "stroke", 6))
    kc = clamp(e["cartao"], 0, 1.2)
    pe = None
    if kc > 0:
        pe = cartao_perna(cv, 300, 900, 1.35 * kc, clamp(kc), e["enrola"], e["incha"], t)
    if e["cal"] > 0:
        calendario(cv, 790, 930, t, e["viradas"], e["cal"], 2.1)
    if e["busto"] > 0:
        kb = clamp(e["busto"], 0, 1.2)
        cv.drawCircle(720, 1010, 150, paint(TEAL, int(60 * clamp(kb)), blur=40))
        busto(cv, 720, 1040 + 30 * (1 - clamp(kb)), 1.6 * kb, TEAL, clamp(kb))
        balao(cv, 870, 880, 0.95, e["balao1"], t, lado=1)
    if e["balao2"] > 0:
        balao(cv, px - 40, py - 140, 0.85, e["balao2"], t, lado=-1)
    return {"e": e, "aviao": (px, py), "pe": pe}


# ================================================================== LANCE 4 — passeio no carrinho, perna para cima
CARRO_X0, CARRO_X1, CARRO_TOPO, CARRO_BASE = 290.0, 860.0, 935.0, 1060.0
RODAS = (380.0, 770.0)
R_RODA = 56.0
HIP4 = (440.0, 905.0)
E4 = 0.9                            # a criança no carrinho, um pouco menor que nos lances 1 e 2


def arvore(cv, x, y, s):
    cv.drawRect(skia.Rect(x - 14 * s, y - 160 * s, x + 14 * s, y), paint("#8A6A4C"))
    for dx, dy, r in ((-40, -190, 70), (30, -210, 80), (0, -260, 70), (60, -160, 56), (-70, -150, 50)):
        cv.drawCircle(x + dx * s, y + dy * s, r * s, paint(GRAMA_ESC))
        cv.drawCircle(x + dx * s - 12 * s, y + dy * s - 12 * s, r * s * 0.6, paint(GRAMA))


def parque(cv, off):
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 400), skia.Point(0, 900)], [_c(CEU_A), _c(CEU_B)])
    cv.drawRect(skia.Rect(-600, -400, 2200, 900), paint(CEU_A, shader=sh))
    for i in range(8):                                    # morrinhos distantes (devagar)
        x = (i * 330 - off * 0.2) % 2640 - 600
        cv.drawOval(skia.Rect(x - 260, 760, x + 260, 1000), paint("#A7D8A0"))
    cv.drawRect(skia.Rect(-600, 880, 2200, 1700), paint(GRAMA))
    for i in range(7):                                    # árvores (meia velocidade)
        x = (i * 380 - off * 0.55) % 2660 - 600
        arvore(cv, x, 905, 1.0 + 0.15 * (i % 2))
    cv.drawRect(skia.Rect(-600, 1040, 2200, 1150), paint(CAMINHO))
    cv.drawLine(-600, 1040, 2200, 1040, paint(CAMINHO_ESC, 255, "stroke", 4))
    cv.drawLine(-600, 1150, 2200, 1150, paint(CAMINHO_ESC, 255, "stroke", 4))
    x = -600 - (off % 120)
    while x < 2200:                                       # pedrinhas do caminho (velocidade cheia)
        cv.drawOval(skia.Rect(x, 1090, x + 30, 1102), paint(CAMINHO_ESC, 200)); x += 120


def roda(cv, x, y, r, ang):
    cv.drawCircle(x, y + 6, r, paint("#000000", 60, blur=6))
    cv.drawCircle(x, y, r, paint(RODA))
    cv.drawCircle(x, y, r * 0.62, paint("#4A5361"))
    for i in range(5):
        a = ang + i * 2 * math.pi / 5
        cv.drawLine(x, y, x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a), paint(RODA_CUBO, 255, "stroke", 5))
    cv.drawCircle(x, y, r * 0.18, paint(RODA_CUBO))


def carrinho_fundo(cv):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CARRO_X0 + 20, CARRO_TOPO - 30, CARRO_X1 - 10, CARRO_TOPO + 30), 14, 14),
                 paint(CARRO_ESC))


def carrinho_frente(cv, rot):
    corpo_ = rr_path(CARRO_X0, CARRO_TOPO, CARRO_X1, CARRO_BASE, 22)
    cv.drawPath(corpo_, paint("#000000", 60, blur=10))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, CARRO_TOPO), skia.Point(0, CARRO_BASE)], [_c(CARRO_CL), _c(CARRO), _c(CARRO_ESC)], [0, 0.4, 1])
    cv.drawPath(corpo_, paint(CARRO, shader=sh))
    cv.drawPath(corpo_, paint(CARRO_ESC, 255, "stroke", 4))
    cv.drawLine(CARRO_X0 + 16, CARRO_TOPO + 14, CARRO_X1 - 16, CARRO_TOPO + 14, paint("#FFFFFF", 120, "stroke", 6))
    # a alça de puxar (sai para a direita, quem puxa fica fora do quadro)
    cv.drawLine(CARRO_X1 - 10, CARRO_BASE - 30, CARRO_X1 + 260, CARRO_TOPO - 200, paint("#5E6B78", 255, "stroke", 12))
    for x in RODAS:
        roda(cv, x, CARRO_BASE + 14, R_RODA, rot)


def almofada(cv, x, y, w, h, a, verde=0.0):
    if a <= 0:
        return
    p = rr_path(x - w / 2, y - h, x + w / 2, y, h * 0.45)
    cv.drawPath(p, paint("#000000", int(60 * a), blur=8))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, y - h), skia.Point(0, y)], [_c(ALMOF_CL), _c(ALMOF), _c(ALMOF_ESC)], [0, 0.5, 1])
    cv.drawPath(p, paint(ALMOF, int(255 * a), shader=sh))
    cv.drawPath(p, paint("#A07A20", int(230 * a), "stroke", 3))
    cv.drawLine(x - w / 2 + 20, y - h / 2, x + w / 2 - 20, y - h / 2, paint("#A07A20", int(90 * a), "stroke", 2.5))


def tronco_e_braco(cv, hip, s):
    """A camiseta lilás continua para cima, para fora do quadro (nada de cabeça nem rosto), e o braço de perto
    apoiado na borda do carrinho (manga curta, mão fechada simples)."""
    hx, hy = hip
    tr = rr_path(hx - 100 * s, -600, hx + 92 * s, hy - 70 * s, 26 * s)
    sh = skia.GradientShader.MakeLinear([skia.Point(hx - 100 * s, 0), skia.Point(hx + 92 * s, 0)],
                                        [_c(PC.CAMISETA_ESC), _c(PC.CAMISETA), _c(PC.CAMISETA_CL), _c(PC.CAMISETA)], [0, 0.3, 0.6, 1])
    cv.drawPath(tr, paint("#000000", 60, blur=10))
    cv.drawPath(tr, paint(PC.CAMISETA, shader=sh))
    cv.drawPath(tr, paint(PC.esc_cor(PC.CAMISETA_ESC, 0.3), 220, "stroke", 3.4 * s))
    ombro = (hx + 10 * s, hy - 330 * s); cot = (hx + 40 * s, hy - 120 * s); mao = (hx + 150 * s, CARRO_TOPO - 4)
    ante = PC.capsula(cot, mao, 50 * s, 42 * s)
    cv.drawPath(ante, paint(PC.PELE)); cv.drawPath(ante, paint(PC.PELE_LINHA, 230, "stroke", 3 * s))
    cv.drawCircle(mao[0] + 8 * s, mao[1] - 4 * s, 30 * s, paint(PC.PELE))
    cv.drawCircle(mao[0] + 8 * s, mao[1] - 4 * s, 30 * s, paint(PC.PELE_LINHA, 230, "stroke", 3 * s))
    braco = PC.capsula(ombro, cot, 62 * s, 52 * s)
    cv.drawPath(braco, paint(PC.PELE)); cv.drawPath(braco, paint(PC.PELE_LINHA, 230, "stroke", 3 * s))
    manga = PC.capsula(ombro, lerp3(ombro, cot, 0.45), 86 * s, 74 * s)
    cv.drawPath(manga, paint(PC.CAMISETA_CL)); cv.drawPath(manga, paint(PC.CAMISETA_ESC, 230, "stroke", 3 * s))


def estado_l4(ts, t, T):
    e = {}
    P = T["passear"]
    e["off"] = 320.0 * max(0.0, ts - (P - 0.1))
    e["contorno"] = janela(ts, T["perna"] - 0.05, T["pode4"] + 0.1, 0.12, 0.3)
    e["almof"] = e_back(prog(ts, T["apoiada"] - 0.12, T["apoiada"] + 0.25))
    e["sobe"] = e_inout(prog(ts, T["cima"] - 0.1, T["cima"] + 0.35))
    e["seta"] = janela(ts, T["cima"] - 0.05, T["pode4"] + 0.2, 0.15, 0.3)
    e["verde"] = janela(t, T["validado"] + 0.1, T["dedos"] - 0.6, 0.2, 0.2)
    return e


def cena_l4(cv, t, T, cam, ts):
    e = estado_l4(ts, t, T)
    off = e["off"]
    cv.save(); aplica(cv, cam)
    parque(cv, off)
    bob = 3 * math.sin(off * 0.05)
    cv.save(); cv.translate(0, bob)
    carrinho_fundo(cv)
    hip = HIP4
    # o tronco (camiseta) continua para cima, para fora do quadro: nada de cabeça nem rosto
    corpo_baixo(cv, hip, E4)
    tronco_e_braco(cv, hip, E4)
    h_alm = lerp(0, 55, e["sobe"])
    ka = clamp(e["almof"], 0, 1.2)
    ax = 740.0
    ay = lerp(CARRO_TOPO - 30, CARRO_TOPO - 30 - 65, e["sobe"])
    pe = Pe(ax, ay, -90 + 8 * e["sobe"], 0, 0.25, E4)
    carrinho_frente(cv, off / R_RODA)
    if ka > 0:
        cv.save(); cv.translate(650, CARRO_TOPO + 4); cv.scale(ka, ka)
        almofada(cv, 0, 0, 180, 36 + h_alm, 1.0)
        cv.restore()
    kp, corpo = perna_k(cv, hip, pe, GK_NORMAL)
    gp, topo, _ = gesso_path(hip, pe)
    gesso(cv, gp)
    short_perna(cv, hip, kp, E4)
    silh = uniao(corpo, gp)
    if e["contorno"] > 0:
        cv.drawPath(silh, paint("#FFFFFF", int(140 * e["contorno"]), "stroke", 22, blur=8))
        cv.drawPath(silh, paint("#FFFFFF", int(255 * e["contorno"]), "stroke", 6))
    if e["verde"] > 0:
        cv.drawPath(silh, paint(VERDE, int(130 * e["verde"]), "stroke", 22, blur=8))
        cv.drawPath(silh, paint(VERDE, int(255 * e["verde"]), "stroke", 6))
    cv.restore()
    cv.restore()
    return {"e": e, "pe": pe, "joe": kp, "hip": hip, "bob": bob}


CAM_L4 = (1.0, 590.0, 860.0)


def cam_l4(t, T):
    cheg = prog(t, T["pode4_fim"], T["validado"])
    s = 1 + (0.05 * e_inout(cheg) if t < T["validado"] else 0)
    return (CAM_L4[0] * s,) + CAM_L4[1:]


# ================================================================== cena / HUD
VEREDITOS = (("pode1", "anulado1", T_ANUL, AMBAR), ("pode2", "anulado2", T_ANUL, AMBAR),
             ("pode3", "so", T_LIB, AMARELO), ("pode4", "validado", T_VALID, VERDE))
JOGO = Jogo(VEREDITOS, (None, "gesso2", "aviao", "passear"), (1.35, 1.35, 1.6, 1.35),
            ((790.0, 450.0), (790.0, 450.0), (540.0, 560.0), (790.0, 450.0)), T_LANCE)
TAM_CARIMBO = (88, 88, 64, 88)


def cena(cv, t, T):
    ts = tempo_cena(t, T, JOGO)
    k = lance_de(t, T, JOGO)
    if k == 0:
        e = estado_l1(ts, t, T)
        cam = cam_l1(ts, t, T, e)
        info = cena_l1(cv, t, T, cam, ts)
    elif k == 1:
        cam = cam_l2(t, T)
        info = cena_l2(cv, t, T, cam, ts)
    elif k == 2:
        cam = (1.0, 540.0, 763.0)
        info = cena_l3(cv, t, T, ts)
    else:
        cam = cam_l4(t, T)
        info = cena_l4(cv, t, T, cam, ts)
    info.update(lance=k, cam=cam, ts=ts)
    return info


def _circ_lance(cv, t, T, pd, vd, x, y, rx, ry, seed):
    k0 = 1.0 if (pd == "pode1" and t < T["var"]) else 0.0
    k1 = e_out(prog(t, T[pd] + 0.12, T[pd] + 0.47))
    fora = 1 - prog(t, T[vd] + 0.3, T[vd] + 0.55)
    a_c = max(k0 * (1 - prog(t, T["var"], T["var"] + 0.12)), k1 * fora)
    pul = 0.5 + 0.5 * math.sin(t * 8) if (pd == "pode1" and t < T["var"]) or T[pd + "_fim"] < t < T[vd] else 0.0
    circulo_tele(cv, x, y, rx, ry, 1.0 if k0 and t < T["var"] else k1, a_c, seed, pul)


def hud(cv, t, T, info):
    k = info["lance"]; cam = info["cam"]; s = cam[0]; e = info["e"]
    if k == 0:
        pe = info["pe"]; topo = info["topo"]
        cx_, cy_ = na_tela(cam, *lerp3(topo, (pe.ax, pe.ay), 0.45))
        _circ_lance(cv, t, T, "pode1", "anulado1", cx_ + 10 * s, cy_, 120 * s, 230 * s, 0.7)
        if e["borda"] > 0:
            bx, by = na_tela(cam, topo[0] + 8, topo[1] + 6)
            kb = e_out(prog(t, T["machuca"] - 0.05, T["machuca"] + 0.3))
            pul = 0.5 + 0.5 * math.sin(t * 8)
            circulo_tele(cv, bx, by, 70 * s, 46 * s, kb, e["borda"], 2.2, pul, AMBAR)
    elif k == 1:
        pe = info["pe"]
        cx_, cy_ = na_tela(cam, *pe.ponto(30, -20))
        _circ_lance(cv, t, T, "pode2", "anulado2", cx_, cy_, 150 * s, 120 * s, 1.7)
        if e["ferida"] > 0:
            bx, by = na_tela(cam, *info["alvo"])
            kb = e_out(prog(t, T["vira"] - 0.05, T["vira"] + 0.3))
            pul = 0.5 + 0.5 * math.sin(t * 8)
            circulo_tele(cv, bx, by, 34 * s, 46 * s, kb, e["ferida"], 2.9, pul, AMBAR)
    elif k == 2:
        px, py = info["aviao"]
        _circ_lance(cv, t, T, "pode3", "so", (px + 300) / 2 + 10, (py + 900) / 2 + 10, 360, 330, 3.1)
    else:
        pe = info["pe"]; joe = info["joe"]
        cx_, cy_ = na_tela(cam, *lerp3(joe, (pe.ax, pe.ay), 0.3))
        _circ_lance(cv, t, T, "pode4", "validado", cx_, cy_, 300 * s, 140 * s, 4.3)
        if e["seta"] > 0:
            sx, sy = na_tela(cam, pe.ax + 120, pe.ay + 40)
            kk = e_out(prog(info["ts"], T["cima"] - 0.05, T["cima"] + 0.35))
            y1 = sy - 150 * kk
            cv.drawLine(sx, sy, sx, y1, paint(CARTAO, int(160 * e["seta"]), "stroke", 18))
            cv.drawLine(sx, sy, sx, y1, paint("#FFFFFF", int(255 * e["seta"]), "stroke", 10))
            PC.ponta(cv, sx, y1 - 4, -math.pi / 2, 34, "#FFFFFF", e["seta"])
        if e["verde"] > 0:
            ox, oy = na_tela(cam, joe[0] - 40, joe[1] - 130)
            k_ok = e_back(prog(t, T["validado"] + 0.3, T["validado"] + 0.55))
            cv.save(); cv.translate(ox, oy); cv.scale(clamp(k_ok, 0, 1.2), clamp(k_ok, 0, 1.2))
            marca_ok(cv, 0, 0, 40, VERDE, e["verde"]); cv.restore()
    # etiqueta "desenho ilustrativo" no canto do monitor
    texto(cv, T_ILUS, JX0 + 30, JY1 - 30, F_SEMI, 24, "#FFFFFF", 170, centro=False, contorno=6)


# ---------- o fecho: os três sinais e o pronto-socorro
def disco_pe(cv, x, y, r, a, k, tipo, t, T):
    cv.save(); cv.translate(x, y); cv.scale(k, k); cv.translate(-x, -y)
    cv.drawCircle(x, y, r + 6, paint("#000000", int(90 * a), blur=10))
    cv.drawCircle(x, y, r, paint("#EEF3F8", int(255 * a)))
    clip = skia.Path(); clip.addCircle(x, y, r - 3)
    es = 1.05
    pe = Pe(x - 80, y + 20, 0, 0, 0.2, es)
    hip = (pe.ax - 8, pe.ay - (PC.L1 + PC.L2 - 4) * PC.LK * es)
    cv.save(); cv.clipPath(clip, skia.ClipOp.kIntersect, True)
    perna_k(cv, hip, pe, GK_NORMAL)
    if tipo == "roxos":
        dedos_tinta(cv, pe, ROXO_DEDO, a * prog(t, T["roxos"] - 0.05, T["roxos"] + 0.3))
    gp, _, _ = gesso_path(hip, pe)
    gesso(cv, gp, a)
    cv.restore()
    dx, dy = pe.ponto(96, 14)
    if tipo == "frios":
        kf = e_back(prog(t, T["frios"] - 0.05, T["frios"] + 0.3))
        if kf > 0:
            cv.drawCircle(dx + 20, dy - 90, 44 * clamp(kf, 0, 1.2), paint(CARTAO, int(230 * a)))
            _icone_floco(cv, dx + 20, dy - 90, 32 * clamp(kf, 0, 1.2), "#BFE6FF", a)
    elif tipo == "dormentes":
        kd = prog(t, T["dormentes"] - 0.05, T["dormentes"] + 0.3)
        if kd > 0:
            for i, (ox, oy) in enumerate(((0, -62), (44, -20), (30, 40))):
                f = (t * 2.2 + i * 0.33) % 1.0
                estrela_impacto(cv, dx + ox, dy + oy, f, a * kd * (1 - f * 0.6), AMBAR, 26.0)
    cv.drawCircle(x, y, r, paint(AMBAR, int(255 * a), "stroke", 6))
    cv.restore()


def placa_ps(cv, x, y, a, k, pulso):
    if a <= 0 or k <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(k * pulso, k * pulso)
    f = skia.Font(F_BLACK, 50); lw = f.measureText(T_PS)
    w = lw + 150
    rr = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -54, w / 2, 54), 30, 30)
    cv.drawRRect(rr, paint("#000000", int(110 * a), blur=14))
    cv.drawRRect(rr, paint(CARTAO, int(245 * a)))
    cv.drawRRect(rr, paint(AMBAR, int(255 * a), "stroke", 7))
    cx0 = -w / 2 + 62
    cv.drawCircle(cx0, 0, 34, paint(AMBAR, int(255 * a)))
    cv.drawRect(skia.Rect(cx0 - 7, -22, cx0 + 7, 22), paint("#FFFFFF", int(255 * a)))
    cv.drawRect(skia.Rect(cx0 - 22, -7, cx0 + 22, 7), paint("#FFFFFF", int(255 * a)))
    texto(cv, T_PS, cx0 + 50, 18, F_BLACK, 50, "#FFFFFF", int(255 * a), centro=False)
    cv.restore()


def fecho(cv, t, T):
    D = T["dedos"]
    a = prog(t, D - 0.12, D + 0.1) * (1 - prog(t, T["manda"] - 0.35, T["manda"] - 0.1))
    if a <= 0:
        return
    y_ic = 640
    pulso = 1 + 0.05 * math.sin(t * 8) * janela(t, T["hora"] - 0.1, T["manda"], 0.1, 0.1)
    itens = ((200, "roxos", T["roxos"]), (540, "frios", T["frios"]), (880, "dormentes", T["dormentes"]))
    for i, (x, tipo, t0) in enumerate(itens):
        k = clamp(e_back(prog(t, min(t0, D + 0.15 * i) - 0.08, min(t0, D + 0.15 * i) + 0.22)), 0, 1.2) * pulso
        if k <= 0:
            continue
        disco_pe(cv, x, y_ic, 140, a, k, tipo, t, T)
        kr = e_back(prog(t, t0 - 0.05, t0 + 0.2))
        if kr > 0:
            cv.save(); cv.translate(x, y_ic + 205); cv.scale(clamp(kr, 0, 1.2), clamp(kr, 0, 1.2))
            texto(cv, T_SINAIS[i], 0, 0, F_BLACK, 50, AMBAR, int(255 * a), contorno=10)
            cv.restore()
    P = T["dormentes"] + 0.35
    kp = clamp(e_back(prog(t, P - 0.1, P + 0.25)), 0, 1.2)
    placa_ps(cv, CX, 1010, a, kp, pulso)


def _extra_T(T):
    T["apito_f"] = T["dedos"] - 1.0
    T["off"] = T["dedos"] - 0.48


def _selo_serie_a(t, T):
    return prog(t, T["hora"] - 0.1, T["hora"] + 0.2)


def quadro(cv, t, T, blocos, ep):
    """O quadro do motor (cópia do cf_var_tenis.jogo_quadro, com tamanho de carimbo por lance)."""
    jogo = JOGO
    fundo(cv, t)
    t_off = T["off"]
    k_v = prog(t, t_off, t_off + 0.14) ** 1.5; k_h = e_inout(prog(t, t_off + 0.13, t_off + 0.3))
    tela_ligada = t < t_off + 0.38
    jan_rr = skia.RRect.MakeRectXY(JAN, JAN_R, JAN_R)
    a_tv = 1 - prog(t, t_off + 0.6, t_off + 0.95)
    if a_tv > 0:
        cv.drawRRect(jan_rr, paint("#0E151D", int(255 * a_tv)))
    info = {}
    if tela_ligada:
        cv.save()
        if t >= t_off:
            sy = max(0.006, 1 - clamp(k_v)); sx = max(0.01, 1 - k_h)
            cv.translate(JCX, JCY); cv.scale(sx, sy); cv.translate(-JCX, -JCY)
        cv.clipRRect(jan_rr, skia.ClipOp.kIntersect, True)
        rebob = janela(t, T["var"], T["var"] + 0.5, 0.03, 0.06)
        if rebob > 0:
            cv.translate(6 * math.sin(t * 97) * rebob, 0)
        info = cena(cv, t, T)
        vinheta(cv)
        if t >= t_off:
            cv.drawRect(JAN, paint("#FFFFFF", int(235 * clamp(k_v * 2.6))))
        cv.restore()
        ruido_vhs(cv, t, rebob)
    if t_off <= t < t_off + 0.62:
        k = prog(t, t_off + 0.16, t_off + 0.62)
        a_lin = clamp((0.3 - (1 - k_v)) / 0.25)
        if t < t_off + 0.36 and a_lin > 0:
            w = (JX1 - JX0) / 2 * max(0.02, 1 - k_h)
            cv.drawLine(JCX - w, JCY, JCX + w, JCY, paint("#FFFFFF", int(240 * a_lin), "stroke", 6, blur=3))
            cv.drawLine(JCX - w, JCY, JCX + w, JCY, paint("#DFF6FF", int(255 * a_lin), "stroke", 3))
        r = lerp(10, 2, k)
        a_pt = prog(t, t_off + 0.18, t_off + 0.26) * (1 - k)
        cv.drawCircle(JCX, JCY, r * 3, paint(CIANO, int(120 * a_pt), blur=10))
        cv.drawCircle(JCX, JCY, r, paint("#FFFFFF", int(255 * a_pt)))
    a_hud = 1 - prog(t, t_off + 0.2, t_off + 0.45)
    if tela_ligada and a_hud > 0:
        cv.save(); cv.clipRRect(jan_rr, skia.ClipOp.kIntersect, True)
        if t < t_off:
            hud(cv, t, T, info)
        flashes = [(T[pd], 150) for pd, _, _, _ in jogo.lances] + [(T[c], 190) for c in jogo.cortes if c]
        for t0, forca in flashes:
            k = t - t0
            if 0 <= k < 0.16:
                cv.drawRect(JAN, paint("#FFFFFF", int(forca * (1 - k / 0.16))))
        cv.restore()
        varre = 0.0
        for pd, vd, _, _ in jogo.lances:
            if T[pd + "_fim"] < t < T[vd]:
                varre = prog(t, T[pd + "_fim"], T[vd] - 0.05)
        moldura(cv, t, a_hud, varre)
        icone_pausa(cv, JX1 - 70, JY1 - 74, a_hud * (1.0 if congelado(t, T, jogo) else 0.0))
        icone_rebobina(cv, JX1 - 76, JY1 - 74, a_hud * janela(t, T["var"], T["var"] + 0.5, 0.03, 0.08))
        for (pd, vd, s_, cor), dur, (px, py), tam in zip(jogo.lances, jogo.dur, jogo.pos, TAM_CARIMBO):
            carimbo_cor(cv, s_, px, py, -5, T[vd] - 0.02, t, dur, cor, tam=tam)
        for k, c in enumerate(jogo.cortes):
            if c:
                rotulo_lance(cv, jogo.rotulos[k], t, T[c])
    t_capa = T[jogo.t_cap + "_fim"] + 0.06
    sobe = e_inout(prog(t, t_capa + 0.45, t_capa + 0.85))
    chip, a_chip, pontos, cor_chip, flash = chip_estado(t, T, jogo)
    k_s = prog(t, T["var"] - 0.04, T["var"] + 0.14)
    esc_s = lerp(0.92, 1.08, sobe) * (1 + 0.25 * (1 - e_back(k_s))) if k_s < 1 else lerp(0.92, 1.08, sobe)
    selo_var(cv, t, lerp(56, 64, sobe), lerp(JY0 + 24, 146, sobe), esc_s, a_hud * clamp(k_s * 1.5), chip, a_chip,
             pontos, cor_chip, flash)
    fecho(cv, t, T)
    capa(cv, t, t_capa, ep["gancho"][0], ep["gancho"][1])
    interface_var(cv, t, T, blocos, DESTAQUE)
    selo_serie(cv, _selo_serie_a(t, T))


# ================================================================== som
def sons(T):
    ev = jogo_sons_base(T, JOGO)
    ev += [(T["entrar"] + 0.1, "passinho", 0.3), (T["entrar"] + 0.45, "passinho", 0.3),
           (T["piscina"] + 0.05, "whoosh", 0.3), (T["piscina"] + 0.1, "crackle", 0.18),
           (T["saco"], "crackle", 0.35), (T["plastico"] + 0.05, "click", 0.35), (T["gesso1"], "shimmer", 0.22)]
    ev += [(T["entra1"], "ping", 0.25), (T["agua"] + 0.05, "whoosh", 0.22), (T["forro"] + 0.1, "tick", 0.25),
           (T["machuca"] + 0.02, "pop", 0.3)]
    ev += [(T["areia"], "crackle", 0.25), (T["praia"] - 0.05, "pop", 0.3), (T["praia"] + 0.1, "shimmer", 0.2),
           (T["grao"] - 0.2, "whoosh", 0.25), (T["grao"] + 0.05, "tick", 0.25), (T["entra2"] + 0.2, "tick", 0.3),
           (T["vira"] + 0.02, "pop", 0.3)]
    ev += [(T["aviao"] - 0.15, "whoosh", 0.5), (T["engessar"], "crackle", 0.25), (T["engessar"] + 0.4, "shimmer", 0.2),
           (T["so"] + 0.4, "whoosh", 0.25), (T["dias"] - 0.05, "pagina", 0.35), (T["dias"] + 0.17, "pagina", 0.3),
           (T["incha"], "pop", 0.28), (T["pergunte"], "pop", 0.3), (T["engessou"] - 0.2, "tick", 0.25),
           (T["companhia"] - 0.05, "tick", 0.25)]
    ev += [(T["passear"] - 0.05, "whoosh", 0.3)] + [(T["passear"] + 0.3 * i, "passinho", 0.22) for i in range(5)]
    ev += [(T["perna"] + 0.02, "ping", 0.25), (T["apoiada"] - 0.05, "tampa", 0.45), (T["cima"] - 0.05, "whoosh", 0.25),
           (T["validado"] + 0.35, "shimmer", 0.3)]
    ev += [(T["dedos"], "pop", 0.3), (T["roxos"], "pop", 0.28), (T["frios"], "pop", 0.28), (T["dormentes"], "pop", 0.28),
           (T["dormentes"] + 0.3, "thump", 0.4), (T["hora"] + 0.05, "shimmer", 0.35), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["var"] + 0.25, T["entrar"] + 0.3, T["piscina"] + 0.3, T["saco"] + 0.3, T["plastico"] + 0.3,
            T["gesso1"] + 0.25, T["pode1"] + 0.6, T["anulado1"] + 0.3, T["entra1"] + 0.3, T["agua"] + 0.3,
            T["forro"] + 0.3, T["umido"] + 0.3, T["machuca"] + 0.35, T["pele"] + 0.3,
            T["gesso2"] + 0.2, T["areia"] + 0.3, T["praia"] + 0.35, T["pode2"] + 0.6, T["anulado2"] + 0.3,
            T["grao"] + 0.35, T["entra2"] + 0.3, T["vira"] + 0.3, T["ferida"] + 0.3,
            T["aviao"] + 0.2, T["logo"] + 0.3, T["engessar"] + 0.35, T["pode3"] + 0.6, T["so"] + 0.3,
            T["liberacao"] + 0.5, T["dias"] + 0.3, T["incha"] + 0.3, T["pergunte"] + 0.3, T["engessou"] + 0.2,
            T["companhia"] + 0.3, T["aerea"] + 0.3,
            T["passear"] + 0.3, T["perna"] + 0.2, T["apoiada"] + 0.3, T["cima"] + 0.4, T["pode4"] + 0.6,
            T["validado"] + 0.3, T["validado"] + 0.9, T["off"] + 0.1,
            T["dedos"] + 0.3, T["roxos"] + 0.3, T["frios"] + 0.3, T["dormentes"] + 0.3, T["dormentes"] + 0.8,
            T["hora"] + 0.3, T["manda"] + 0.5, T["manda"] + 1.6]


VAOS = (("gesso", 2, 0.45), ("avião", 1, 0.45), ("passear", 1, 0.45), ("dedos", 1, 1.1))
render = fazer_render_jogo(quadro, ANCORAS, FIM_DE, VAOS, _extra_T, sons, tempos_previa, respiro_cta=0.8)
