"""Cores dos temas claro e escuro. O desenho das telas é o mesmo nos dois."""
from string import Template

from PySide6.QtGui import QColor, QPalette

# Cada nome tem uma cor em cada tema
TEMAS = {
    "claro": dict(
        fundo="#EEF1F4", cartao="#FFFFFF", campo="#F8FAFB", texto="#1D2733",
        suave="#66768A", borda="#D5DCE4", tracejado="#B8C2CE",
        menu="#1D2733", menu_ativo="#34465A"),
    "escuro": dict(
        fundo="#12171E", cartao="#1B222C", campo="#141A22", texto="#E6EBF1",
        suave="#93A1B3", borda="#2F3A48", tracejado="#465466",
        menu="#0B0F14", menu_ativo="#263241"),
}

# $nome é substituído pela cor do tema escolhido
MODELO = Template("""
QWidget { background: $fundo; color: $texto; font-size: 14px; }
QMenuBar { background: $menu; color: white; padding: 4px; }
QMenuBar::item { background: transparent; padding: 6px 12px; }
QMenuBar::item:selected { background: $menu_ativo; border-radius: 4px; }
QMenu { background: $cartao; border: 1px solid $borda; }
QMenu::item { padding: 8px 32px 8px 28px; }
QMenu::item:selected { background: #1F6FEB; color: white; }
QFrame#painel { background: $cartao; border: 1px solid $borda; border-radius: 10px; }
QFrame#painel QLabel { background: transparent; }
QFrame#cartao { background: $campo; border: 1px solid $borda; border-radius: 8px; }
QFrame#cartao QLabel { border: none; background: transparent; }
QLabel#titulo { font-size: 18px; font-weight: 600; }
QLabel#campo { color: $suave; }
QLabel#valor { font-weight: 600; }
QLabel#etiqueta {
    border: 2px dashed $tracejado; border-radius: 6px; color: $suave;
}
QPlainTextEdit {
    background: $campo; border: 1px solid $borda; border-radius: 6px; padding: 8px;
}
QPushButton {
    background: $cartao; border: 1px solid $borda; border-radius: 6px; padding: 9px 12px;
}
QPushButton:hover { border-color: #1F6FEB; }
QPushButton#principal { background: #1F6FEB; border-color: #1F6FEB; color: white; }
QPushButton#principal:hover { background: #185ABC; }
QSplitter::handle { background: transparent; width: 12px; }
""")


def estilo(nome):
    return MODELO.substitute(TEMAS[nome])


def paleta(nome):
    """Cores usadas pelos controles que o Qt desenha sozinho (listas e setas)."""
    cores = TEMAS[nome]
    resultado = QPalette()
    for papel, cor in (
        (QPalette.Window, cores["fundo"]), (QPalette.WindowText, cores["texto"]),
        (QPalette.Base, cores["campo"]), (QPalette.Text, cores["texto"]),
        (QPalette.Button, cores["cartao"]), (QPalette.ButtonText, cores["texto"]),
        (QPalette.Highlight, "#1F6FEB"), (QPalette.HighlightedText, "#FFFFFF"),
        (QPalette.PlaceholderText, cores["suave"]),
    ):
        resultado.setColor(papel, QColor(cor))
    return resultado