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

from email import header
import tkinter as tk
from tkinter import ttk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class ExecutiveDashboardWindow:
    def __init__(self, parent, df, pais):
        self.parent = parent
        self.df = df.copy()
        self.pais = pais

        self.window = tk.Toplevel(parent)
        self.window.title(f"Executive Dashboard – {pais}")
        self.window.geometry("1200x800")

        self._prepare_data()
        self._build_ui()

    # --------------------------------------------------
    # DATA PREPARATION
    # --------------------------------------------------
    def _prepare_data(self):
                # ===============================
        # Definición estándar de columnas
        # ===============================
        DATE_COL = "dia"
        COUNTRY_COL = "pais"
        MERCHANT_COL = "usuario_id"
        TPV_COL = "tpv"
        COMMISSION_COL = "total_commision"
        COUNT_COL = "tpv_count"

        # ===============================
        # Validación mínima del archivo
        # ===============================
        required = {
            DATE_COL,
            COUNTRY_COL,
            MERCHANT_COL,
            TPV_COL,
            COMMISSION_COL
        }

        missing = required - set(self.df.columns)
        if missing:
            raise Exception(
                f"Faltan columnas obligatorias en el archivo:\n{', '.join(missing)}"
            )

        # ===============================
        # Normalización de fechas
        # ===============================
        self.df[DATE_COL] = pd.to_datetime(self.df[DATE_COL])

        # Guardamos referencias para usar en toda la clase
        self.DATE_COL = DATE_COL
        self.COUNTRY_COL = COUNTRY_COL
        self.MERCHANT_COL = MERCHANT_COL
        self.TPV_COL = TPV_COL
        self.COMMISSION_COL = COMMISSION_COL
        self.COUNT_COL = COUNT_COL

        # ===============================
        # Dataset base (sin filtros aún)
        # ===============================
        self.filtered_df = self.df.copy()

        # ===============================
        # Agregación diaria inicial
        # ===============================
        self.daily = (
            self.filtered_df
            .groupby(self.DATE_COL)
            .agg(
                tpv=(self.TPV_COL, "sum"),
                commission=(self.COMMISSION_COL, "sum"),
                tx_count=(self.COUNT_COL, "sum")
            )
            .reset_index()
        )

        # ===============================
        # Top merchants inicial
        # ===============================
        self.top_merchants = (
            self.filtered_df
            .groupby(self.MERCHANT_COL)[self.TPV_COL]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

    # --------------------------------------------------
    # UI
    # --------------------------------------------------
    def _build_ui(self):
        header = tk.Label(
        self.window,
        text=f"📊 Executive Analytics – {self.pais}",
        font=("Segoe UI", 20, "bold")
    )
        header.pack(pady=10)

        # ===============================
        # Filtro por país (AQUÍ estaba el problema)
        # ===============================
        filter_frame = tk.Frame(self.window)
        filter_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(
            filter_frame,
            text="País:",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        self.country_var = tk.StringVar(value="ALL")
        countries = sorted(self.df[self.COUNTRY_COL].dropna().unique())

        country_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.country_var,
            values=["ALL"] + list(countries),
            state="readonly",
            width=10
        )
        country_combo.pack(side="left", padx=10)
        country_combo.bind("<<ComboboxSelected>>", self._apply_filters)

        # ===============================
        # KPIs
        # ===============================
        cards = tk.Frame(self.window)
        cards.pack(fill="x", padx=20)

        self.total_tpv_label = self._metric_card(
            cards, "Total TPV",
            f"{self.filtered_df[self.TPV_COL].sum():,.2f}"
        )

        self.total_commission_label = self._metric_card(
            cards, "Total Comisión",
            f"{self.filtered_df[self.COMMISSION_COL].sum():,.2f}"
        )

        self.days_label = self._metric_card(
            cards, "Días analizados",
            str(self.filtered_df[self.DATE_COL].nunique())
        )

        self.merchants_label = self._metric_card(
            cards, "Merchants",
            str(self.filtered_df[self.MERCHANT_COL].nunique())
        )

        # ===============================
        # Contenedor de gráficos
        # ===============================
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_tpv_daily = tk.Frame(self.notebook)
        self.tab_tpv_top = tk.Frame(self.notebook)
        self.tab_comm_daily = tk.Frame(self.notebook)
        self.tab_comm_top = tk.Frame(self.notebook)

        self.notebook.add(self.tab_tpv_daily, text="📈 TPV por Día")
        self.notebook.add(self.tab_tpv_top, text="🏆 Top 10 TPV")
        self.notebook.add(self.tab_comm_daily, text="💰 Comisión por Día")
        self.notebook.add(self.tab_comm_top, text="🏆 Top 10 Comisión")

# Dibujar gráficos iniciales
        self._draw_charts()


    def _apply_filters(self, event=None):
        df = self.df.copy()

        if self.country_var.get() != "ALL":
            df = df[df[self.COUNTRY_COL] == self.country_var.get()]

        self.filtered_df = df
        self._recalculate()

    def _recalculate(self):
        # KPIs
        self.total_tpv_label.config(
            text=f"{self.filtered_df[self.TPV_COL].sum():,.2f}"
        )
        self.total_commission_label.config(
            text=f"{self.filtered_df[self.COMMISSION_COL].sum():,.2f}"
        )
        self.days_label.config(
            text=str(self.filtered_df[self.DATE_COL].nunique())
        )
        self.merchants_label.config(
            text=str(self.filtered_df[self.MERCHANT_COL].nunique())
        )

        # Recalcular data
        self.daily = (
            self.filtered_df
            .groupby(self.DATE_COL)[self.TPV_COL]
            .sum()
            .reset_index(name="tpv")
        )

        self.top_merchants = (
            self.filtered_df
            .groupby(self.MERCHANT_COL)[self.TPV_COL]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        # Redibujar gráficos
        self._draw_charts()

    def _draw_charts(self):
        # Limpiar todas las pestañas
        for tab in [
            self.tab_tpv_daily,
            self.tab_tpv_top,
            self.tab_comm_daily,
            self.tab_comm_top
        ]:
            for widget in tab.winfo_children():
                widget.destroy()

        # Dibujar cada gráfico en su pestaña
        self._tpv_daily_chart(self.tab_tpv_daily)
        self._tpv_top_chart(self.tab_tpv_top)
        self._commission_daily_chart(self.tab_comm_daily)
        self._commission_top_chart(self.tab_comm_top)

    def _tpv_daily_chart(self, parent):
        fig, ax = plt.subplots(figsize=(max(12, len(self.daily) * 0.4), 4))

        ax.plot(self.daily[self.DATE_COL], self.daily["tpv"])
        ax.set_title("TPV por Día")
        ax.set_xlabel("Fecha")
        ax.set_ylabel("TPV")

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _commission_daily_chart(self, parent):
        daily_comm = (
            self.filtered_df
            .groupby(self.DATE_COL)[self.COMMISSION_COL]
            .sum()
            .reset_index()
        )

        fig, ax = plt.subplots(figsize=(max(12, len(daily_comm) * 0.4), 4))
        ax.plot(daily_comm[self.DATE_COL], daily_comm[self.COMMISSION_COL])
        ax.set_title("Total Comisión por Día")
        ax.set_xlabel("Fecha")
        ax.set_ylabel("Comisión")

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)    


    def _commission_top_chart(self, parent):
        # ===============================
        # Agregación por merchant
        # ===============================
        merchant_comm = (
            self.filtered_df
            .groupby(self.MERCHANT_COL)[self.COMMISSION_COL]
            .sum()
            .sort_values(ascending=False)
        )

        # Eliminar ceros absolutos
        merchant_comm = merchant_comm[merchant_comm != 0]

        if merchant_comm.empty:
            tk.Label(parent, text="No hay datos de comisión para mostrar").pack()
            return

        # ===============================
        # Top 10 + Otros
        # ===============================
        top10 = merchant_comm.head(10)
        others_value = merchant_comm.iloc[10:].sum()

        plot_labels = list(top10.index.astype(str))
        plot_values = list(top10.values)

        if others_value != 0:
            plot_labels.append("Otros merchants")
            plot_values.append(others_value)

        # ===============================
        # Gráfico
        # ===============================
        fig, ax = plt.subplots(figsize=(10, 6))

        ax.barh(plot_labels, plot_values)

        ax.set_title("Top 10 Merchants por Comisión + Otros")
        ax.set_xlabel("Comisión")
        ax.invert_yaxis()

        # Formato numérico legible
        ax.ticklabel_format(style="plain", axis="x")

        # Línea cero (MUY importante para negativos)
        ax.axvline(0, color="black", linewidth=0.8)

        # Etiquetas de valor
        for i, v in enumerate(plot_values):
            align = "left" if v >= 0 else "right"
            ax.text(v, i, f"{v:,.0f}", va="center", ha=align, fontsize=9)

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    
    def _tpv_top_chart(self, parent):
        # ===============================
        # Agregación por merchant
        # ===============================
        merchant_tpv = (
            self.filtered_df
            .groupby(self.MERCHANT_COL)[self.TPV_COL]
            .sum()
            .sort_values(ascending=False)
        )

        if merchant_tpv.empty:
            tk.Label(parent, text="No hay datos para mostrar").pack()
            return

        # ===============================
        # Top 10 + Otros
        # ===============================
        top10 = merchant_tpv.head(10)
        others_value = merchant_tpv.iloc[10:].sum()

        plot_labels = list(top10.index.astype(str))
        plot_values = list(top10.values)

        if others_value > 0:
            plot_labels.append("Otros merchants")
            plot_values.append(others_value)

        # ===============================
        # Gráfico
        # ===============================
        fig, ax = plt.subplots(figsize=(10, 6))

        ax.barh(plot_labels, plot_values)

        ax.set_title("Top 10 Merchants por TPV + Otros")
        ax.set_xlabel("TPV")
        ax.invert_yaxis()

        # Formato legible de eje X
        ax.ticklabel_format(style="plain", axis="x")

        # Etiquetas de valor al final de cada barra
        for i, v in enumerate(plot_values):
            ax.text(v, i, f"{v:,.0f}", va="center", ha="left", fontsize=9)

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    # --------------------------------------------------
    # COMPONENTS
    # --------------------------------------------------
    def _metric_card(self, parent, title, value):
        frame = tk.Frame(parent, bd=1, relief="solid", padx=20, pady=10)
        frame.pack(side="left", padx=10)

        tk.Label(frame, text=title, font=("Segoe UI", 10)).pack()
        value_label = tk.Label(frame, text=value, font=("Segoe UI", 16, "bold"))
        value_label.pack()

        return value_label

    def _daily_chart(self, parent):
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(self.daily[self.DATE_COL], self.daily["tpv"])
        ax.set_title("TPV por Día")
        ax.set_xlabel("Fecha")
        ax.set_ylabel("Monto")

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="left", fill="both", expand=True)

    def _top_merchants_chart(self, parent):
        fig, ax = plt.subplots(figsize=(6, 4))

        ax.barh(
            self.top_merchants[self.MERCHANT_COL],
            self.top_merchants[self.TPV_COL]
        )

        ax.set_title("Top 10 Merchants por TPV")
        ax.set_xlabel("TPV")
        ax.invert_yaxis()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(side="right", fill="both", expand=True)

