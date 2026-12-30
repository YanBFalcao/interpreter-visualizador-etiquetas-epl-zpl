"""Salva a etiqueta e o script na Área de Trabalho."""
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QMarginsF, QRect, QSizeF, QStandardPaths
from PySide6.QtGui import QPageSize, QPainter, QPdfWriter


def novo_caminho(extensao, rotulo="etiqueta"):
    """Ex.: Área de Trabalho/etiqueta_20261230_141500.png (não sobrescreve)."""
    pasta = Path(QStandardPaths.writableLocation(QStandardPaths.DesktopLocation))
    base = f"{rotulo}_{datetime.now():%Y%m%d_%H%M%S}"
    caminho = pasta / f"{base}.{extensao}"
    numero = 2
    while caminho.exists():
        caminho = pasta / f"{base}_{numero}.{extensao}"
        numero += 1
    return caminho


def salvar_imagem(imagem, formato, dpi):
    """Salva em png, jpg ou pdf. Devolve o caminho; gera OSError se falhar."""
    caminho = novo_caminho(formato)
    if formato == "pdf":
        pdf = QPdfWriter(str(caminho))
        pdf.setResolution(dpi)
        # A página do PDF tem o tamanho real da etiqueta, em milímetros
        tamanho = QSizeF(imagem.width() / dpi * 25.4, imagem.height() / dpi * 25.4)
        pdf.setPageSize(QPageSize(tamanho, QPageSize.Millimeter,
                                  "", QPageSize.ExactMatch))
        pdf.setPageMargins(QMarginsF(0, 0, 0, 0))
        pintor = QPainter()
        if not pintor.begin(pdf):
            raise OSError("não foi possível criar o PDF")
        pintor.drawImage(QRect(0, 0, imagem.width(), imagem.height()), imagem)
        pintor.end()
    elif not imagem.save(str(caminho), None, 95 if formato == "jpg" else -1):
        raise OSError("não foi possível salvar a imagem")
    return caminho


def salvar_script(script, linguagem):
    # .txt abre no Bloco de Notas; a linguagem fica no nome do arquivo
    caminho = novo_caminho("txt", f"etiqueta_{linguagem.lower()}")
    caminho.write_text(script, encoding="utf-8")
    return caminho