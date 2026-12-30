import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QSplitter, QVBoxLayout, QWidget,
)

import epl
import zpl
from conversao import JanelaConversao

# Aparência do programa (QSS funciona de forma parecida com CSS)
ESTILO = """
QWidget { background: #EEF1F4; color: #1D2733; font-size: 14px; }
QMenuBar { background: #1D2733; color: white; padding: 4px; }
QMenuBar::item { background: transparent; padding: 6px 12px; }
QMenuBar::item:selected { background: #34465A; border-radius: 4px; }
QMenu { background: white; border: 1px solid #CBD3DC; }
QMenu::item { padding: 8px 32px 8px 16px; }
QMenu::item:selected { background: #1F6FEB; color: white; }
QFrame#painel { background: white; border: 1px solid #D5DCE4; border-radius: 10px; }
QFrame#painel QLabel { background: transparent; }
QLabel#titulo { font-size: 18px; font-weight: 600; }
QLabel#etiqueta {
    border: 2px dashed #B8C2CE; border-radius: 6px; color: #66768A;
}
QPlainTextEdit {
    background: #F8FAFB; border: 1px solid #D5DCE4; border-radius: 6px; padding: 8px;
}
QPushButton {
    background: white; border: 1px solid #CBD3DC; border-radius: 6px; padding: 9px 20px;
}
QPushButton:hover { border-color: #1F6FEB; }
QPushButton#principal { background: #1F6FEB; border-color: #1F6FEB; color: white; }
QPushButton#principal:hover { background: #185ABC; }
QSplitter::handle { background: transparent; width: 12px; }
"""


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

        ajuda = self.menuBar().addMenu("Ajuda")
        ajuda.addAction("Sobre", self.mostrar_sobre)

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
        gerar = QPushButton("Gerar etiqueta")
        gerar.setObjectName("principal")
        gerar.clicked.connect(self.gerar_etiqueta)
        botoes.addWidget(importar)
        botoes.addStretch()
        botoes.addWidget(gerar)
        layout_script.addLayout(botoes)

        # Lado direito: prévia
        painel_previa, layout_previa = self.criar_painel("Prévia")
        self.previa = QLabel("A etiqueta gerada aparecerá aqui")
        self.previa.setObjectName("etiqueta")
        self.previa.setAlignment(Qt.AlignCenter)
        # Impede que uma imagem grande estique a janela
        self.previa.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        layout_previa.addWidget(self.previa, stretch=1)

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

    def abrir_conversao(self):
        JanelaConversao(self).exec()

    def gerar_etiqueta(self):
        interpretador = epl if self.linguagem.currentText() == "EPL" else zpl
        imagem = interpretador.gerar_imagem(self.editor.toPlainText())
        if imagem is None:
            self.previa.setText("Nada para desenhar. Confira o script e a linguagem.")
            return

        figura = QPixmap.fromImage(imagem)
        area = self.previa.contentsRect().size()
        if figura.width() > area.width() or figura.height() > area.height():
            figura = figura.scaled(area, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.previa.setPixmap(figura)
        self.statusBar().showMessage(
            f"Etiqueta gerada: {imagem.width()} x {imagem.height()} pontos", 5000
        )

    def mostrar_sobre(self):
        texto = (
            "Interpreter - Versão 1.0\n\n"
            "Desenvolvido por Yan Falcão\n"
            "Empresa: UNO ERP\n\n"
            "Cientista da Computação focado em implantação de ERPs\n"
            "personalizados, plugins e extensões, com apoio de IA,\n"
            "APIs e automação de fluxos.\n\n"
            "Ano de criação: 2027"
        )
        QMessageBox.about(self, "Sobre", texto)


app = QApplication(sys.argv)
app.setStyle("Fusion")
app.setStyleSheet(ESTILO)
janela = Janela()
janela.showMaximized()
sys.exit(app.exec())