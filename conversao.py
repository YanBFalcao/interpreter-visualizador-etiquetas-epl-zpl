"""Converte uma imagem de etiqueta (PNG ou JPG) em script ZPL ou EPL."""
import segno
import zxingcpp
from barcode.codex import Code128
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDialog, QFileDialog, QHBoxLayout, QLabel,
    QPlainTextEdit, QPushButton, QSizePolicy, QSpinBox, QVBoxLayout,
)


# ---------- Passo 1: imagem em preto e branco ----------

def preparar(imagem, largura):
    """Redimensiona, põe fundo branco e converte para tons de cinza."""
    if largura != imagem.width():
        imagem = imagem.scaledToWidth(largura, Qt.SmoothTransformation)
    fundo = QImage(imagem.size(), QImage.Format_RGB32)
    fundo.fill(Qt.white)              # PNG transparente vira fundo branco
    pintor = QPainter(fundo)
    pintor.drawImage(0, 0, imagem)
    pintor.end()
    return fundo.convertToFormat(QImage.Format_Grayscale8)


def linhas_de_pixels(cinza):
    """Lista de linhas; em cada uma, 1 é ponto preto e 0 é branco."""
    largura, altura, passo = cinza.width(), cinza.height(), cinza.bytesPerLine()
    dados = bytes(cinza.constBits())
    return [
        bytearray(1 if v < 128 else 0 for v in dados[y * passo:y * passo + largura])
        for y in range(altura)
    ]


# ---------- Passo 2: reconhecer códigos ----------

def altura_das_barras(pixels, meio, x0, x1):
    """Anda para cima e para baixo enquanto a linha continua igual à do meio."""
    modelo = pixels[meio][x0:x1]

    def igual(y):
        iguais = sum(a == b for a, b in zip(pixels[y][x0:x1], modelo))
        return iguais >= 0.97 * len(modelo)

    topo = base = meio
    while topo > 0 and igual(topo - 1):
        topo -= 1
    while base < len(pixels) - 1 and igual(base + 1):
        base += 1
    return topo, base - topo + 1


def reconhecer_codigos(pixels):
    """Procura Code 128 e QR Code e apaga da imagem os que forem convertidos."""
    altura, largura = len(pixels), len(pixels[0])
    plano = bytes(0 if p else 255 for linha in pixels for p in linha)
    achados = zxingcpp.read_barcodes(
        memoryview(plano).cast("B", [altura, largura]))

    codigos = []
    for achado in achados:
        p = achado.position
        cantos = [p.top_left, p.top_right, p.bottom_right, p.bottom_left]
        x0 = max(min(c.x for c in cantos), 0)
        x1 = min(max(c.x for c in cantos) + 1, largura)
        y0 = max(min(c.y for c in cantos), 0)
        texto = achado.text
        # Só os códigos "em pé" e com texto simples viram comando
        if abs(achado.orientation) > 2 or not texto.isprintable() \
                or any(s in texto for s in '^~"\\'):
            continue

        if achado.format == zxingcpp.BarcodeFormat.Code128:
            meio = (y0 + max(c.y for c in cantos)) // 2
            while x0 > 0 and pixels[meio][x0 - 1]:
                x0 -= 1
            while x0 < x1 and not pixels[meio][x0]:
                x0 += 1
            while x1 < largura and pixels[meio][x1]:
                x1 += 1
            while x1 > x0 and not pixels[meio][x1 - 1]:
                x1 -= 1
            modulos = len(Code128(texto).build()[0])
            modulo = max(round((x1 - x0) / modulos), 1)
            if abs(modulos * modulo - (x1 - x0)) > 0.08 * (x1 - x0):
                continue   # ficaria de outro tamanho: mantém como desenho
            y, h = altura_das_barras(pixels, meio, x0, x1)
            codigos.append(("barra", x0, y, modulo, h, texto))
            area = (x0, y, x1, y + h)

        elif achado.format == zxingcpp.BarcodeFormat.QRCode:
            fim = x0              # o canto do QR tem um quadrado de 7 módulos
            while fim < largura and pixels[y0 + 1][fim]:
                fim += 1
            modulo = max(round((fim - x0) / 7), 1)
            nivel = achado.ec_level if achado.ec_level in list("LMQH") else "M"
            lado = len(segno.make(texto, error=nivel, micro=False,
                                  boost_error=False).matrix) * modulo
            if abs(lado - (x1 - x0)) > 0.08 * (x1 - x0):
                continue
            codigos.append(("qr", x0, y0, modulo, nivel, texto))
            area = (x0, y0, x0 + lado, y0 + lado)
        else:
            continue

        ax0, ay0, ax1, ay1 = area
        for linha in pixels[max(ay0 - 1, 0):ay1 + 1]:
            trecho = slice(max(ax0 - 1, 0), min(ax1 + 1, largura))
            linha[trecho] = bytes(len(linha[trecho]))
    return codigos


# ---------- Passo 3: escrever o script ----------

def blocos(pixels):
    """Agrupa os pontos pretos em retângulos (x, y, largura, altura)."""
    abertos, prontos = {}, []
    for y, linha in enumerate(pixels + [bytearray(len(pixels[0]))]):
        trechos, x = set(), linha.find(1)
        while x >= 0:
            fim = linha.find(0, x)
            fim = len(linha) if fim < 0 else fim
            trechos.add((x, fim - x))
            x = linha.find(1, fim)
        for trecho in list(abertos):
            if trecho not in trechos:
                inicio = abertos.pop(trecho)
                prontos.append((trecho[0], inicio, trecho[1], y - inicio))
        for trecho in trechos:
            abertos.setdefault(trecho, y)
    return sorted(prontos, key=lambda b: (b[1], b[0]))


def grafico_zpl(pixels):
    """^GFA: cada ponto é 1 bit; 8 pontos formam um byte em hexadecimal."""
    bytes_linha = (len(pixels[0]) + 7) // 8
    partes = []
    for linha in pixels:
        bits = "".join("1" if p else "0" for p in linha).ljust(bytes_linha * 8, "0")
        partes.append(f"{int(bits, 2):0{bytes_linha * 2}X}")
    total = bytes_linha * len(pixels)
    return f"^FO0,0^GFA,{total},{total},{bytes_linha},{''.join(partes)}^FS"


def converter(imagem, linguagem, largura):
    """Devolve o script e a quantidade de códigos reconhecidos."""
    pixels = linhas_de_pixels(preparar(imagem, largura))
    altura = len(pixels)
    codigos = reconhecer_codigos(pixels)

    if linguagem == "ZPL":
        script = ["^XA", f"^PW{largura}", f"^LL{altura}", grafico_zpl(pixels)]
        for tipo, x, y, modulo, extra, texto in codigos:
            if tipo == "barra":
                script.append(f"^FO{x},{y}^BY{modulo}^BCN,{extra},N,N,N^FD{texto}^FS")
            else:
                script.append(f"^FO{x},{y}^BQN,2,{modulo}^FD{extra}A,{texto}^FS")
        script.append("^XZ")
    else:
        script = ["N", f"q{largura}", f"Q{altura},24"]
        script += [f"LO{x},{y},{w},{h}" for x, y, w, h in blocos(pixels)]
        for tipo, x, y, modulo, extra, texto in codigos:
            if tipo == "barra":
                script.append(f'B{x},{y},0,1,{modulo},{modulo * 2},{extra},N,"{texto}"')
            else:
                script.append(f'b{x},{y},Q,m2,s{modulo},e{extra},"{texto}"')
        script.append("P1")
    return "\n".join(script), len(codigos)


# ---------- A janela de conversão ----------

class JanelaConversao(QDialog):
    def __init__(self, principal):
        super().__init__(principal)
        self.principal = principal
        self.imagem = None
        self.setWindowTitle("Conversão de imagem em script")
        self.resize(1100, 700)
        self.setAcceptDrops(True)   # permite arrastar o arquivo para a janela

        importar = QPushButton("Importar imagem")
        importar.clicked.connect(self.escolher)
        self.linguagem = QComboBox()
        self.linguagem.addItems(["ZPL", "EPL"])
        self.largura = QSpinBox()
        self.largura.setRange(50, 2400)
        self.largura.setValue(812)
        self.largura.setSuffix(" pontos")
        self.linguagem.currentTextChanged.connect(self.atualizar)
        self.largura.editingFinished.connect(self.atualizar)

        topo = QHBoxLayout()
        for item in (importar, QLabel("Linguagem:"), self.linguagem,
                     QLabel("Largura:"), self.largura):
            topo.addWidget(item)
        topo.addStretch()

        self.previa = QLabel("Importe ou arraste um PNG ou JPG")
        self.previa.setObjectName("etiqueta")
        self.previa.setAlignment(Qt.AlignCenter)
        self.previa.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.script = QPlainTextEdit()
        self.script.setReadOnly(True)
        self.script.setPlaceholderText("O script gerado aparecerá aqui")
        meio = QHBoxLayout()
        meio.addWidget(self.previa, 1)
        meio.addWidget(self.script, 1)

        self.aviso = QLabel("")
        copiar = QPushButton("Copiar script")
        copiar.clicked.connect(
            lambda: QApplication.clipboard().setText(self.script.toPlainText()))
        abrir = QPushButton("Testar no visualizador")
        abrir.setObjectName("principal")
        abrir.clicked.connect(self.testar)
        rodape = QHBoxLayout()
        rodape.addWidget(self.aviso, 1)
        rodape.addWidget(copiar)
        rodape.addWidget(abrir)

        layout = QVBoxLayout(self)
        layout.addLayout(topo)
        layout.addLayout(meio, 1)
        layout.addLayout(rodape)

    def escolher(self):
        caminho, _ = QFileDialog.getOpenFileName(
            self, "Importar etiqueta", "", "Imagens (*.png *.jpg *.jpeg)")
        if caminho:
            self.carregar(caminho)

    def dragEnterEvent(self, evento):
        if evento.mimeData().hasUrls():
            evento.acceptProposedAction()

    def dropEvent(self, evento):
        self.carregar(evento.mimeData().urls()[0].toLocalFile())

    def carregar(self, caminho):
        imagem = QImage(caminho)
        if imagem.isNull():
            self.aviso.setText("Não foi possível abrir essa imagem.")
            return
        self.imagem = imagem
        self.largura.setValue(imagem.width())
        area = self.previa.contentsRect().size()
        self.previa.setPixmap(QPixmap.fromImage(imagem).scaled(
            area, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.atualizar()

    def atualizar(self):
        if self.imagem is None:
            return
        largura = self.largura.value()
        if self.imagem.height() * largura / self.imagem.width() > 6000:
            self.aviso.setText("Imagem alta demais: reduza a largura.")
            self.script.clear()
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            texto, codigos = converter(
                self.imagem, self.linguagem.currentText(), largura)
        finally:
            QApplication.restoreOverrideCursor()
        self.script.setPlainText(texto)
        self.aviso.setText(f"Códigos reconhecidos: {codigos}")

    def testar(self):
        """Leva o script para a tela principal e gera a etiqueta."""
        if not self.script.toPlainText():
            return
        self.principal.linguagem.setCurrentText(self.linguagem.currentText())
        self.principal.editor.setPlainText(self.script.toPlainText())
        self.accept()
        self.principal.gerar_etiqueta()