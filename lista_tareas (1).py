# ============================================================
#  LISTA DE TAREAS — Tkinter + Lista Simple con Punteros
#  Ejecutar: python lista_tareas.py
#  Requiere: Python 3 (tkinter viene incluido)
# ============================================================

import tkinter as tk
from tkinter import messagebox
from datetime import datetime

# ─────────────────────────────────────────────────────────────
#  CLASE NODO
#  Cada nodo guarda: dato + puntero al siguiente nodo
# ─────────────────────────────────────────────────────────────
class Nodo:
    _contador = 0x1A00

    def __init__(self, dato):
        Nodo._contador += 0x10
        self.dato      = dato
        self.siguiente = None          # puntero *siguiente
        self.dir       = hex(Nodo._contador).upper().replace('X', 'x')
        self.hecho     = False

    def __repr__(self):
        sig = self.siguiente.dir if self.siguiente else "NULL"
        return f"Nodo({self.dato!r}, *sig={sig})"


# ─────────────────────────────────────────────────────────────
#  CLASE LISTA SIMPLE
#  Solo guarda el puntero cabeza (HEAD)
# ─────────────────────────────────────────────────────────────
class ListaSimple:
    def __init__(self):
        self.cabeza = None
        self.tam    = 0

    def agregar_final(self, dato):
        """Recorre hasta la cola y enlaza el nuevo nodo."""
        nuevo = Nodo(dato)
        if not self.cabeza:
            self.cabeza = nuevo
        else:
            actual = self.cabeza
            while actual.siguiente:
                actual = actual.siguiente
            actual.siguiente = nuevo
        self.tam += 1
        return nuevo

    def agregar_inicio(self, dato):
        """El nuevo nodo apunta al HEAD anterior y se convierte en HEAD."""
        nuevo = Nodo(dato)
        nuevo.siguiente = self.cabeza
        self.cabeza = nuevo
        self.tam += 1
        return nuevo

    def quitar_cabeza(self):
        """HEAD avanza al siguiente nodo."""
        if not self.cabeza:
            return None
        removido = self.cabeza
        self.cabeza = self.cabeza.siguiente
        self.tam -= 1
        return removido

    def quitar_cola(self):
        """Recorre hasta el penúltimo y desenlaza la cola."""
        if not self.cabeza:
            return None
        if not self.cabeza.siguiente:
            r = self.cabeza
            self.cabeza = None
            self.tam -= 1
            return r
        prev, actual = self.cabeza, self.cabeza.siguiente
        while actual.siguiente:
            prev, actual = actual, actual.siguiente
        prev.siguiente = None
        self.tam -= 1
        return actual

    def quitar_nodo(self, dir_nodo):
        """Elimina el nodo con la dirección indicada."""
        if not self.cabeza:
            return False
        if self.cabeza.dir == dir_nodo:
            self.cabeza = self.cabeza.siguiente
            self.tam -= 1
            return True
        prev, actual = self.cabeza, self.cabeza.siguiente
        while actual:
            if actual.dir == dir_nodo:
                prev.siguiente = actual.siguiente
                self.tam -= 1
                return True
            prev, actual = actual, actual.siguiente
        return False

    def toggle(self, dir_nodo):
        """Marca/desmarca un nodo como completado."""
        actual = self.cabeza
        while actual:
            if actual.dir == dir_nodo:
                actual.hecho = not actual.hecho
                return actual
            actual = actual.siguiente

    def como_lista(self):
        """Devuelve los nodos como lista de Python."""
        resultado, actual = [], self.cabeza
        while actual:
            resultado.append(actual)
            actual = actual.siguiente
        return resultado

    @property
    def cola(self):
        if not self.cabeza:
            return None
        a = self.cabeza
        while a.siguiente:
            a = a.siguiente
        return a

    def pendientes(self):
        return sum(1 for n in self.como_lista() if not n.hecho)


# ─────────────────────────────────────────────────────────────
#  INTERFAZ GRÁFICA — Tkinter
# ─────────────────────────────────────────────────────────────
class App(tk.Tk):
    # ── colores ──
    BG       = "#f0f4ff"
    BLANCO   = "#ffffff"
    AZUL     = "#6c8cff"
    AZUL_CLR = "#e8ecff"
    VERDE    = "#4cc88a"
    VERDE_CLR= "#e0f7ec"
    NARANJ   = "#ff8c6c"
    NARANJ_CLR="#fff0e8"
    ROJO     = "#ff6c6c"
    ROJO_CLR = "#ffe8e8"
    GRIS     = "#8a94b2"
    GRIS_CLR = "#f4f6ff"
    TEXTO    = "#3b4a6b"
    BORDE    = "#dde2f5"
    FILA_BG  = "#f8f9ff"

    FONT_TIT = ("Segoe UI", 20, "bold")
    FONT_SUB = ("Segoe UI", 10)
    FONT_BTN = ("Segoe UI", 10, "bold")
    FONT_LBL = ("Segoe UI", 9, "bold")
    FONT_SML = ("Segoe UI", 9)
    FONT_MON = ("Courier New", 9, "bold")
    FONT_NUM = ("Segoe UI", 22, "bold")

    def __init__(self):
        super().__init__()
        self.title("Lista de Tareas")
        self.geometry("960x700")
        self.minsize(800, 600)
        self.configure(bg=self.BG)
        self.resizable(True, True)

        self.lista = ListaSimple()
        self._build_ui()
        self._cargar_ejemplos()

    # ── construcción de la UI ─────────────────────────────────
    def _build_ui(self):
        # Título
        top = tk.Frame(self, bg=self.BG, pady=16)
        top.pack(fill="x", padx=24)

        tk.Label(top, text="📋 Lista de Tareas",
                 font=self.FONT_TIT, bg=self.BG, fg=self.TEXTO).pack(anchor="w")
        tk.Label(top, text="Lista simple con punteros — cada tarea es un nodo enlazado al siguiente",
                 font=self.FONT_SUB, bg=self.BG, fg=self.GRIS).pack(anchor="w")

        # Estadísticas
        self._build_stats()

        # Cuerpo principal (dos columnas)
        body = tk.Frame(self, bg=self.BG)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 8))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_panel_tareas(body)
        self._build_panel_punteros(body)

        # Log
        self._build_log()

    def _card(self, parent, row=0, col=0, padx=(0,0), pady=(0,0), sticky="nsew"):
        """Crea un frame con apariencia de tarjeta blanca."""
        outer = tk.Frame(parent, bg=self.BORDE, bd=0)
        outer.grid(row=row, column=col, padx=padx, pady=pady, sticky=sticky)
        inner = tk.Frame(outer, bg=self.BLANCO, padx=14, pady=14)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        return inner

    def _card_title(self, parent, texto, color=None):
        color = color or self.AZUL
        f = tk.Frame(parent, bg=self.BLANCO)
        f.pack(fill="x", pady=(0, 10))
        tk.Canvas(f, width=8, height=8, bg=self.BLANCO,
                  highlightthickness=0).pack(side="left", padx=(0,6))
        # dibujar círculo
        cv = tk.Canvas(f, width=10, height=10, bg=self.BLANCO, highlightthickness=0)
        cv.pack(side="left")
        cv.create_oval(1, 1, 9, 9, fill=color, outline=color)
        tk.Label(f, text=texto.upper(), font=("Segoe UI", 9, "bold"),
                 fg=color, bg=self.BLANCO).pack(side="left", padx=4)
        tk.Frame(parent, bg=self.BORDE, height=1).pack(fill="x", pady=(0,10))

    # ── estadísticas ─────────────────────────────────────────
    def _build_stats(self):
        f = tk.Frame(self, bg=self.BG)
        f.pack(fill="x", padx=24, pady=(0, 10))
        for i in range(3):
            f.columnconfigure(i, weight=1)

        datos = [
            ("s_total", "Total",       self.AZUL),
            ("s_pend",  "Pendientes",  self.NARANJ),
            ("s_done",  "Completadas", self.VERDE),
        ]
        for i, (attr, lbl, color) in enumerate(datos):
            card = tk.Frame(f, bg=self.BLANCO, relief="flat", bd=0,
                            highlightbackground=self.BORDE, highlightthickness=1)
            card.grid(row=0, column=i, padx=(0 if i==0 else 6, 0), sticky="ew", ipady=10)
            var = tk.StringVar(value="0")
            setattr(self, attr, var)
            tk.Label(card, textvariable=var, font=self.FONT_NUM,
                     fg=color, bg=self.BLANCO).pack()
            tk.Label(card, text=lbl, font=self.FONT_SML,
                     fg=self.GRIS, bg=self.BLANCO).pack()

    # ── panel izquierdo: control + lista ─────────────────────
    def _build_panel_tareas(self, parent):
        card = self._card(parent, row=0, col=0, padx=(0,6), pady=(0,8), sticky="nsew")
        self._card_title(card, "Mis Tareas")

        # Input
        inp_frame = tk.Frame(card, bg=self.BLANCO)
        inp_frame.pack(fill="x", pady=(0,8))

        self.inp = tk.Entry(inp_frame, font=("Segoe UI", 11),
                            bg=self.FILA_BG, fg=self.TEXTO,
                            relief="flat", bd=0,
                            highlightbackground=self.BORDE,
                            highlightthickness=1,
                            insertbackground=self.AZUL)
        self.inp.pack(fill="x", ipady=7, padx=1)
        self.inp.insert(0, "Escribe una tarea...")
        self.inp.config(fg=self.GRIS)
        self.inp.bind("<FocusIn>",  self._inp_focus_in)
        self.inp.bind("<FocusOut>", self._inp_focus_out)
        self.inp.bind("<Return>",   lambda e: self.op_agregar())

        # Botones
        btn_grid = tk.Frame(card, bg=self.BLANCO)
        btn_grid.pack(fill="x", pady=(0,10))
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        btns = [
            ("＋  Agregar al final",  self.op_agregar,       self.AZUL,       self.BLANCO,     0, 0),
            ("⬆  Agregar al inicio", self.op_agregar_inicio, self.AZUL_CLR,   self.AZUL,       0, 1),
            ("✕  Quitar primera",    self.op_elim_cabeza,    self.NARANJ_CLR, self.NARANJ,     1, 0),
            ("✕  Quitar última",     self.op_elim_cola,      self.ROJO_CLR,   self.ROJO,       1, 1),
        ]
        for txt, cmd, bg, fg, r, c in btns:
            b = tk.Button(btn_grid, text=txt, command=cmd,
                          font=self.FONT_BTN, bg=bg, fg=fg,
                          activebackground=bg, activeforeground=fg,
                          relief="flat", bd=0, cursor="hand2", pady=8)
            b.grid(row=r, column=c, padx=(0,6) if c==0 else 0, pady=(0,6), sticky="ew")

        b_limpiar = tk.Button(card, text="🗑   Limpiar todo", command=self.op_limpiar,
                              font=self.FONT_SML, bg=self.GRIS_CLR, fg=self.GRIS,
                              activebackground=self.GRIS_CLR, relief="flat", bd=0,
                              cursor="hand2", pady=6)
        b_limpiar.pack(fill="x", pady=(0,10))

        # Lista de tareas (canvas con scrollbar)
        self._card_title(card, "Recorrido de la lista", self.VERDE)

        list_frame = tk.Frame(card, bg=self.BLANCO)
        list_frame.pack(fill="both", expand=True)

        self.task_canvas = tk.Canvas(list_frame, bg=self.BLANCO,
                                     highlightthickness=0, bd=0)
        sb = tk.Scrollbar(list_frame, orient="vertical",
                          command=self.task_canvas.yview)
        self.task_canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.task_canvas.pack(side="left", fill="both", expand=True)

        self.task_inner = tk.Frame(self.task_canvas, bg=self.BLANCO)
        self._task_win = self.task_canvas.create_window(
            (0, 0), window=self.task_inner, anchor="nw")
        self.task_inner.bind("<Configure>", self._on_task_configure)
        self.task_canvas.bind("<Configure>", self._on_canvas_configure)
        self.task_canvas.bind("<MouseWheel>", self._on_mousewheel)

    def _on_task_configure(self, e):
        self.task_canvas.configure(scrollregion=self.task_canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        self.task_canvas.itemconfig(self._task_win, width=e.width)

    def _on_mousewheel(self, e):
        self.task_canvas.yview_scroll(int(-1*(e.delta/120)), "units")

    def _inp_focus_in(self, e):
        if self.inp.get() == "Escribe una tarea...":
            self.inp.delete(0, "end")
            self.inp.config(fg=self.TEXTO)

    def _inp_focus_out(self, e):
        if not self.inp.get():
            self.inp.insert(0, "Escribe una tarea...")
            self.inp.config(fg=self.GRIS)

    # ── panel derecho: nodos / punteros ──────────────────────
    def _build_panel_punteros(self, parent):
        card = self._card(parent, row=0, col=1, padx=(0,0), pady=(0,8), sticky="nsew")
        self._card_title(card, "Nodos en Memoria", self.VERDE)

        # Info HEAD / TAIL
        info_bg = tk.Frame(card, bg=self.GRIS_CLR,
                           highlightbackground=self.BORDE, highlightthickness=1)
        info_bg.pack(fill="x", pady=(0,10), ipady=6, ipadx=10)
        self.ptr_lbl = tk.Label(info_bg, text="HEAD → NULL  |  TAIL → NULL",
                                font=self.FONT_MON, bg=self.GRIS_CLR, fg=self.GRIS)
        self.ptr_lbl.pack()

        # Canvas con scrollbar
        mem_frame = tk.Frame(card, bg=self.BLANCO)
        mem_frame.pack(fill="both", expand=True)

        self.mem_canvas = tk.Canvas(mem_frame, bg=self.BLANCO,
                                    highlightthickness=0, bd=0)
        msb = tk.Scrollbar(mem_frame, orient="vertical",
                           command=self.mem_canvas.yview)
        self.mem_canvas.configure(yscrollcommand=msb.set)
        msb.pack(side="right", fill="y")
        self.mem_canvas.pack(side="left", fill="both", expand=True)

        self.mem_inner = tk.Frame(self.mem_canvas, bg=self.BLANCO)
        self._mem_win = self.mem_canvas.create_window(
            (0, 0), window=self.mem_inner, anchor="nw")
        self.mem_inner.bind("<Configure>",
            lambda e: self.mem_canvas.configure(
                scrollregion=self.mem_canvas.bbox("all")))
        self.mem_canvas.bind("<Configure>",
            lambda e: self.mem_canvas.itemconfig(self._mem_win, width=e.width))
        self.mem_canvas.bind("<MouseWheel>",
            lambda e: self.mem_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    # ── log de actividad ─────────────────────────────────────
    def _build_log(self):
        outer = tk.Frame(self, bg=self.BLANCO,
                         highlightbackground=self.BORDE, highlightthickness=1)
        outer.pack(fill="x", padx=24, pady=(0,16), ipady=4)

        self._card_title(outer, "Actividad reciente", self.NARANJ)

        log_frame = tk.Frame(outer, bg=self.BLANCO)
        log_frame.pack(fill="x", padx=4)

        self.log_box = tk.Text(log_frame, height=4, state="disabled",
                               bg=self.BLANCO, fg=self.GRIS,
                               font=("Segoe UI", 9), relief="flat",
                               wrap="word", cursor="arrow", bd=0)
        self.log_box.pack(fill="x")

        # Etiquetas de color
        self.log_box.tag_config("info",  foreground=self.AZUL)
        self.log_box.tag_config("ok",    foreground=self.VERDE)
        self.log_box.tag_config("warn",  foreground=self.NARANJ)
        self.log_box.tag_config("error", foreground=self.ROJO)
        self.log_box.tag_config("hora",  foreground=self.GRIS)

    # ── render ───────────────────────────────────────────────
    def render(self):
        nodos = self.lista.como_lista()
        pend  = self.lista.pendientes()
        done  = self.lista.tam - pend

        self.s_total.set(str(self.lista.tam))
        self.s_pend.set(str(pend))
        self.s_done.set(str(done))

        # punteros HEAD / TAIL
        h = self.lista.cabeza.dir if self.lista.cabeza else "NULL"
        t = self.lista.cola.dir   if self.lista.cola   else "NULL"
        self.ptr_lbl.config(text=f"HEAD → {h}   |   TAIL → {t}")

        # Limpiar paneles
        for w in self.task_inner.winfo_children():
            w.destroy()
        for w in self.mem_inner.winfo_children():
            w.destroy()

        if not nodos:
            tk.Label(self.task_inner, text="📭  Todavía no hay tareas.\n¡Agrega la primera!",
                     font=self.FONT_SML, fg=self.GRIS, bg=self.BLANCO,
                     justify="center").pack(pady=30)
            tk.Label(self.mem_inner, text="🔗  Sin nodos en memoria",
                     font=self.FONT_SML, fg=self.GRIS, bg=self.BLANCO).pack(pady=30)
            return

        # Filas de tareas
        for i, nodo in enumerate(nodos):
            self._build_task_row(i, nodo)

        # Tarjetas de nodos (memoria)
        for i, nodo in enumerate(nodos):
            es_cab  = i == 0
            es_cola = i == len(nodos) - 1
            self._build_mem_card(nodo, es_cab, es_cola)

    def _build_task_row(self, idx, nodo):
        bg     = self.VERDE_CLR if nodo.hecho else self.FILA_BG
        borde  = "#b8f0d0"      if nodo.hecho else self.BORDE
        fg_txt = self.VERDE     if nodo.hecho else self.TEXTO

        row = tk.Frame(self.task_inner, bg=borde, pady=1)
        row.pack(fill="x", pady=3, padx=2)

        inner = tk.Frame(row, bg=bg, padx=10, pady=8)
        inner.pack(fill="x", padx=1, pady=1)

        # Número
        tk.Label(inner, text=f"{idx+1}", width=3,
                 font=("Segoe UI", 9, "bold"),
                 fg=self.GRIS, bg=bg).pack(side="left")

        # Texto tachado si hecho
        txt = nodo.dato
        tk.Label(inner, text=txt, font=("Segoe UI", 10, "bold"),
                 fg=fg_txt, bg=bg,
                 anchor="w").pack(side="left", fill="x", expand=True)

        # Botones
        btn_frame = tk.Frame(inner, bg=bg)
        btn_frame.pack(side="right")

        ok_bg = self.VERDE_CLR
        lbl_ok = "↩" if nodo.hecho else "✓"
        tk.Button(btn_frame, text=lbl_ok, font=self.FONT_BTN,
                  bg=ok_bg, fg=self.VERDE, relief="flat", bd=0,
                  cursor="hand2", width=3, pady=2,
                  command=lambda d=nodo.dir: self._toggle(d)).pack(side="left", padx=2)

        tk.Button(btn_frame, text="✕", font=self.FONT_BTN,
                  bg=self.ROJO_CLR, fg=self.ROJO, relief="flat", bd=0,
                  cursor="hand2", width=3, pady=2,
                  command=lambda d=nodo.dir: self._del_nodo(d)).pack(side="left")

    def _build_mem_card(self, nodo, es_cab, es_cola):
        if nodo.hecho:
            borde = "#d0f0e0"
        elif es_cab:
            borde = self.AZUL
        elif es_cola:
            borde = self.VERDE
        else:
            borde = self.BORDE

        card = tk.Frame(self.mem_inner, bg=borde, pady=1)
        card.pack(fill="x", pady=4, padx=2)

        inner = tk.Frame(card, bg=self.BLANCO, padx=10, pady=8)
        inner.pack(fill="x", padx=1, pady=1)

        # Cabecera: dirección + badge
        hdr = tk.Frame(inner, bg=self.GRIS_CLR, padx=8, pady=4)
        hdr.pack(fill="x", pady=(0,8))
        tk.Label(hdr, text=nodo.dir, font=self.FONT_MON,
                 fg=self.AZUL, bg=self.GRIS_CLR).pack(side="left")

        if es_cab:
            tk.Label(hdr, text=" HEAD ", font=("Segoe UI",8,"bold"),
                     fg=self.AZUL, bg=self.AZUL_CLR, padx=4).pack(side="right")
        elif es_cola:
            tk.Label(hdr, text=" TAIL ", font=("Segoe UI",8,"bold"),
                     fg=self.VERDE, bg=self.VERDE_CLR, padx=4).pack(side="right")

        # Campos dato / *siguiente
        campos = tk.Frame(inner, bg=self.BLANCO)
        campos.pack(fill="x")
        campos.columnconfigure(0, weight=1)
        campos.columnconfigure(1, weight=1)

        sig = nodo.siguiente.dir if nodo.siguiente else "NULL"
        sig_color = self.VERDE if nodo.siguiente else self.NARANJ

        for c, (label, val, color) in enumerate([
            ("dato", nodo.dato, self.TEXTO),
            ("*siguiente", sig, sig_color)
        ]):
            f = tk.Frame(campos, bg=self.BLANCO)
            f.grid(row=0, column=c, padx=(0,8), sticky="w")
            tk.Label(f, text=label.upper(), font=("Segoe UI",8,"bold"),
                     fg=self.GRIS, bg=self.BLANCO).pack(anchor="w")
            tk.Label(f, text=val, font=self.FONT_MON,
                     fg=color, bg=self.BLANCO,
                     wraplength=160, justify="left").pack(anchor="w")

    # ── log ──────────────────────────────────────────────────
    def log(self, msg, tipo="info"):
        hora = datetime.now().strftime("%H:%M:%S")
        self.log_box.config(state="normal")
        self.log_box.insert("1.0", "\n")
        self.log_box.insert("1.0", f"  {msg}", tipo)
        self.log_box.insert("1.0", f"[{hora}] ", "hora")
        # Límite de líneas
        lines = int(self.log_box.index("end-1c").split(".")[0])
        if lines > 30:
            self.log_box.delete("20.0", "end")
        self.log_box.config(state="disabled")

    # ── operaciones ──────────────────────────────────────────
    def _get_input(self):
        val = self.inp.get().strip()
        if val == "Escribe una tarea...":
            return ""
        return val

    def op_agregar(self):
        val = self._get_input()
        if not val:
            messagebox.showwarning("Aviso", "Escribe una tarea primero.")
            return
        n = self.lista.agregar_final(val)
        self.log(f"✚ Agregada al final: {val}", "info")
        self.inp.delete(0, "end")
        self.inp.insert(0, "Escribe una tarea...")
        self.inp.config(fg=self.GRIS)
        self.render()

    def op_agregar_inicio(self):
        val = self._get_input()
        if not val:
            messagebox.showwarning("Aviso", "Escribe una tarea primero.")
            return
        self.lista.agregar_inicio(val)
        self.log(f"⬆ Agregada al inicio: {val}", "info")
        self.inp.delete(0, "end")
        self.inp.insert(0, "Escribe una tarea...")
        self.inp.config(fg=self.GRIS)
        self.render()

    def op_elim_cabeza(self):
        r = self.lista.quitar_cabeza()
        if not r:
            messagebox.showinfo("Aviso", "La lista está vacía.")
            return
        self.log(f"🗑 Se quitó la primera: {r.dato}", "warn")
        self.render()

    def op_elim_cola(self):
        r = self.lista.quitar_cola()
        if not r:
            messagebox.showinfo("Aviso", "La lista está vacía.")
            return
        self.log(f"🗑 Se quitó la última: {r.dato}", "warn")
        self.render()

    def _toggle(self, dir_nodo):
        n = self.lista.toggle(dir_nodo)
        if n:
            estado = "Completada ✅" if n.hecho else "Reabierta ↩"
            self.log(f"{estado}: {n.dato}", "ok")
        self.render()

    def _del_nodo(self, dir_nodo):
        nodos = self.lista.como_lista()
        n = next((x for x in nodos if x.dir == dir_nodo), None)
        if not n:
            return
        self.lista.quitar_nodo(dir_nodo)
        self.log(f"🗑 Eliminada: {n.dato}", "warn")
        self.render()

    def op_limpiar(self):
        if not self.lista.cabeza:
            return
        if messagebox.askyesno("Confirmar", "¿Limpiar toda la lista?"):
            self.lista.cabeza = None
            self.lista.tam    = 0
            self.log("🗑 Lista limpiada — HEAD = NULL", "error")
            self.render()

    # ── datos de ejemplo ─────────────────────────────────────
    def _cargar_ejemplos(self):
        for t in [
            "Leer la guía del taller",
            "Crear la clase Nodo en Python",
            "Crear la clase ListaSimple",
            "Agregar método insertar_final",
            "Probar la interfaz Tkinter",
        ]:
            self.lista.agregar_final(t)
        self.log("✨ Lista iniciada con tareas de ejemplo", "info")
        self.render()


# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
