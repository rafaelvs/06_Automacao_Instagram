# -*- coding: utf-8 -*-
"""Peças comuns aos formatos animados: paleta, texto, easing, identificação CFM, cartão final e
codificação do vídeo (H.264 + AAC 48 kHz — o Instagram não aceita áudio acima de 48 kHz, e o
`loudnorm` do ffmpeg sobe a taxa se não for forçada)."""
import os
import subprocess

import skia

from . import fontes, voz

W, H, FPS = 1080, 1920, 30
# 27/12/2026: linha ÚNICA de identificação (aprovada pelo Dr.), igual em arte, vídeo, legenda e descrição.
SIG = "Dr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901"
DISC = "Conteúdo educativo · não substitui avaliação médica · voz digital (IA)"

BG_IN, BG_OUT = "#17384C", "#0A1520"
OURO, OURO_ESC = "#F5C04A", "#8A5A00"
ACO, ACO_ESC, ACO_HL = "#A9BCCF", "#5E7186", "#E6EEF6"
OSSO_C, OSSO_B, OSSO_L = "#F7EEDD", "#D5C3A2", "#8C7656"
VERMELHO = "#FF5A5F"


def C(hexs, a=255):
    h = hexs.lstrip("#")
    return skia.ColorSetARGB(int(a), int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def e_out(x): return 1 - (1 - x) ** 3
def e_inout(x): return 3 * x * x - 2 * x * x * x
def e_back(x, s=1.7):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1
def e_in_back(x, s=1.7): return x * x * ((s + 1) * x - s)
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(lerp(a[i], b[i], x)):02X}" for i in range(3))


def paint(cor, a=255, estilo="fill", w=0, blur=0, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor(C(cor, a))
    p.setStyle(skia.Paint.kStroke_Style if estilo == "stroke" else skia.Paint.kFill_Style)
    if w: p.setStrokeWidth(w)
    if estilo == "stroke": p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None: p.setShader(shader)
    return p


def F(papel):
    return fontes.fonte(papel)


def texto(cv, s, x, y, papel, tam, cor, a=255, centro=True, contorno=0, track=0.0):
    f = skia.Font(F(papel), tam); f.setEdging(skia.Font.Edging.kAntiAlias)
    larg = f.measureText(s) + track * max(0, len(s) - 1)
    x0 = x - larg / 2 if centro else x
    if track:
        getattr(cv, "registra", lambda _s: None)(s)
        real = getattr(cv, "real", cv)
        cx = x0
        for ch in s:
            if contorno: real.drawString(ch, cx, y, f, paint("#000000", int(a * 0.85), "stroke", contorno))
            real.drawString(ch, cx, y, f, paint(cor, a)); cx += f.measureText(ch) + track
    else:
        if contorno: cv.drawString(s, x0, y, f, paint("#000000", int(a * 0.85), "stroke", contorno))
        cv.drawString(s, x0, y, f, paint(cor, a))
    return larg


def larg_texto(s, papel, tam):
    return skia.Font(F(papel), tam).measureText(s)


def quebrar(palavras, papel, tam, larg_max):
    f = skia.Font(F(papel), tam); esp = f.measureText(" ")
    linhas, linha, lw = [], [], 0
    for i, w in enumerate(palavras):
        ww = f.measureText(w)
        if linha and lw + esp + ww > larg_max:
            linhas.append(linha); linha, lw = [], 0
        linha.append((i, w, ww)); lw += (esp if lw else 0) + ww
    if linha: linhas.append(linha)
    return linhas, esp


def fundo_gradiente(cv, cy=None):
    sh = skia.GradientShader.MakeRadial(skia.Point(W / 2, cy if cy is not None else H * 0.45), H * 0.8,
                                        [C(BG_IN), C(BG_OUT)])
    cv.drawRect(skia.Rect(0, 0, W, H), paint(BG_IN, shader=sh))


SIG_TAM = 26                  # a linha única mede ~1013 px a 26 (1080 de largura): 27 já encosta na borda
CARTAO_NOME = "Dr. Rafael Vargas · Médico"
CARTAO_REG = "CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901"
CARTAO_HANDLE = "@rafaelvargasmd"      # animado/variante_youtube acha o início do cartão por este texto
CARTAO_ALT = 190


def rodape_cfm(cv, t, t_fim, y=1585):
    """Identificação na tela em TODOS os quadros, do 0 até a entrada do cartão final (27/12/2026; antes: de 3 s em
    diante, decisão D9). A capa é o quadro 0: já sai identificada."""
    if t < t_fim:
        texto(cv, SIG, W / 2, y, "semi", SIG_TAM, "#FFFFFF", 215)
        texto(cv, DISC, W / 2, y + 35, "reg", 23, "#FFFFFF", 160)


def cartao_id(cv, a, y=1060, nota=""):
    """Cartão final: nome, a linha única de registro, o perfil e o aviso. `nota`: linha extra (atribuição de caso)."""
    rr = skia.RRect.MakeRectXY(skia.Rect(150, y, 930, y + CARTAO_ALT + (44 if nota else 0)), 28, 28)
    cv.drawRRect(rr, paint("#0B1824", int(230 * a)))
    cv.drawRRect(rr, paint(OURO, int(255 * a), "stroke", 3))
    texto(cv, CARTAO_NOME, W / 2, y + 52, "black", 38, "#FFFFFF", int(255 * a))
    texto(cv, CARTAO_REG, W / 2, y + 92, "semi", 26, OURO, int(255 * a))
    texto(cv, CARTAO_HANDLE, W / 2, y + 128, "semi", 26, "#FFFFFF", int(255 * a))
    texto(cv, DISC, W / 2, y + 164, "reg", 22, "#FFFFFF", int(170 * a))
    if nota:
        texto(cv, nota, W / 2, y + 208, "semi", 24, "#9CC9FF", int(230 * a))


class CanvasRegistrador:
    """Canvas que anota TODO texto desenhado (drawString) num conjunto. O render compara esse
    conjunto com o texto aprovado do episódio: rótulo de tela fora do episódio = vídeo recusado
    (auditoria 19/10: 'DIA 40' e 'RAIO-X CONFIRMA' estavam só no código, fora do hash e do CFM)."""
    def __init__(self, real, registro):
        self.real = real; self._registro = registro

    def registra(self, s):
        self._registro.add(s)

    def drawString(self, s, *a, **k):
        self._registro.add(s)
        return self.real.drawString(s, *a, **k)

    def __getattr__(self, nome):
        return getattr(self.real, nome)


REGISTRO_ATIVO = None      # animado.render liga (set) antes de renderizar: anota o texto de TODOS os quadros


def codificar(quadro_fn, total, wav, mp4, registro=None):
    """Renderiza quadro a quadro (quadro_fn(canvas, t)) direto para o ffmpeg, sem PNG em disco.
    `registro` (set): recebe todo texto desenhado em todos os quadros."""
    registro = REGISTRO_ATIVO if registro is None else registro
    os.makedirs(os.path.dirname(os.path.abspath(mp4)), exist_ok=True)
    proc = subprocess.Popen([voz.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                             "-shortest", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    surf = skia.Surface(W, H); n = int(total * FPS)
    for i in range(n):
        cv = surf.getCanvas(); cv.clear(C(BG_OUT))
        quadro_fn(CanvasRegistrador(cv, registro) if registro is not None else cv, i / FPS)
        proc.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        if i % 150 == 0:
            print(f"  quadro {i}/{n}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit(f"ERRO: ffmpeg falhou ao codificar {mp4}")


def previas(quadro_fn, tempos, pasta, prefixo):
    os.makedirs(pasta, exist_ok=True)
    surf = skia.Surface(W, H); saidas = []
    for x in tempos:
        cv = surf.getCanvas(); cv.clear(C(BG_OUT)); quadro_fn(cv, x)
        caminho = os.path.join(pasta, f"{prefixo}_{int(x * FPS):04d}.png")
        surf.makeImageSnapshot().save(caminho, skia.kPNG); saidas.append(caminho)
    return saidas
