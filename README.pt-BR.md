# Conversor de CR3 para JPG

[English](README.md) · **Português (Brasil)**

Converte em lote fotos RAW **.CR3** da Canon para **.JPG**, com interface gráfica e linha de comando.

![Janela do programa após uma conversão](docs/screenshot.png)

## Recursos

- Converte uma pasta inteira (com ou sem subpastas) ou arquivos escolhidos
- Processamento em paralelo, barra de progresso e botão de cancelar
- Rotação automática conforme a orientação gravada pela câmera
- JPGs que já existem são pulados, a menos que você mande sobrescrever
- Tudo em um único arquivo Python

| Modo | O que faz | Velocidade |
|---|---|---|
| `rapido` | Extrai a prévia JPEG embutida no RAW | Mais rápido |
| `meio` | Revela o RAW em metade da resolução | Intermediário |
| `completo` | Revela o RAW em resolução total | Mais lento |

Nos modos `meio` e `completo`, os dados da câmera (EXIF) não vão para o JPG.

## Instalação

Requer Python 3 (com Tkinter, incluído no instalador oficial para Windows).

```bash
pip install -r requirements.txt
```

## Uso

Abrir a interface:

```bash
python cr3_para_jpg.py
```

Ou usar o terminal:

```bash
python cr3_para_jpg.py "C:\Fotos" -m completo -r -o "C:\Fotos\jpg"
```

| Opção | Significado |
|---|---|
| `-o` | Pasta de saída (padrão: ao lado de cada original) |
| `-m` | Modo: `rapido`, `meio` ou `completo` |
| `-q` | Qualidade do JPG (padrão: 92) |
| `-p` | Número de processos em paralelo |
| `-r` | Incluir subpastas |
| `-s` | Sobrescrever JPGs existentes |

## Gerar o executável para Windows

Dê dois cliques em `criar_exe.bat`. O programa é criado na pasta `dist` e roda sem Python instalado.

## Licença

[MIT](LICENSE). As bibliotecas de terceiros mantêm as próprias licenças.
