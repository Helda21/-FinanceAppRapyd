################################################################################
# AUTHOR / AUTOR: Helio David Espinosa Contreras
# LinkedIn: https://www.linkedin.com/in/hdecontable/
# GitHub: https://github.com/Helda21
#
# 🔷 ENGLISH 🔷
# This project was created by Helio David Espinosa Contreras.
# Visit the links above for more information about the developer.
#
# 🔷 ESPAÑOL 🔷
# Este proyecto fue creado por Helio David Espinosa Contreras.
# Visite los enlaces anteriores para más información sobre el desarrollador.
#
# 🔷 עברית - HEBREW 🔷
# פרויקט זה נוצר על ידי Helio David Espinosa Contreras.
# בקרו בקישורים לעיל למידע נוסף על המפתח.
################################################################################

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd


class ExecutiveLoaderWindowtsp:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("📊 Conciliación TSP")
        self.window.geometry("1200x700")

        # DataFrames
        self.df_bbdd = None
        self.df_dpb = None
        self.df_conciliacion = None

        self._build_ui()

    # =====================================================
    # UI PRINCIPAL
    # =====================================================
    def _build_ui(self):
        notebook = ttk.Notebook(self.window)
        notebook.pack(fill="both", expand=True)

        self.tab_bbdd = ttk.Frame(notebook)
        self.tab_dpb = ttk.Frame(notebook)

        notebook.add(self.tab_bbdd, text="📄 BBDD (Detalle)")
        notebook.add(self.tab_dpb, text="🔄 Conciliación DPB")

        self._build_tab_bbdd()
        self._build_tab_dpb()

    # =====================================================
    # TAB 1: BBDD
    # =====================================================
    def _build_tab_bbdd(self):
        top = ttk.Frame(self.tab_bbdd)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Button(
            top,
            text="📂 Cargar archivo BBDD",
            command=self._cargar_bbdd
        ).pack(side="left")

        self.tree_bbdd = self._crear_treeview(self.tab_bbdd)

    def _cargar_bbdd(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo BBDD",
            filetypes=[("Excel / CSV", "*.xlsx *.xls *.csv")]
        )

        if not ruta:
            return

        try:
            self.df_bbdd = self._leer_archivo(ruta)
            self._mostrar_df(self.tree_bbdd, self.df_bbdd)
            messagebox.showinfo("OK", "BBDD cargada correctamente")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # =====================================================
    # TAB 2: DPB
    # =====================================================
    def _build_tab_dpb(self):
        top = ttk.Frame(self.tab_dpb)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Button(
            top,
            text="📂 Cargar archivo DPB",
            command=self._cargar_dpb
        ).pack(side="left")

        ttk.Button(
            top,
            text="⚙️ Ejecutar conciliación",
            command=self._conciliar_dpb
        ).pack(side="left", padx=10)

        self.tree_dpb = self._crear_treeview(self.tab_dpb)

    def _cargar_dpb(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar archivo DPB",
            filetypes=[("Excel / CSV", "*.xlsx *.xls *.csv")]
        )

        if not ruta:
            return

        try:
            self.df_dpb = self._leer_archivo(ruta)
            messagebox.showinfo("OK", "Archivo DPB cargado correctamente")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # =====================================================
    # CONCILIACIÓN DPB
    # =====================================================
    def _conciliar_dpb(self):
        if self.df_bbdd is None or self.df_dpb is None:
            messagebox.showwarning(
                "Faltan archivos",
                "Debes cargar BBDD y DPB primero"
            )
            return

        try:
            # ---------- BBDD solo DPB ----------
            df = self.df_bbdd.copy()
            df["tipo"] = df["externalid"].astype(str).str.strip().str[:3]
            df_dpb_bbdd = df[df["tipo"] == "DPB"].copy()

            df_dpb_bbdd["group_calc"] = df_dpb_bbdd["group_calc"].astype(str).str.strip()
            df_dpb_bbdd["importe_total"] = pd.to_numeric(
                df_dpb_bbdd["importe_total"], errors="coerce"
            )

            pivot_bbdd = (
                df_dpb_bbdd
                .groupby("group_calc", as_index=False)
                .agg({"importe_total": "sum"})
            )

            # ---------- DPB cierre ----------
            self.df_dpb["Grupo_de_calculo"] = (
                self.df_dpb["Grupo_de_calculo"].astype(str).str.strip()
            )
            self.df_dpb["Importe"] = pd.to_numeric(
                self.df_dpb["Importe"], errors="coerce"
            )

            pivot_dpb = (
                self.df_dpb
                .groupby("Grupo_de_calculo", as_index=False)
                .agg({"Importe": "sum"})
            )

            # ---------- MERGE OUTER ----------
            self.df_conciliacion = pivot_dpb.merge(
                pivot_bbdd,
                left_on="Grupo_de_calculo",
                right_on="group_calc",
                how="outer",
                indicator=True
            )

            self.df_conciliacion["diferencia"] = (
                self.df_conciliacion["Importe"]
                - self.df_conciliacion["importe_total"]
            )

            self._mostrar_df(self.tree_dpb, self.df_conciliacion)

        except Exception as e:
            messagebox.showerror("Error en conciliación", str(e))

    # =====================================================
    # UTILIDADES
    # =====================================================
    def _leer_archivo(self, ruta):
        if ruta.lower().endswith(".csv"):
            return pd.read_csv(ruta, dtype=str)
        elif ruta.lower().endswith(".xls"):
            return pd.read_excel(ruta, dtype=str, engine="xlrd")
        else:
            return pd.read_excel(ruta, dtype=str)

    def _crear_treeview(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(frame, show="headings")
        tree.pack(fill="both", expand=True)

        scroll_y = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scroll_y.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scroll_y.set)

        return tree

    def _mostrar_df(self, tree, df):
        tree.delete(*tree.get_children())
        tree["columns"] = list(df.columns)

        for col in df.columns:
            tree.heading(col, text=col)
            tree.column(col, width=140, anchor="center")

        for _, row in df.iterrows():
            tree.insert("", "end", values=list(row))