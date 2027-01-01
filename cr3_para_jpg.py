#!/usr/bin/env python3
"""
cr3_para_jpg.py — converte fotos Canon .CR3 em .JPG (interface e terminal).

    python cr3_para_jpg.py                      abre a interface
    python cr3_para_jpg.py FOTOS [opções]       converte pelo terminal
    python cr3_para_jpg.py -h                   mostra as opções

Requer: pip install rawpy pillow   (o tkinter já vem com o Python)
"""
import argparse
import io
import multiprocessing
import os
import queue
import sys
import threading
import time
import tkinter as tk
from concurrent.futures import CancelledError, ProcessPoolExecutor, as_completed
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


# ============================================================
# Motor de conversão
# ============================================================
def listar_cr3(pasta, recursivo=False):
    itens = Path(pasta).rglob("*") if recursivo else Path(pasta).glob("*")
    return sorted(f for f in itens if f.is_file() and f.suffix.lower() == ".cr3")


def _extrair_previa(raw, temporario, qualidade):
    import rawpy
    from PIL import Image

    previa = raw.extract_thumb()
    if previa.format != rawpy.ThumbFormat.JPEG:
        Image.fromarray(previa.data).save(temporario, "JPEG", quality=qualidade)
        return

    # A prévia pode vir "deitada": aplica a rotação registrada no RAW
    giro = {3: Image.Transpose.ROTATE_180,
            5: Image.Transpose.ROTATE_90,
            6: Image.Transpose.ROTATE_270}.get(raw.sizes.flip)
    with Image.open(io.BytesIO(previa.data)) as img:
        if giro is None or img.getexif().get(274, 1) != 1:
            temporario.write_bytes(previa.data)  # cópia sem recomprimir
        else:
            img.transpose(giro).save(temporario, "JPEG", quality=qualidade)


def converter(origem, destino, modo="rapido", qualidade=92):
    """Converte um arquivo. Devolve (origem, deu_certo, mensagem)."""
    temporario = destino.with_name(destino.name + ".parcial")
    try:
        import rawpy
        from PIL import Image

        with rawpy.imread(str(origem)) as raw:
            if modo == "rapido":
                _extrair_previa(raw, temporario, qualidade)
            else:
                rgb = raw.postprocess(use_camera_wb=True, half_size=(modo == "meio"), output_bps=8)
                Image.fromarray(rgb).save(temporario, "JPEG", quality=qualidade)
        temporario.replace(destino)  # só aparece o .jpg se terminou inteiro
        return origem, True, "ok"
    except Exception as erro:
        temporario.unlink(missing_ok=True)
        return origem, False, f"erro: {erro}"


# ============================================================
# Interface gráfica
# ============================================================

ICONE = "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"

MODOS = {
    "Rápido — extrai o JPEG embutido (instantâneo, resolução da prévia)": "rapido",
    "Meio — revela o RAW em metade da resolução": "meio",
    "Completo — revela o RAW em resolução total (mais lento)": "completo",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CR3 → JPG")
        self.icone = tk.PhotoImage(data=ICONE)
        self.iconphoto(True, self.icone)
        self.minsize(640, 560)

        self.fontes = []          # lista de Path (arquivos) ou uma pasta
        self.fila = queue.Queue()
        self.pool = None
        self.cancelar = threading.Event()
        self.rodando = False

        self._montar()
        self.after(100, self._processar_fila)

    # ---------- interface ----------
    def _montar(self):
        pad = {"padx": 10, "pady": 5}
        raiz = ttk.Frame(self)
        raiz.pack(fill="both", expand=True, padx=8, pady=8)

        # Origem
        f1 = ttk.LabelFrame(raiz, text="1. O que converter")
        f1.pack(fill="x", **pad)
        linha = ttk.Frame(f1)
        linha.pack(fill="x", padx=8, pady=6)
        ttk.Button(linha, text="Escolher pasta…", command=self._pasta).pack(side="left")
        ttk.Button(linha, text="Escolher arquivos…", command=self._arquivos).pack(side="left", padx=6)
        self.lbl_fonte = ttk.Label(f1, text="Nada selecionado", foreground="gray")
        self.lbl_fonte.pack(anchor="w", padx=8, pady=(0, 6))
        self.var_rec = tk.BooleanVar(value=False)
        ttk.Checkbutton(f1, text="Incluir subpastas (vale para pasta)", variable=self.var_rec).pack(anchor="w", padx=8, pady=(0, 6))

        # Saída
        f2 = ttk.LabelFrame(raiz, text="2. Onde salvar")
        f2.pack(fill="x", **pad)
        linha = ttk.Frame(f2)
        linha.pack(fill="x", padx=8, pady=6)
        self.var_saida = tk.StringVar()
        ttk.Entry(linha, textvariable=self.var_saida).pack(side="left", fill="x", expand=True)
        ttk.Button(linha, text="Escolher…", command=self._saida).pack(side="left", padx=(6, 0))
        ttk.Label(f2, text="Deixe vazio para salvar ao lado de cada original.", foreground="gray").pack(anchor="w", padx=8, pady=(0, 6))

        # Opções
        f3 = ttk.LabelFrame(raiz, text="3. Opções")
        f3.pack(fill="x", **pad)
        ttk.Label(f3, text="Modo:").grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.var_modo = tk.StringVar(value=list(MODOS)[0])
        ttk.Combobox(f3, textvariable=self.var_modo, values=list(MODOS), state="readonly", width=62).grid(
            row=0, column=1, columnspan=3, sticky="we", padx=8, pady=4)

        ttk.Label(f3, text="Qualidade do JPG:").grid(row=1, column=0, sticky="w", padx=8, pady=4)
        self.var_q = tk.IntVar(value=92)
        self.lbl_q = ttk.Label(f3, text="92", width=4)
        ttk.Scale(f3, from_=1, to=100, variable=self.var_q, command=self._atualiza_q).grid(
            row=1, column=1, sticky="we", padx=8, pady=4)
        self.lbl_q.grid(row=1, column=2, sticky="w")

        ttk.Label(f3, text="Processos em paralelo:").grid(row=2, column=0, sticky="w", padx=8, pady=4)
        self.var_proc = tk.IntVar(value=os.cpu_count() or 1)
        ttk.Spinbox(f3, from_=1, to=os.cpu_count() or 1, textvariable=self.var_proc, width=5).grid(
            row=2, column=1, sticky="w", padx=8, pady=4)

        self.var_sobre = tk.BooleanVar(value=False)
        ttk.Checkbutton(f3, text="Sobrescrever JPGs que já existem", variable=self.var_sobre).grid(
            row=3, column=0, columnspan=3, sticky="w", padx=8, pady=(4, 8))
        f3.columnconfigure(1, weight=1)

        # Ação + progresso
        f4 = ttk.Frame(raiz)
        f4.pack(fill="x", **pad)
        self.btn = ttk.Button(f4, text="Converter", command=self._iniciar)
        self.btn.pack(side="left")
        self.lbl_prog = ttk.Label(f4, text="")
        self.lbl_prog.pack(side="left", padx=10)

        self.barra = ttk.Progressbar(raiz, mode="determinate")
        self.barra.pack(fill="x", **pad)

        # Log
        f5 = ttk.Frame(raiz)
        f5.pack(fill="both", expand=True, **pad)
        self.log = tk.Text(f5, height=10, state="disabled", wrap="none")
        sb = ttk.Scrollbar(f5, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set)
        self.log.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    # ---------- escolhas ----------
    def _pasta(self):
        p = filedialog.askdirectory(title="Pasta com arquivos .CR3")
        if p:
            self.fontes = [Path(p)]
            self.lbl_fonte.config(text=f"Pasta: {p}", foreground="")

    def _arquivos(self):
        ps = filedialog.askopenfilenames(
            title="Arquivos .CR3", filetypes=[("Canon CR3", "*.cr3 *.CR3"), ("Todos", "*.*")])
        if ps:
            self.fontes = [Path(p) for p in ps]
            self.lbl_fonte.config(text=f"{len(ps)} arquivo(s) selecionado(s)", foreground="")

    def _saida(self):
        p = filedialog.askdirectory(title="Pasta de saída")
        if p:
            self.var_saida.set(p)

    def _atualiza_q(self, _=None):
        self.lbl_q.config(text=str(int(float(self.var_q.get()))))

    def _escrever(self, texto):
        self.log.config(state="normal")
        self.log.insert("end", texto + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    # ---------- conversão ----------
    def _iniciar(self):
        if self.rodando:  # botão virou "Cancelar"
            self.cancelar.set()
            if self.pool:
                self.pool.shutdown(wait=False, cancel_futures=True)
            self.btn.config(state="disabled", text="Cancelando…")
            return

        if not self.fontes:
            messagebox.showwarning("Falta algo", "Escolha uma pasta ou arquivos primeiro.")
            return

        # monta a lista de arquivos
        if len(self.fontes) == 1 and self.fontes[0].is_dir():
            arquivos = listar_cr3(self.fontes[0], self.var_rec.get())
        else:
            arquivos = [f for f in self.fontes if f.suffix.lower() == ".cr3"]
        if not arquivos:
            messagebox.showinfo("Nada a fazer", "Nenhum arquivo .CR3 encontrado.")
            return

        saida = Path(self.var_saida.get()) if self.var_saida.get().strip() else None
        if saida:
            saida.mkdir(parents=True, exist_ok=True)

        tarefas = []
        for f in arquivos:
            destino = (saida or f.parent) / (f.stem + ".jpg")
            if destino.exists() and not self.var_sobre.get():
                continue
            tarefas.append((f, destino))

        existentes = len(arquivos) - len(tarefas)
        self._escrever(f"{len(tarefas)} a converter ({existentes} já existiam)")
        if not tarefas:
            return

        modo = MODOS[self.var_modo.get()]
        qualidade = int(float(self.var_q.get()))
        procs = max(1, int(self.var_proc.get()))

        self.cancelar.clear()
        self.rodando = True
        self.btn.config(text="Cancelar")
        self.barra.config(maximum=len(tarefas), value=0)
        self.lbl_prog.config(text=f"0/{len(tarefas)}")

        threading.Thread(
            target=self._trabalhar, args=(tarefas, modo, qualidade, procs), daemon=True
        ).start()

    def _trabalhar(self, tarefas, modo, qualidade, procs):
        inicio = time.time()
        feitos = falhas = 0
        total = len(tarefas)
        self.pool = ProcessPoolExecutor(max_workers=procs)
        try:
            futuros = [self.pool.submit(converter, o, d, modo, qualidade) for o, d in tarefas]
            for i, fut in enumerate(as_completed(futuros), 1):
                if self.cancelar.is_set():
                    break
                try:
                    origem, ok, msg = fut.result()
                except CancelledError:
                    continue
                feitos += ok
                falhas += not ok
                self.fila.put(("prog", i, total, f"{origem.name}: {msg}"))
        finally:
            self.pool.shutdown(wait=False, cancel_futures=True)
        self.fila.put(("fim", feitos, falhas, time.time() - inicio, self.cancelar.is_set()))

    def _processar_fila(self):
        try:
            while True:
                item = self.fila.get_nowait()
                if item[0] == "prog":
                    _, i, total, msg = item
                    self.barra.config(value=i)
                    self.lbl_prog.config(text=f"{i}/{total}")
                    self._escrever(msg)
                else:
                    _, feitos, falhas, seg, cancelado = item
                    self._escrever(
                        ("\nCancelado" if cancelado else "\nConcluído")
                        + f" em {seg:.1f}s — {feitos} ok, {falhas} com erro."
                    )
                    self.rodando = False
                    self.btn.config(state="normal", text="Converter")
        except queue.Empty:
            pass
        self.after(100, self._processar_fila)


# ============================================================
# Terminal
# ============================================================
def linha_de_comando():
    ap = argparse.ArgumentParser(description="Converte .CR3 em .JPG")
    ap.add_argument("origens", nargs="+", type=Path, help="pasta(s) ou arquivo(s) .CR3")
    ap.add_argument("-o", "--saida", type=Path, help="pasta de saída")
    ap.add_argument("-m", "--modo", choices=["rapido", "meio", "completo"], default="rapido")
    ap.add_argument("-q", "--qualidade", type=int, default=92)
    ap.add_argument("-p", "--processos", type=int, default=os.cpu_count() or 1)
    ap.add_argument("-r", "--recursivo", action="store_true", help="inclui subpastas")
    ap.add_argument("-s", "--sobrescrever", action="store_true")
    a = ap.parse_args()

    arquivos = []
    for origem in a.origens:
        if origem.is_dir():
            arquivos += listar_cr3(origem, a.recursivo)
        elif origem.is_file() and origem.suffix.lower() == ".cr3":
            arquivos.append(origem)
    if not arquivos:
        sys.exit("Nenhum arquivo .CR3 encontrado.")
    if a.saida:
        a.saida.mkdir(parents=True, exist_ok=True)

    tarefas = [(f, (a.saida or f.parent) / (f.stem + ".jpg")) for f in arquivos]
    if not a.sobrescrever:
        tarefas = [(f, d) for f, d in tarefas if not d.exists()]
    print(f"{len(tarefas)} a converter ({len(arquivos) - len(tarefas)} já existiam)")

    falhas = 0
    with ProcessPoolExecutor(max_workers=max(1, a.processos)) as pool:
        futuros = [pool.submit(converter, f, d, a.modo, a.qualidade) for f, d in tarefas]
        for i, fut in enumerate(as_completed(futuros), 1):
            origem, ok, msg = fut.result()
            falhas += not ok
            print(f"[{i}/{len(tarefas)}] {origem.name}: {msg}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    multiprocessing.freeze_support()  # necessário no Windows
    if len(sys.argv) > 1:
        linha_de_comando()
    else:
        App().mainloop()
