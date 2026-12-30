"""Interpretador EPL básico: transforma o script em uma imagem."""
import re

from zpl import LIMITE, criar_barra, criar_qr, desenhar, numero

# Fontes internas do EPL (1 a 5): largura e altura em pontos, a 203 dpi
FONTES = {"1": (8, 12), "2": (10, 16), "3": (12, 20), "4": (14, 24), "5": (32, 48)}


def texto_entre_aspas(campo):
    """Pega o conteúdo entre aspas; \\" representa uma aspa dentro do texto."""
    achado = re.search(r'"((?:\\.|[^"\\])*)"', campo)
    if not achado:
        return ""
    return re.sub(r"\\(.)", r"\1", achado.group(1))


def interpretar(script):
    """Lê o script linha por linha. No EPL, cada linha é um comando."""
    itens = []
    largura = altura = 0

    for linha in script.splitlines():
        linha = linha.strip()

        if linha == "N":                      # limpa a etiqueta
            itens = []
        elif linha.startswith("q"):           # largura
            largura = numero([linha[1:]], 0, 0)
        elif linha.startswith("Q"):           # comprimento, espaço entre etiquetas
            altura = numero(linha[1:].split(","), 0, 0)
        elif linha.startswith("LE"):          # inverte uma área
            p = linha[2:].split(",")
            itens.append(("inverter", numero(p, 0, 0), numero(p, 1, 0),
                          numero(p, 2, 1), numero(p, 3, 1)))
        elif linha.startswith(("LO", "LW")):  # linha preta ou branca
            p = linha[2:].split(",")
            cor = "black" if linha.startswith("LO") else "white"
            w, h = numero(p, 2, 1), numero(p, 3, 1)
            itens.append(("caixa", numero(p, 0, 0), numero(p, 1, 0),
                          w, h, max(w, h, 1), cor))
        elif linha.startswith("X"):           # caixa: x, y, borda, x final, y final
            p = linha[1:].split(",")
            x, y, borda = numero(p, 0, 0), numero(p, 1, 0), max(numero(p, 2, 1), 1)
            w = max(numero(p, 3, x) - x, borda)
            h = max(numero(p, 4, y) - y, borda)
            itens.append(("caixa", x, y, w, h, borda, "black"))
        elif linha.startswith("A"):           # texto
            # x, y, rotação, fonte, mult. horizontal, mult. vertical, N/R, "texto"
            p = linha[1:].split(",", 7)
            if len(p) < 8:
                continue
            base_w, base_h = FONTES.get(p[3].strip(), FONTES["3"])
            mult_h = max(numero(p, 4, 1), 1)
            mult_v = max(numero(p, 5, 1), 1)
            texto = texto_entre_aspas(p[7])
            largura_texto = min(len(texto) * (base_w + 2) * mult_h, LIMITE)
            itens.append(("texto_epl", numero(p, 0, 0), numero(p, 1, 0), texto,
                          min(base_h * mult_v, LIMITE), largura_texto,
                          numero(p, 2, 0) % 4, p[6].strip().upper() == "R"))
        elif linha.startswith("b"):           # QR Code: bX,Y,Q,opções,"texto"
            p = linha[1:].split(",", 3)
            if len(p) < 4 or p[2].strip().upper() != "Q":
                continue
            opcoes = p[3].split('"')[0]       # tudo antes do texto
            escala = re.search(r"\bs(\d+)", opcoes)
            nivel = re.search(r"\be([LMQH])", opcoes)
            qr = criar_qr(numero(p, 0, 0), numero(p, 1, 0),
                          texto_entre_aspas(p[3]),
                          max(int(escala.group(1)), 1) if escala else 3,
                          nivel.group(1) if nivel else "M")
            if qr:
                itens.append(qr)
        elif linha.startswith("B"):           # código de barras
            p = linha[1:].split(",", 8)
            if len(p) < 9:
                continue
            texto = texto_entre_aspas(p[8])
            x, y, giro = numero(p, 0, 0), numero(p, 1, 0), numero(p, 2, 0) % 4
            barra = None
            if p[3].strip().upper() in ("1", "1A", "1B", "1C"):   # Code 128
                barra = criar_barra(x, y, texto, max(numero(p, 4, 2), 1),
                                    numero(p, 6, 100), giro,
                                    p[7].strip().upper() == "B")
            # Outros tipos ainda aparecem como texto
            itens.append(barra or ("texto_epl", x, y, texto, 24,
                                   len(texto) * 16, giro, False))

    return itens, largura, altura


def gerar_imagem(script):
    return desenhar(*interpretar(script))