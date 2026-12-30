"""Estima quantas colunas a etiqueta tem, procurando um desenho repetido."""


def assinatura(item):
    """Tipo, altura na etiqueta e formato. A posição X e o conteúdo ficam de fora."""
    tipo, y = item[0], item[2]
    if tipo == "texto":
        return (tipo, y, item[4], item[5])
    if tipo == "texto_epl":
        return (tipo, y, item[4], item[6])
    if tipo in ("barra", "qr"):
        return (tipo, y, item[4])
    if tipo == "grafico":
        return (tipo, y, item[3].width(), item[3].height())
    return (tipo, y) + tuple(item[3:])      # caixa e inverter


def contar_colunas(itens):
    grupos = {}
    for item in itens:
        grupos.setdefault(assinatura(item), []).append(item[1])

    referencia = None
    for posicoes in grupos.values():
        posicoes.sort()
        # distância de cada repetição até a primeira
        distancias = [x - posicoes[0] for x in posicoes]
        if referencia is None:
            referencia = distancias
        # todos os elementos precisam se repetir da mesma forma
        if len(distancias) != len(referencia) or any(
                abs(a - b) > 8 for a, b in zip(distancias, referencia)):
            return 1

    if not referencia or len(referencia) < 2:
        return 1
    # repetições muito próximas não são colunas
    if min(b - a for a, b in zip(referencia, referencia[1:])) < 100:
        return 1
    return len(referencia)