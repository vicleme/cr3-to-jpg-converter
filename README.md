# CR3 to JPG Converter

**English** · [Português (Brasil)](README.pt-BR.md)

Batch convert Canon **.CR3** RAW photos to **.JPG**, with a desktop interface and a command line.

> The interface and command-line messages are in Brazilian Portuguese.

![Application window after a conversion](docs/screenshot.png)

## Features

- Convert a whole folder (optionally with subfolders) or selected files
- Parallel processing, progress bar and cancel button
- Automatic rotation based on the orientation stored by the camera
- Existing JPGs are skipped unless you choose to overwrite them
- Everything in a single Python file

| Mode | What it does | Speed |
|---|---|---|
| `rapido` (fast) | Extracts the JPEG preview embedded in the RAW | Fastest |
| `meio` (half) | Develops the RAW at half resolution | Medium |
| `completo` (full) | Develops the RAW at full resolution | Slowest |

In `meio` and `completo`, camera metadata (EXIF) is not copied to the JPG.

## Installation

Requires Python 3 (with Tkinter, included in the official Windows installer).

```bash
pip install -r requirements.txt
```

## Usage

Open the interface:

```bash
python cr3_para_jpg.py
```

Or use the command line:

```bash
python cr3_para_jpg.py "C:\Photos" -m completo -r -o "C:\Photos\jpg"
```

| Option | Meaning |
|---|---|
| `-o` | Output folder (default: next to each original) |
| `-m` | Mode: `rapido`, `meio` or `completo` |
| `-q` | JPG quality (default: 92) |
| `-p` | Number of parallel processes |
| `-r` | Include subfolders |
| `-s` | Overwrite existing JPGs |

## Building a Windows executable

Double-click `criar_exe.bat`. The program is created in the `dist` folder and runs without Python installed.

## License

[MIT](LICENSE). Third-party libraries keep their own licenses.
