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
from tkinter import filedialog, messagebox
import pandas as pd
from .executive_dashboard import ExecutiveDashboardWindow
from .gestion_relaciones import RelacionesWindow

class ExecutiveLoaderWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Executive Analytics – Cargar Datos")
        self.window.geometry("420x260")
        self.window.resizable(False, False)

        self._build_ui()

    def _build_ui(self):
        tk.Label(
            self.window,
            text="📊 Executive Analytics",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(25, 5))

        tk.Label(
            self.window,
            text="Seleccione el archivo que desea analizar",
            font=("Segoe UI", 10)
        ).pack(pady=(0, 20))

        tk.Button(
            self.window,
            text="📂 Cargar archivo (CSV / Excel)",
            command=self._load_file,
            height=2,
            width=35
        ).pack(pady=10)

        tk.Label(
            self.window,
            text="Columnas mínimas requeridas:\n"
                 "• payment_approval_date\n"
                 "• sales\n"
                 "• merchant_id",
            font=("Segoe UI", 9),
            fg="gray"
        ).pack(pady=10)

    def _load_file(self):
        path = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[
                ("Archivos soportados", "*.csv *.xlsx *.xls"),
                ("CSV", "*.csv"),
                ("Excel", "*.xlsx *.xls")
            ]
        )

        if not path:
            return

        try:
            if path.lower().endswith(".csv"):
                df = pd.read_csv(path)
            else:
                df = pd.read_excel(path)

            self._validate_columns(df)

            self.window.destroy()
            ExecutiveDashboardWindow(
                self.parent,
                df,
                pais="ALL"
            )

        except Exception as e:
            messagebox.showerror(
                "Error al cargar archivo",
                str(e)
            )

    def _validate_columns(self, df):
        required = {
                        "dia",
                        "pais",
                        "usuario_id",
                        "tpv",
                        "total_commision"
                    }
        missing = required - set(df.columns)

        if missing:
            raise Exception(
                "El archivo no es válido.\n\n"
                "Faltan las siguientes columnas:\n"
                + "\n".join(missing)
            )