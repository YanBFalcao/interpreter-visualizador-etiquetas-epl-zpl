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

- **Tela principal do Interpreter:** editor de script à esquerda, prévia da etiqueta e painel de características à direita.  
  ![Tela principal](./assets/TELA%20PRINCIPAL.jpg)

- **Conversão de imagem em script:** importação de PNG/JPG com reconhecimento de códigos e geração de ZPL/EPL.  
  ![Conversão de imagem](./assets/CONVERSAO%20SCRIPT.png)

- **Exportação de etiqueta:** salvamento em PNG, JPG, PDF ou script TXT na Área de Trabalho.  
  ![Exportação](./assets/EXPORTACAO.png)
