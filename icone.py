"""Desenha o ícone do programa: uma etiqueta com código de barras."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap


def criar_icone():
    figura = QPixmap(256, 256)
    figura.fill(Qt.transparent)
    pintor = QPainter(figura)
    pintor.setRenderHint(QPainter.Antialiasing)
    pintor.setPen(Qt.NoPen)

    pintor.setBrush(QColor("#1F6FEB"))            # fundo azul
    pintor.drawRoundedRect(0, 0, 256, 256, 52, 52)
    pintor.setBrush(Qt.white)                     # etiqueta branca
    pintor.drawRoundedRect(36, 52, 184, 152, 16, 16)

    pintor.setBrush(QColor("#1D2733"))
    pintor.drawRect(56, 74, 100, 16)              # linha de texto
    x = 56
    for largura in (10, 5, 16, 5, 10, 16, 5, 10): # barras
        pintor.drawRect(x, 108, largura, 76)
        x += largura + 9
    pintor.end()
    return QIcon(figura)