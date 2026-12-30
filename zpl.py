"""Interpretador ZPL básico: transforma o script em uma imagem."""
import re

import segno
from barcode.codex import Code128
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
    modulo, altura_padrao = 2, 100  # definidos por ^BY
    codigo = None                   # (altura, giro, mostrar texto) após ^BC
    escala_qr = None                # tamanho do módulo após ^BQ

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
        elif comando == "BY":        # largura da barra fina e altura padrão
            modulo = max(numero(p, 0, 2), 1)
            altura_padrao = numero(p, 2, altura_padrao)
        elif comando == "BC":        # o próximo ^FD é um Code 128
            giro = {"N": 0, "R": 1, "I": 2, "B": 3}.get(p[0].upper(), 0)
            mostrar = len(p) < 3 or p[2].upper() != "N"
            codigo = (numero(p, 1, altura_padrao), giro, mostrar)
        elif comando == "GF":        # imagem: A,total,total,bytes por linha,dados
            figura = criar_grafico(resto)
            if figura:
                itens.append(("grafico", x, y, figura))
        elif comando == "BQ":        # o próximo ^FD é um QR Code
            escala_qr = max(numero(p, 2, 2), 1)
        elif comando.startswith("A") and comando != "A@":  # fonte do campo
            fonte = (numero(p, 1, fonte_padrao[0]), numero(p, 2, 0))
        elif comando == "FD":        # conteúdo do texto
            h, w = fonte or fonte_padrao
            barra = None
            if escala_qr:
                barra = criar_qr_zpl(x, y, resto, escala_qr)
            elif codigo:
                barra = criar_barra(x, y, resto, modulo, *codigo)
            itens.append(barra or ("texto", x, y, resto, max(h, 1), w))
        elif comando == "GB":        # linha ou caixa
            borda = max(numero(p, 2, 1), 1)
            w = max(numero(p, 0, borda), borda)
            h = max(numero(p, 1, borda), borda)
            cor = "white" if len(p) > 3 and p[3].upper() == "W" else "black"
            itens.append(("caixa", x, y, w, h, borda, cor))
        elif comando == "FS":        # fim do campo
            fonte = None
            codigo = None
            escala_qr = None

    return itens, largura, altura


def criar_fonte(altura, largura):
    fonte = QFont("Arial")
    fonte.setPixelSize(altura)
    fonte.setBold(True)
    if largura:
        fonte.setStretch(max(1, min(int(100 * largura / altura), 4000)))
    return fonte


def gerar_imagem(script):
    return desenhar(*interpretar(script))


def criar_barra(x, y, dados, modulo, altura, giro, mostrar):
    """Converte o texto em barras: '1' é barra preta e '0' é espaço."""
    if not dados:
        return None
    try:
        barras = Code128(dados).build()[0]
    except Exception:  # caractere que o Code 128 não aceita
        return None
    return ("barra", x, y, barras, modulo, altura, giro, mostrar, dados)


def criar_qr(x, y, dados, modulo, correcao="M"):
    """Monta a grade do QR Code: cada posição é um quadrado preto ou branco."""
    if not dados:
        return None
    try:
        grade = segno.make(dados, error=correcao, micro=False, boost_error=False).matrix
    except ValueError:  # conteúdo grande demais para um QR Code
        return None
    return ("qr", x, y, grade, min(modulo, 100))


def criar_qr_zpl(x, y, campo, modulo):
    """No ZPL o ^FD vem como 'QA,conteúdo': correção, modo e o texto."""
    opcoes, virgula, dados = campo.partition(",")
    if not virgula:
        opcoes, dados = "QA", campo
    correcao = opcoes[:1].upper()
    if correcao not in ("L", "M", "Q", "H"):
        correcao = "Q"
    if opcoes[1:2].upper() == "M":   # modo manual: há um indicador antes do texto
        dados = dados[5:] if dados.startswith("B") else dados[1:]
    return criar_qr(x, y, dados, modulo, correcao)


def criar_grafico(campo):
    """Lê um ^GFA em hexadecimal (sem compressão)."""
    p = campo.split(",", 4)
    try:
        passo, dados = int(p[3]), bytes.fromhex(p[4])
        altura = len(dados) // passo
    except (IndexError, ValueError, ZeroDivisionError):
        return None
    if not 0 < passo * 8 <= LIMITE or not 0 < altura <= LIMITE:
        return None
    figura = QImage(dados, passo * 8, altura, passo, QImage.Format_Mono).copy()
    figura.setColorTable([0xFFFFFFFF, 0xFF000000])   # 0 branco, 1 preto
    return figura


def desenhar_qr(pintor, item):
    _, x, y, grade, modulo = item
    for linha, valores in enumerate(grade):
        for coluna, preto in enumerate(valores):
            if preto:
                pintor.fillRect(x + coluna * modulo, y + linha * modulo,
                                modulo, modulo, Qt.black)


def desenhar_barra(pintor, item):
    _, x, y, barras, modulo, altura, giro, mostrar, dados = item
    largura = len(barras) * modulo
    pintor.save()
    pintor.translate(x, y)
    pintor.rotate(90 * giro)
    for i, barra in enumerate(barras):
        if barra == "1":
            pintor.fillRect(i * modulo, 0, modulo, altura, Qt.black)
    if mostrar:  # texto legível abaixo das barras
        pintor.setFont(criar_fonte(24, 0))
        pintor.setPen(Qt.black)
        pintor.drawText(0, altura + 4, largura, 32, Qt.AlignHCenter, dados)
    pintor.restore()


def area_rotacionada(x, y, w, h, giro):
    """Ponto mais distante ocupado por um elemento, considerando a rotação."""
    if giro == 0:
        return x + w, y + h
    if giro == 1:
        return x, y + w
    if giro == 2:
        return x, y
    return x + h, y


def desenhar_texto_epl(pintor, item):
    _, x, y, texto, h, w, giro, invertido = item
    if not texto:
        return
    fonte = QFont("Courier New")         # letras de largura fixa, como no EPL
    fonte.setStyleHint(QFont.Monospace)
    fonte.setPixelSize(max(h, 1))
    fonte.setBold(True)
    medida = QFontMetrics(fonte)
    pintor.save()                        # guarda o estado do pincel
    pintor.translate(x, y)               # leva a origem até o texto
    pintor.rotate(90 * giro)
    if invertido:                        # texto branco em fundo preto
        pintor.fillRect(0, 0, w, h, Qt.black)
    pintor.setPen(Qt.white if invertido else Qt.black)
    pintor.setFont(fonte)
    # Ajusta a largura para ficar igual à da fonte da impressora
    pintor.scale(w / max(medida.horizontalAdvance(texto), 1), h / medida.height())
    pintor.drawText(0, medida.ascent(), texto)
    pintor.restore()                     # volta ao estado anterior


def desenhar(itens, largura, altura):
    """Passo 2: desenhar os itens em uma imagem branca (ZPL e EPL)."""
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
        elif item[0] in ("texto_epl", "barra"):
            if item[0] == "barra":
                _, x, y, barras, modulo, h, giro, mostrar, _ = item
                w, h = len(barras) * modulo, h + (36 if mostrar else 0)
            else:
                _, x, y, _, h, w, giro, _ = item
            fim_x, fim_y = area_rotacionada(x, y, w, h, giro)
            direita = max(direita, fim_x)
            baixo = max(baixo, fim_y)
        elif item[0] == "grafico":
            _, x, y, figura = item
            direita = max(direita, x + figura.width())
            baixo = max(baixo, y + figura.height())
        elif item[0] == "qr":
            _, x, y, grade, modulo = item
            direita = max(direita, x + len(grade) * modulo)
            baixo = max(baixo, y + len(grade) * modulo)
        elif item[0] == "inverter":
            _, x, y, w, h = item
            direita = max(direita, x + w)
            baixo = max(baixo, y + h)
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
        elif item[0] == "texto_epl":
            desenhar_texto_epl(pintor, item)
        elif item[0] == "barra":
            desenhar_barra(pintor, item)
        elif item[0] == "grafico":
            pintor.drawImage(item[1], item[2], item[3])
        elif item[0] == "qr":
            desenhar_qr(pintor, item)
        elif item[0] == "inverter":   # LE: preto vira branco e vice-versa
            pintor.save()
            pintor.setCompositionMode(QPainter.CompositionMode_Difference)
            pintor.fillRect(*item[1:], Qt.white)
            pintor.restore()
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