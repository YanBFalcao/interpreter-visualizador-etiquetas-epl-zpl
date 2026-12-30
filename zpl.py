"""Interpretador ZPL básico: transforma o script em uma imagem."""
import re

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter

LIMITE = 6000  # tamanho máximo em pontos, para não estourar a memória


def numero(partes, indice, padrao):
    """Lê um número da lista de parâmetros; se faltar, usa o padrão."""
    try:
        return min(max(int(partes[indice]), 0), LIMITE)
    except (IndexError, ValueError):
        return padrao


def interpretar(script):
    """Passo 1: ler os comandos e montar a lista do que será desenhado."""
    itens = []
    largura = altura = 0
    x = y = 0
    fonte_padrao = (30, 0)  # altura, largura
    fonte = None

    # Cada comando começa com ^ ou ~ e vai até o próximo
    for trecho in re.findall(r"[\^~]([^\^~]*)", script):
        trecho = trecho.replace("\r", "").replace("\n", "")
        comando, resto = trecho[:2].upper(), trecho[2:]
        p = resto.split(",")

        if comando == "PW":          # largura da etiqueta
            largura = numero(p, 0, 0)
        elif comando == "LL":        # comprimento da etiqueta
            altura = numero(p, 0, 0)
        elif comando == "FO":        # posição do próximo campo
            x, y = numero(p, 0, 0), numero(p, 1, 0)
        elif comando == "CF":        # fonte padrão
            fonte_padrao = (numero(p, 1, 30), numero(p, 2, 0))
        elif comando.startswith("A") and comando != "A@":  # fonte do campo
            fonte = (numero(p, 1, fonte_padrao[0]), numero(p, 2, 0))
        elif comando == "FD":        # conteúdo do texto
            h, w = fonte or fonte_padrao
            itens.append(("texto", x, y, resto, max(h, 1), w))
        elif comando == "GB":        # linha ou caixa
            borda = max(numero(p, 2, 1), 1)
            w = max(numero(p, 0, borda), borda)
            h = max(numero(p, 1, borda), borda)
            cor = "white" if len(p) > 3 and p[3].upper() == "W" else "black"
            itens.append(("caixa", x, y, w, h, borda, cor))
        elif comando == "FS":        # fim do campo
            fonte = None

    return itens, largura, altura


def criar_fonte(altura, largura):
    fonte = QFont("Arial")
    fonte.setPixelSize(altura)
    fonte.setBold(True)
    if largura:
        fonte.setStretch(max(1, min(int(100 * largura / altura), 4000)))
    return fonte


def gerar_imagem(script):
    """Passo 2: desenhar os itens em uma imagem branca."""
    itens, largura, altura = interpretar(script)
    if not itens:
        return None

    # Sem ^PW ou ^LL, o tamanho é calculado pelo conteúdo
    direita = baixo = 0
    for item in itens:
        if item[0] == "texto":
            _, x, y, texto, h, w = item
            medida = QFontMetrics(criar_fonte(h, w))
            direita = max(direita, x + medida.horizontalAdvance(texto))
            baixo = max(baixo, y + medida.height())
        else:
            _, x, y, w, h, _, _ = item
            direita = max(direita, x + w)
            baixo = max(baixo, y + h)
    largura = min(largura or direita + 40, LIMITE)
    altura = min(altura or baixo + 40, LIMITE)

    imagem = QImage(largura, altura, QImage.Format_RGB32)
    imagem.fill(Qt.white)
    pintor = QPainter(imagem)

    for item in itens:
        if item[0] == "texto":
            _, x, y, texto, h, w = item
            pintor.setFont(criar_fonte(h, w))
            pintor.setPen(Qt.black)
            pintor.drawText(x, y + pintor.fontMetrics().ascent(), texto)
        else:
            _, x, y, w, h, b, cor = item
            tinta = QColor(cor)
            if b * 2 >= min(w, h):   # borda grossa: bloco cheio ou linha
                pintor.fillRect(x, y, w, h, tinta)
            else:                    # caixa: quatro lados
                pintor.fillRect(x, y, w, b, tinta)
                pintor.fillRect(x, y + h - b, w, b, tinta)
                pintor.fillRect(x, y, b, h, tinta)
                pintor.fillRect(x + w - b, y, b, h, tinta)

    pintor.end()
    return imagem
