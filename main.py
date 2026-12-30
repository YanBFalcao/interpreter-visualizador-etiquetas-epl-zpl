import ctypes
import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QActionGroup, QFont, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow,
    QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QSplitter, QVBoxLayout, QWidget,
)

import epl
import zpl
from colunas import contar_colunas
from conversao import JanelaConversao
from exportar import salvar_imagem, salvar_script
from icone import criar_icone
from sobre import JanelaSobre
from temas import estilo, paleta

class Janela(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Interpreter")
        self.setMinimumSize(900, 600)
        self.criar_menu()
        self.criar_tela()
        self.statusBar().showMessage("Pronto")

    def criar_menu(self):
        arquivo = self.menuBar().addMenu("Arquivo")
        arquivo.addAction("Conversão", self.abrir_conversao)
        arquivo.addSeparator()
        arquivo.addAction("Sair", self.close).setShortcut("Ctrl+Q")

        exibir = self.menuBar().addMenu("Exibir")
        grupo = QActionGroup(self)      # só um tema fica marcado por vez
        for nome in ("claro", "escuro"):
            acao = exibir.addAction(f"Tema {nome}")
            acao.setCheckable(True)
            acao.setChecked(nome == "claro")
            acao.triggered.connect(lambda _, n=nome: self.aplicar_tema(n))
            grupo.addAction(acao)

        ajuda = self.menuBar().addMenu("Ajuda")
        ajuda.addAction("Sobre", self.mostrar_sobre)

    def aplicar_tema(self, nome):
        aplicativo = QApplication.instance()
        aplicativo.setPalette(paleta(nome))
        aplicativo.setStyleSheet(estilo(nome))

    def criar_painel(self, titulo):
        """Cria um cartão branco com título e devolve o cartão e seu layout."""
        painel = QFrame()
        painel.setObjectName("painel")
        layout = QVBoxLayout(painel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        rotulo = QLabel(titulo)
        rotulo.setObjectName("titulo")
        layout.addWidget(rotulo)
        return painel, layout

    def criar_tela(self):
        # Lado esquerdo: script
        painel_script, layout_script = self.criar_painel("Script")

        self.linguagem = QComboBox()
        self.linguagem.addItems(["ZPL", "EPL"])
        layout_script.addWidget(self.linguagem)

        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Cole ou digite o script da etiqueta aqui")
        fonte = QFont("Consolas")
        fonte.setStyleHint(QFont.Monospace)
        self.editor.setFont(fonte)
        layout_script.addWidget(self.editor)

        botoes = QHBoxLayout()
        importar = QPushButton("Importar etiqueta")
        importar.clicked.connect(self.abrir_conversao)
        limpar = QPushButton("Limpar campos")
        limpar.clicked.connect(self.limpar_campos)
        botoes.addWidget(importar)
        botoes.addStretch()
        botoes.addWidget(limpar)
        layout_script.addLayout(botoes)

        # Lado direito: prévia
        painel_previa, layout_previa = self.criar_painel("Prévia")
        self.previa = QLabel("A etiqueta gerada aparecerá aqui")
        self.previa.setObjectName("etiqueta")
        self.previa.setAlignment(Qt.AlignCenter)
        # Impede que uma imagem grande estique a janela
        self.previa.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        layout_previa.addWidget(self.previa, stretch=1)

        layout_previa.addWidget(self.criar_cartao())

        exportar = QHBoxLayout()
        botao_imagem = QPushButton("Exportar imagem")
        opcoes = QMenu(botao_imagem)
        for formato in ("png", "jpg", "pdf"):
            opcoes.addAction(f"Salvar como .{formato}",
                             lambda f=formato: self.exportar_imagem(f))
        botao_imagem.setMenu(opcoes)
        botao_script = QPushButton("Exportar script")
        botao_script.clicked.connect(self.exportar_script)
        exportar.addStretch()
        exportar.addWidget(botao_imagem)
        exportar.addWidget(botao_script)
        layout_previa.addLayout(exportar)

        # Divisor que permite redimensionar os dois lados
        divisor = QSplitter(Qt.Horizontal)
        divisor.addWidget(painel_script)
        divisor.addWidget(painel_previa)
        divisor.setChildrenCollapsible(False)
        divisor.setSizes([500, 700])

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.addWidget(divisor)
        self.setCentralWidget(central)

        # Atualização automática: espera uma pausa na digitação
        self.espera = QTimer(self)
        self.espera.setSingleShot(True)
        self.espera.setInterval(400)
        self.espera.timeout.connect(self.atualizar_previa)
        self.editor.textChanged.connect(lambda: self.espera.start())
        self.linguagem.currentTextChanged.connect(lambda: self.espera.start())

    def abrir_conversao(self):
        JanelaConversao(self).exec()

    def limpar_campos(self):
        self.editor.clear()
        self.previa.clear()
        self.previa.setText("A etiqueta gerada aparecerá aqui")
        self.ultima = self.dados_etiqueta = None
        self.mostrar_informacoes()
        self.statusBar().showMessage("Campos limpos", 3000)
        self.editor.setFocus()

    def criar_cartao(self):
        """Quadro com as características, em pares de nome e valor."""
        cartao = QFrame()
        cartao.setObjectName("cartao")
        grade = QGridLayout(cartao)
        grade.setContentsMargins(16, 12, 16, 12)
        grade.setHorizontalSpacing(16)

        titulo = QLabel("Características")
        titulo.setObjectName("valor")
        self.dpi = QComboBox()
        self.dpi.addItems(["203", "300", "600"])
        self.dpi.currentTextChanged.connect(self.mostrar_informacoes)
        grade.addWidget(titulo, 0, 0, 1, 2)
        grade.addWidget(QLabel("DPI da impressora:"), 0, 2)
        grade.addWidget(self.dpi, 0, 3)

        nomes = ["Linguagem", "Tamanho", "Em pontos", "Colunas (estimado)",
                 "Textos", "Linhas e caixas", "Códigos de barras", "QR Codes"]
        self.valores = {}
        for i, nome in enumerate(nomes):
            linha, coluna = 1 + i % 4, (i // 4) * 2   # duas colunas de quatro
            campo = QLabel(nome)
            campo.setObjectName("campo")
            valor = QLabel()
            valor.setObjectName("valor")
            grade.addWidget(campo, linha, coluna)
            grade.addWidget(valor, linha, coluna + 1)
            self.valores[nome] = valor
        grade.setColumnMinimumWidth(1, 125)   # evita que o quadro mude de largura
        grade.setColumnMinimumWidth(3, 70)
        grade.setColumnStretch(1, 1)
        grade.setColumnStretch(3, 1)

        self.ultima = None          # (imagem, script, linguagem) já gerados
        self.dados_etiqueta = None
        self.mostrar_informacoes()
        return cartao

    def mostrar_informacoes(self):
        """Preenche o cartão com os dados da última etiqueta gerada."""
        for valor in self.valores.values():
            valor.setText("—")
        if self.dados_etiqueta is None:
            return

        linguagem, largura, altura, itens, estimado = self.dados_etiqueta
        # polegadas = pontos / DPI, e 1 polegada = 2,54 cm
        dpi = int(self.dpi.currentText())
        cm_l = f"{largura / dpi * 2.54:.1f}".replace(".", ",")
        cm_a = f"{altura / dpi * 2.54:.1f}".replace(".", ",")
        tipos = [item[0] for item in itens]

        dados = {
            "Linguagem": linguagem,
            "Tamanho": ("≈ " if estimado else "") + f"{cm_l} x {cm_a} cm",
            "Em pontos": f"{largura} x {altura}",
            "Colunas (estimado)": contar_colunas(itens),
            "Textos": tipos.count("texto") + tipos.count("texto_epl"),
            "Linhas e caixas": tipos.count("caixa"),
            "Códigos de barras": tipos.count("barra"),
            "QR Codes": tipos.count("qr"),
        }
        for nome, texto in dados.items():
            self.valores[nome].setText(str(texto))

    def exportar_imagem(self, formato):
        if self.ultima is None:
            self.avisar_sem_etiqueta()
            return
        dpi = int(self.dpi.currentText())
        self.salvar(lambda: salvar_imagem(self.ultima[0], formato, dpi))

    def exportar_script(self):
        if self.ultima is None:
            self.avisar_sem_etiqueta()
            return
        self.salvar(lambda: salvar_script(self.ultima[1], self.ultima[2]))

    def avisar_sem_etiqueta(self):
        QMessageBox.warning(self, "Exportar", "Insira um script válido antes de exportar.")

    def salvar(self, acao):
        try:
            caminho = acao()
        except OSError as erro:
            QMessageBox.warning(self, "Exportar", f"Não foi possível exportar: {erro}")
            return
        QMessageBox.information(
            self, "Exportar", f"Arquivo exportado com sucesso!\n\n{caminho}")

    def atualizar_previa(self):
        if self.editor.toPlainText().strip():
            self.gerar_etiqueta()
        else:                       # editor vazio: volta ao estado inicial
            self.previa.clear()
            self.previa.setText("A etiqueta gerada aparecerá aqui")
            self.ultima = self.dados_etiqueta = None
            self.mostrar_informacoes()

    def gerar_etiqueta(self):
        interpretador = epl if self.linguagem.currentText() == "EPL" else zpl
        imagem = interpretador.gerar_imagem(self.editor.toPlainText())
        if imagem is None:
            self.previa.setText("Nada para desenhar. Confira o script e a linguagem.")
            self.ultima = self.dados_etiqueta = None
            self.mostrar_informacoes()
            return

        self.ultima = (imagem, self.editor.toPlainText(), self.linguagem.currentText())
        itens, largura, altura = interpretador.interpretar(self.editor.toPlainText())
        self.dados_etiqueta = (
            self.linguagem.currentText(), imagem.width(), imagem.height(),
            itens, not (largura and altura),
        )
        self.mostrar_informacoes()

        figura = QPixmap.fromImage(imagem)
        area = self.previa.contentsRect().size()
        if figura.width() > area.width() or figura.height() > area.height():
            figura = figura.scaled(area, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.previa.setPixmap(figura)
        self.statusBar().showMessage(
            f"Etiqueta gerada: {imagem.width()} x {imagem.height()} pontos", 5000
        )

    def mostrar_sobre(self):
        JanelaSobre(self).exec()


app = QApplication(sys.argv)
app.setStyle("Fusion")
app.setPalette(paleta("claro"))
app.setStyleSheet(estilo("claro"))
if sys.platform == "win32":   # faz a barra de tarefas usar o nosso ícone
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Interpreter")
app.setWindowIcon(criar_icone())
janela = Janela()
janela.showMaximized()
sys.exit(app.exec())