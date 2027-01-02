from PySide6.QtWidgets import QApplication
from icone import criar_icone

app = QApplication([])      # o Qt precisa disso para desenhar
criar_icone().pixmap(256, 256).save("icone.ico")