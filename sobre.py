"""Tela "Sobre": apresentação do programa e de quem o criou."""
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)

from icone import criar_icone

GITHUB = "https://github.com/yanbfalcao"
LINKEDIN = "https://www.linkedin.com/in/yanfalcao/"

RESUMO = (
    "Atuante em implantação e sustentação de ERPs, integrando "
    "e-commerces, hubs e CRMs via REST/JSON, SQL e n8n, com "
    "IA e Vibe Coding para prototipagem e apoio operacional."
)

def texto(conteudo, nome=""):
    rotulo = QLabel(conteudo)
    rotulo.setObjectName(nome)
    rotulo.setWordWrap(True)
    return rotulo


class JanelaSobre(QDialog):
    def __init__(self, principal):
        super().__init__(principal)
        self.setWindowTitle("Sobre")
        self.setFixedWidth(600)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 20)
        layout.setSpacing(14)

        # Cabeçalho: ícone, nome do programa e autor
        cabecalho = QHBoxLayout()
        cabecalho.setSpacing(16)
        figura = QLabel()
        figura.setPixmap(criar_icone().pixmap(72, 72))
        cabecalho.addWidget(figura, alignment=Qt.AlignTop)
        nomes = QVBoxLayout()
        nomes.addWidget(texto("Interpreter", "titulo"))
        nomes.addWidget(texto("Visualizador de etiquetas EPL e ZPL · Versão 1.0 · 2027",
                              "campo"))
        nomes.addWidget(texto("Yan Falcão · UNO ERP", "valor"))
        nomes.addStretch()
        cabecalho.addLayout(nomes, 1)
        layout.addLayout(cabecalho)

        layout.addWidget(texto(RESUMO))


        # Botões: os dois links abrem no navegador padrão
        botoes = QHBoxLayout()
        for nome, endereco in (("GitHub", GITHUB), ("LinkedIn", LINKEDIN)):
            botao = QPushButton(nome)
            botao.setObjectName("principal")
            botao.setToolTip(endereco)
            botao.setAutoDefault(False)
            botao.clicked.connect(
                lambda _, e=endereco: QDesktopServices.openUrl(QUrl(e)))
            botoes.addWidget(botao)
        botoes.addStretch()
        fechar = QPushButton("Fechar")
        fechar.clicked.connect(self.accept)
        botoes.addWidget(fechar)
        layout.addLayout(botoes)

        # Ajusta a altura ao conteúdo, já contando as quebras de linha
        self.setFixedHeight(layout.totalHeightForWidth(600))