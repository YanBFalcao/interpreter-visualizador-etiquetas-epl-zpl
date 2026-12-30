# 🏷️ Interpreter — Visualizador e Conversor de Etiquetas (EPL & ZPL)

## 📋 Início

| Campo | Informação |
| :--- | :--- |
| **Autor da Documentação** | Yan Falcão |
| **Data de Conclusão** | 2026-12-30 |
| **Título** | Interpreter (Visualizador e Conversor de Etiquetas EPL & ZPL) |

## 📝 Resumo

Aplicação desktop em **Python** e **PySide6** para interpretar, visualizar, converter e exportar etiquetas térmicas nos formatos **ZPL** e **EPL**, com prévia em tempo real, estimativa de colunas, suporte a temas claro/escuro e conversão de imagens em scripts (`^GFA` / `LO`).

## 🧱 Stack & Estrutura

- **Stack:** Python, PySide6 (Qt), `python-barcode` (Code 128), `segno` (QR Code), `zxing-cpp`, ZPL, EPL
- `main.py` — janela principal, editor com debounce, prévia, painel de características e exportação
- `zpl.py` — interpretador e renderizador de comandos ZPL (`^PW`, `^LL`, `^FO`, `^BY`, `^BC`, `^BQ`, `^GF`, `^GB`, `^FS`)
- `epl.py` — interpretador e renderizador de comandos EPL (`N`, `q`, `Q`, `LO`, `LW`, `LE`, `X`, `A`, `B`, `b`)
- `conversao.py` — diálogo de importação/arraste de imagens (PNG/JPG), leitura de códigos e geração de script ZPL/EPL
- `colunas.py` — heurística para estimar a quantidade de colunas da etiqueta por repetição de assinatura/posição
- `exportar.py` — exportação de imagens (`.png`, `.jpg`, `.pdf` com dimensões em mm via DPI) e scripts (`.txt`) na Área de Trabalho
- `temas.py` — paletas e folhas de estilo para os temas **claro** e **escuro**
- `icone.py` — geração programática do ícone do aplicativo (`256x256`)
- `sobre.py` — janela "Sobre" com links para GitHub e LinkedIn
- `requirements.txt` — dependências do projeto

## 🔍 Principais pontos levantados

- **Prévia reativa com debounce:** aguarda 400 ms após alterações no editor ou na linguagem antes de reprocessar a etiqueta.
- **Métricas por DPI configurável:** calcula dimensões em centímetros (`203`, `300` ou `600` DPI), contagem de textos, caixas/linhas, códigos de barras, QR Codes e estimativa de colunas.
- **Conversão imagem → script:** reconhece Code 128 e QR Codes alinhados via `zxing-cpp`, remove as áreas convertidas e rasteriza o restante em `^GFA` (ZPL) ou blocos `LO` (EPL), com limite de altura projetado (`6000` pontos).
- **Exportação sem sobrescrita:** gera nomes com timestamp na Área de Trabalho e ajusta o tamanho do PDF conforme DPI e milímetros.
- **Temas consistentes:** alterna `QPalette` e `QSS` entre modo claro e escuro sem alterar o layout.

## 🛠️ Programas e outros utilizados

- **Python + PySide6** — interface desktop, pintura vetorial/raster (`QPainter`) e menus
- **zxing-cpp / segno / python-barcode** — leitura e geração de QR Codes e códigos de barras Code 128
- **ZPL / EPL** — linguagens de impressão térmica interpretadas pela aplicação

## 🖼️ Imagens e Vídeos

- **Demonstração em GIF:** execução ponta a ponta do Interpreter (editor, prévia e conversão).  
  ![Demonstração Interpreter](./assets/INTERPRETER.gif)

- **Tela principal (tema claro):** editor de script, prévia da etiqueta e painel de características.  
  ![Tela principal](./assets/INTERPRETER.jpg)

- **Tela principal (tema escuro):** mesma interface com a paleta escura aplicada.  
  ![Tema escuro](./assets/INTERPRETER-TEMA-ESCURO.jpg)

- **Conversão de imagem em script:** importação de etiqueta e geração do código.  
  ![Conversão de script](./assets/CONVERS%C3%83O-SCRIPT.jpg)

- **Conversão em ZPL:** exemplo de saída convertida para linguagem ZPL.  
  ![Conversão ZPL](./assets/CONVERSAO-SCRIPT-ZPL.jpg)

- **Exemplo de etiqueta:** imagem base usada como referência ou entrada.  
  ![Etiqueta exemplo](./assets/ETIQUETA%20EXEMPLO.jpg)

- **Etiqueta EPL:** prévia renderizada a partir de script EPL.  
  ![Etiqueta EPL](./assets/ETIQUETA%20EPL.jpg)

- **Etiqueta ZPL:** prévia renderizada a partir de script ZPL.  
  ![Etiqueta ZPL](./assets/ETIQUETA%20ZPL.jpg)

  - **Janela "Sobre":** apresentação do aplicativo, versão e links de contato.  
  ![Sobre](./assets/SOBRE.jpg)
