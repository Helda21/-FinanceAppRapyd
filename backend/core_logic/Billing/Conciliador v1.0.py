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
from PIL import Image, ImageTk
from tkinter import ttk
import conciliacionTPV as cf
import os
import sys

def abrir_ventana_conciliacion(pais, tasa_conversion=None):
    ventana = tk.Toplevel()
    ventana.title(f"Conciliación PSP - {pais}")
    ventana.geometry("600x800")  # tamaño para el botón
    ventana.minsize(400, 600)
    
    # Configurar el grid principal para responsive
    ventana.grid_rowconfigure(0, weight=0)  # Header
    ventana.grid_rowconfigure(1, weight=0)  # Tasa conversion
    ventana.grid_rowconfigure(2, weight=0)  # Info formatos
    ventana.grid_rowconfigure(3, weight=1)  # Botones archivos
    ventana.grid_rowconfigure(4, weight=0)  # Botón lista AR (solo para AR)
    ventana.grid_rowconfigure(5, weight=1)  # Botones acciones
    ventana.grid_rowconfigure(6, weight=0)  # Status info
    ventana.grid_rowconfigure(7, weight=0)  # Boton volver
    ventana.grid_columnconfigure(0, weight=1)

    rutas = {"ns": None, "bbdd": None, "lista_ar": None}
    archivos_info = {"ns": "", "bbdd": "", "lista_ar": ""}
    
    # Header con padding responsive
    header_label = tk.Label(ventana, text=f"Conciliación para {pais}", 
                           font=("Helvetica", 12, "bold"))
    header_label.grid(row=0, column=0, pady=10, padx=20, sticky="ew")

    if pais == "PE":
        tasa_label = tk.Label(ventana, text=f"Tasa de conversión aplicada: {tasa_conversion}", 
                             fg="blue", font=("Helvetica", 10))
        tasa_label.grid(row=1, column=0, pady=5, padx=20, sticky="ew")

    # Información sobre formatos soportados
    formatos_frame = tk.Frame(ventana, relief=tk.RAISED, bd=1, bg="#f0f0f0")
    formatos_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
    
    formatos_label = tk.Label(formatos_frame, 
                             text="✅ Formatos soportados: CSV, Excel .xlsx (moderno), Excel .xls (97-2003)",
                             font=("Helvetica", 9, "bold"), fg="green", bg="#f0f0f0")
    formatos_label.pack(pady=5)
    
    formatos_detail = tk.Label(formatos_frame,
                              text="• CSV: Detección automática de separadores (,;|\\t) y codificación\n• Excel: Soporte completo para versiones antiguas y modernas",
                              font=("Helvetica", 8), fg="gray", bg="#f0f0f0", justify=tk.LEFT)
    formatos_detail.pack(pady=(0, 5))

    def seleccionar_archivo(tipo):
        """Selecciona archivos con soporte universal (CSV, Excel .xls, .xlsx)"""
        ruta = filedialog.askopenfilename(
            title=f"Seleccionar archivo {tipo.upper()}",
            filetypes=[
                ("Todos los archivos soportados", "*.xlsx *.xls *.csv"),
                ("Archivos Excel modernos", "*.xlsx"),
                ("Archivos Excel antiguos", "*.xls"), 
                ("Archivos CSV", "*.csv"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if ruta:
            try:
                # Obtener información del archivo usando la función del módulo
                info = cf.info_archivo(ruta)
                
                # Formatear información para mostrar
                extension_info = {
                    '.csv': 'CSV',
                    '.xlsx': 'Excel moderno',
                    '.xls': 'Excel antiguo (97-2003)',
                    '.xlsm': 'Excel con macros',
                    '.xlsb': 'Excel binario'
                }.get(info['extension'], f"Archivo {info['extension']}")
                
                archivo_info = (f"📁 {info['nombre']}\n"
                               f"📊 Tipo: {extension_info}\n" 
                               f"💾 Tamaño: {info['tamaño_mb']} MB")
                
                rutas[tipo] = ruta
                archivos_info[tipo] = archivo_info
                
                # Actualizar la información mostrada
                actualizar_status()
                
                messagebox.showinfo("Archivo cargado", 
                                   f"✅ {tipo.upper()} cargado exitosamente:\n\n{archivo_info}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al analizar el archivo:\n{str(e)}")

    def seleccionar_lista_ar():
        """Selecciona el archivo de lista de pagadores para AR"""
        ruta = filedialog.askopenfilename(
            title="Seleccionar lista de pagadores AR",
            filetypes=[
                ("Todos los archivos soportados", "*.xlsx *.xls *.csv"),
                ("Archivos Excel modernos", "*.xlsx"),
                
                ("Archivos Excel antiguos", "*.xls"), 
                ("Archivos CSV", "*.csv"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if ruta:
            try:
                # Verificar que el archivo tenga la columna cuenta_id
                temp_df = cf.leer_archivo_universal(ruta)
                if 'cuenta_id' not in temp_df.columns:
                    messagebox.showerror("Error", "El archivo debe contener una columna llamada 'cuenta_id'")
                    return
                
                info = cf.info_archivo(ruta)
                archivo_info = (f"📁 {info['nombre']}\n"
                               f"📊 Tipo: {info['extension']}\n"
                               f"💾 Tamaño: {info['tamaño_mb']} MB\n"
                               f"📝 Registros: {len(temp_df)}")
                
                rutas["lista_ar"] = ruta
                archivos_info["lista_ar"] = archivo_info
                actualizar_status()
                
                messagebox.showinfo("Lista AR cargada", 
                                  f"✅ Lista de pagadores AR cargada exitosamente:\n\n{archivo_info}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al analizar el archivo:\n{str(e)}")

    def resetear_archivos():
        rutas["ns"] = None
        rutas["bbdd"] = None
        rutas["lista_ar"] = None
        archivos_info["ns"] = ""
        archivos_info["bbdd"] = ""
        archivos_info["lista_ar"] = ""
        actualizar_status()
        messagebox.showinfo("Reset", "✅ Archivos reseteados. Puedes volver a cargarlos.")

    def volver_inicio():
        ventana.destroy()

    # Frame para mostrar status de archivos cargados
    status_frame = tk.LabelFrame(ventana, text="Estado de Archivos", font=("Helvetica", 10, "bold"))
    status_frame.grid(row=6, column=0, pady=15, padx=20, sticky="ew")
    status_frame.grid_columnconfigure(0, weight=1)
    status_frame.grid_columnconfigure(1, weight=1)

    # Labels para mostrar información de archivos
    status_ns_label = tk.Label(status_frame, text="NetSuite: No cargado", 
                              font=("Helvetica", 9), fg="red", justify=tk.LEFT)
    status_ns_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")

    status_bbdd_label = tk.Label(status_frame, text="BBDD: No cargado", 
                                font=("Helvetica", 9), fg="red", justify=tk.LEFT)
    status_bbdd_label.grid(row=0, column=1, padx=10, pady=5, sticky="w")

    # Nuevo label para lista AR
    status_lista_ar_label = tk.Label(status_frame, text="Lista AR: No cargada", 
                                    font=("Helvetica", 9), fg="red", justify=tk.LEFT)
    status_lista_ar_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")

    def actualizar_status():
        """Actualiza la información visual de los archivos cargados"""
        # NetSuite
        if rutas["ns"]:
            status_ns_label.config(text=f"NetSuite: ✅ Cargado\n{archivos_info['ns']}", 
                                  fg="green", justify=tk.LEFT)
        else:
            status_ns_label.config(text="NetSuite: ❌ No cargado", 
                                  fg="red", justify=tk.LEFT)
        
        # BBDD
        if rutas["bbdd"]:
            status_bbdd_label.config(text=f"BBDD: ✅ Cargado\n{archivos_info['bbdd']}", 
                                    fg="green", justify=tk.LEFT)
        else:
            status_bbdd_label.config(text="BBDD: ❌ No cargado", 
                                    fg="red", justify=tk.LEFT)
        
        # Lista AR (solo se muestra si es AR)
        if pais == "AR":
            if rutas["lista_ar"]:
                status_lista_ar_label.config(text=f"Lista AR: ✅ Cargada\n{archivos_info['lista_ar']}", 
                                          fg="green", justify=tk.LEFT)
            else:
                status_lista_ar_label.config(text="Lista AR: ❌ No cargada", 
                                          fg="red", justify=tk.LEFT)
            status_lista_ar_label.grid()  # Mostrar el label
        else:
            status_lista_ar_label.grid_remove()  # Ocultar el label si no es AR

    def conciliar():
        if not rutas["ns"] or not rutas["bbdd"]:
            messagebox.showwarning("Archivos faltantes", 
                                  "⚠️ Debes cargar ambos archivos antes de conciliar.")
            return
        
        # Validación especial para AR si no se cargó lista de pagadores
        if pais == "AR" and not rutas["lista_ar"]:
            resp = messagebox.askquestion("Lista AR no cargada", 
                                        "No has cargado la lista de pagadores para AR. ¿Deseas continuar sin ella?")
            if resp != 'yes':
                return

        # Mostrar ventana de progreso
        progress_window = tk.Toplevel(ventana)
        progress_window.title("Procesando...")
        progress_window.geometry("400x150")
        progress_window.transient(ventana)
        progress_window.grab_set()
        
        # Centrar ventana de progreso
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (150 // 2)
        progress_window.geometry(f"400x150+{x}+{y}")
        
        tk.Label(progress_window, text="🔄 Procesando archivos...", 
                font=("Helvetica", 12)).pack(pady=20)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10, padx=40, fill='x')
        progress_bar.start()
        
        status_label = tk.Label(progress_window, text="Leyendo archivos...", 
                               font=("Helvetica", 10))
        status_label.pack(pady=10)
        
        progress_window.update()

        try:
            # Actualizar status del progreso
            status_label.config(text="Analizando formatos de archivo...")
            progress_window.update()
            
            # Llamar a la función de conciliación con la lista AR si está disponible
            resumen_df = cf.conciliar_archivos(
                rutas["ns"], 
                rutas["bbdd"], 
                pais, 
                tasa_conversion,
                path_lista_pagadores_ar=rutas["lista_ar"] if pais == "AR" else None
            )
            
            progress_window.destroy()  # Cerrar ventana de progreso

            if resumen_df.empty:
                messagebox.showinfo("Conciliación", "ℹ️ No se encontraron coincidencias para conciliar.")
                return

            # Ventana de resultado completamente responsive
            ventana_resultado = tk.Toplevel()
            ventana_resultado.title(f"Resultado Conciliación - {pais}")
            ventana_resultado.geometry("1400x900")
            ventana_resultado.minsize(800, 600)
            
            # Configurar grid principal de la ventana resultado
            ventana_resultado.grid_rowconfigure(0, weight=0)  # Logo
            ventana_resultado.grid_rowconfigure(1, weight=0)  # Info archivos
            ventana_resultado.grid_rowconfigure(2, weight=0)  # Estadísticas
            ventana_resultado.grid_rowconfigure(3, weight=1)  # Tabla (peso mayor)
            ventana_resultado.grid_rowconfigure(4, weight=0)  # Botones
            ventana_resultado.grid_columnconfigure(0, weight=1)
            
            # Cargar y mostrar el logo si existe
            try:
                ruta_logo = "C:/Users/HelioEspinosa/PayU/Sitio Facturacion - Documentos/02 Facturacion/02 MEC LATAM/04.InvoicesLatam/Informes Python- Facturacion/Aplicativo conciliaciones/Logos/logo.png"
                logo = Image.open(ruta_logo).resize((150, 80))
                logo_img = ImageTk.PhotoImage(logo)
                logo_label = tk.Label(ventana_resultado, image=logo_img)
                logo_label.image = logo_img
                logo_label.grid(row=0, column=0, pady=10, sticky="n")
            except Exception as e:
                print(f"No se pudo cargar el logo: {e}")

            # Frame para mostrar información de archivos procesados
            info_archivos_frame = tk.LabelFrame(ventana_resultado, text="Archivos Procesados", 
                                               font=("Helvetica", 10, "bold"))
            info_archivos_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=5)
            info_archivos_frame.grid_columnconfigure(0, weight=1)
            info_archivos_frame.grid_columnconfigure(1, weight=1)

            # Información de archivos procesados
            tk.Label(info_archivos_frame, text=f"📄 NetSuite:\n{archivos_info['ns']}", 
                    font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
                    row=0, column=0, padx=10, pady=5, sticky="w")
            
            tk.Label(info_archivos_frame, text=f"📊 Base de Datos:\n{archivos_info['bbdd']}", 
                    font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
                    row=0, column=1, padx=10, pady=5, sticky="w")
            
            # Mostrar información de lista AR si está disponible
            if pais == "AR" and rutas["lista_ar"]:
                tk.Label(info_archivos_frame, text=f"📝 Lista Pagadores AR:\n{archivos_info['lista_ar']}", 
                        font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
                        row=1, column=0, padx=10, pady=5, sticky="w")

            # Frame de estadísticas con grid responsive
            frame_estadisticas = tk.Frame(ventana_resultado)
            frame_estadisticas.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
            frame_estadisticas.grid_columnconfigure(0, weight=1)
            frame_estadisticas.grid_columnconfigure(1, weight=1)

            # Calcular estadísticas básicas de conciliación
            conciliadas = resumen_df[resumen_df["Diferencia"] == 0].shape[0]
            con_diferencias = resumen_df[resumen_df["Diferencia"] != 0].shape[0]
            total_conciliado = resumen_df[resumen_df["Diferencia"] == 0]["Valor BBDD"].sum()
            total_NetSuite = resumen_df["Valor NetSuite"].sum()
            total_bbdd = resumen_df["Valor BBDD"].sum()
            total_general = total_NetSuite - total_bbdd

            # Obtener datos de medios de pago desde promconciliacion
            try:
                medios_data = cf.obtener_medios_pago(rutas["bbdd"])
                total_medios = medios_data['total_medios']
                medios_pago_str = medios_data['detalle_medios']
            except Exception as e:
                total_medios = 0
                medios_pago_str = f"No se pudieron cargar los medios de pago\nError: {str(e)}"

            # Frame para estadísticas básicas (izquierda) - responsive
            frame_stats_left = tk.Frame(frame_estadisticas, relief=tk.RAISED, bd=1)
            frame_stats_left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

            label_stats = tk.Label(frame_stats_left, text=f"""
PAÍS: {pais}{" (Tasa: " + str(tasa_conversion) + ")" if pais == "PE" else ""}
Total BBDD: ${total_bbdd:,.2f}
Total NetSuite: ${total_NetSuite:,.2f}
Diferencia Global: ${total_general:,.2f}
Registros Conciliados: {conciliadas}
Registros con Diferencias: {con_diferencias}
Total Medios de Pago: {total_medios}
            """, justify=tk.LEFT, font=("Helvetica", 10, "bold"))
            label_stats.pack(fill="both", expand=True, padx=10, pady=10)

            # Frame para detalle de medios de pago (derecha) - responsive
            frame_stats_right = tk.Frame(frame_estadisticas, relief=tk.RAISED, bd=1)
            frame_stats_right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

            # Label de título para medios de pago
            tk.Label(frame_stats_right, text="Detalle Medios de Pago:", 
                    font=("Helvetica", 10, "bold")).pack(pady=(10, 5))

            # Text widget con scrollbar para medios de pago
            text_frame = tk.Frame(frame_stats_right)
            text_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

            text_medios = tk.Text(text_frame, height=8, font=("Helvetica", 9), wrap=tk.WORD)
            scrollbar_medios = ttk.Scrollbar(text_frame, orient="vertical", command=text_medios.yview)
            text_medios.configure(yscrollcommand=scrollbar_medios.set)

            text_medios.pack(side="left", fill="both", expand=True)
            scrollbar_medios.pack(side="right", fill="y")

            text_medios.insert("1.0", medios_pago_str)
            text_medios.configure(state='disabled', bg=frame_stats_right.cget('bg'))

            # Frame principal para la tabla (completamente responsive)
            frame_principal = tk.Frame(ventana_resultado)
            frame_principal.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
            frame_principal.grid_rowconfigure(0, weight=1)
            frame_principal.grid_columnconfigure(0, weight=1)

            # Treeview con scrollbars (horizontal y vertical)
            tree_frame = tk.Frame(frame_principal)
            tree_frame.grid(row=0, column=0, sticky="nsew")
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)

            tree = ttk.Treeview(tree_frame, columns=list(resumen_df.columns), show="headings")
            tree.grid(row=0, column=0, sticky="nsew")

            # Scrollbars
            scrollbar_v = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
            scrollbar_v.grid(row=0, column=1, sticky="ns")
            tree.configure(yscrollcommand=scrollbar_v.set)

            scrollbar_h = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
            scrollbar_h.grid(row=1, column=0, sticky="ew")
            tree.configure(xscrollcommand=scrollbar_h.set)

            # Configurar columnas de manera responsive
            for col in resumen_df.columns:
                tree.heading(col, text=col)
                # Ancho dinámico basado en el contenido
                max_width = max(len(str(col)), 
                               max([len(str(val)) for val in resumen_df[col].astype(str)[:100]], default=0))
                tree.column(col, width=min(max_width * 8, 200), anchor=tk.CENTER, minwidth=80)

            # Frame para botones con diseño responsive
            frame_botones = tk.Frame(ventana_resultado)
            frame_botones.grid(row=4, column=0, sticky="ew", padx=20, pady=15)
            
            # Configurar grid para botones
            for i in range(3):
                frame_botones.grid_columnconfigure(i, weight=1)

            def cargar_datos(df):
                tree.delete(*tree.get_children())
                for _, row in df.iterrows():
                    tree.insert("", tk.END, values=list(row))

            def mostrar_diferencias():
                filtrado = resumen_df[resumen_df["Diferencia"] != 0]
                cargar_datos(filtrado)

            def mostrar_todo():
                cargar_datos(resumen_df)

            def exportar_excel(df):
                ruta = filedialog.asksaveasfilename(
                    defaultextension=".xlsx", 
                    filetypes=[("Excel Files", "*.xlsx")],
                    title="Guardar reporte de conciliación"
                )
                if ruta:
                    try:
                        df.to_excel(ruta, index=False)
                        messagebox.showinfo("Éxito", "✅ Archivo exportado con éxito.")
                    except Exception as e:
                        messagebox.showerror("Error", f"❌ No se pudo exportar: {str(e)}")

            # Botones con diseño responsive
            style = ttk.Style()
            style.configure('Modern.TButton', font=('Helvetica', 10), padding=(10, 5))
            
            ttk.Button(frame_botones, text="Mostrar solo diferencias", 
                      command=mostrar_diferencias, style='Modern.TButton').grid(
                      row=0, column=0, padx=5, pady=5, sticky="ew")
            
            ttk.Button(frame_botones, text="Mostrar todo", 
                      command=mostrar_todo, style='Modern.TButton').grid(
                      row=0, column=1, padx=5, pady=5, sticky="ew")
            
            ttk.Button(frame_botones, text="Exportar a Excel", 
                      command=lambda: exportar_excel(resumen_df), style='Modern.TButton').grid(
                      row=0, column=2, padx=5, pady=5, sticky="ew")

            # Cargar datos iniciales
            cargar_datos(resumen_df)

        except Exception as e:
            if 'progress_window' in locals():
                progress_window.destroy()
            messagebox.showerror("Error", f"❌ Ocurrió un error durante la conciliación:\n\n{str(e)}")

    # UI de la ventana principal de conciliación con grid responsive
    frame_botones_archivos = tk.Frame(ventana)
    frame_botones_archivos.grid(row=3, column=0, pady=20, padx=20, sticky="ew")
    
    # Configurar grid para los botones de archivos
    frame_botones_archivos.grid_columnconfigure(0, weight=1)
    
    # Botones con mejor descripción
    ttk.Button(frame_botones_archivos, text="📁 Cargar archivo NetSuite (CSV/Excel)", 
              command=lambda: seleccionar_archivo("ns")).grid(
              row=0, column=0, pady=5, sticky="ew")
    
    ttk.Button(frame_botones_archivos, text="📊 Cargar archivo BBDD (CSV/Excel)", 
              command=lambda: seleccionar_archivo("bbdd")).grid(
              row=1, column=0, pady=5, sticky="ew")
    
    # Botón especial para lista de pagadores AR
    if pais == "AR":
        ttk.Button(ventana, text="📝 Cargar lista de pagadores AR (CSV/Excel)", 
                  command=seleccionar_lista_ar).grid(
                  row=4, column=0, pady=5, padx=20, sticky="ew")
    
    frame_botones_acciones = tk.Frame(ventana)
    frame_botones_acciones.grid(row=5, column=0, pady=20, padx=20, sticky="ew")
    
    # Configurar grid para los botones de acciones
    frame_botones_acciones.grid_columnconfigure(0, weight=1)
    frame_botones_acciones.grid_columnconfigure(1, weight=1)
    
    ttk.Button(frame_botones_acciones, text="🔄 Conciliar", command=conciliar).grid(
              row=0, column=0, padx=10, pady=5, sticky="ew")
    
    ttk.Button(frame_botones_acciones, text="🗑️ Resetear archivos", command=resetear_archivos).grid(
              row=0, column=1, padx=10, pady=5, sticky="ew")
    
    ttk.Button(ventana, text="⬅️ Volver al inicio", command=volver_inicio).grid(
              row=7, column=0, pady=15, padx=20, sticky="ew")

def pedir_tasa_pe():
    ventana = tk.Toplevel()
    ventana.title("Tasa para Perú")
    ventana.geometry("350x180")
    ventana.minsize(300, 150)
    
    # Grid responsive para la ventana de tasa
    ventana.grid_rowconfigure(0, weight=1)
    ventana.grid_rowconfigure(1, weight=0)
    ventana.grid_rowconfigure(2, weight=0)
    ventana.grid_rowconfigure(3, weight=1)
    ventana.grid_columnconfigure(0, weight=1)
    
    tk.Label(ventana, text="Ingrese la tasa de conversión (ej. 3.85):", 
            font=("Helvetica", 10)).grid(row=1, column=0, pady=10, padx=20, sticky="ew")
    
    entrada = ttk.Entry(ventana, font=("Helvetica", 10))
    entrada.grid(row=2, column=0, pady=5, padx=20, sticky="ew")
    
    frame_botones = tk.Frame(ventana)
    frame_botones.grid(row=3, column=0, pady=15, padx=20, sticky="ew")
    frame_botones.grid_columnconfigure(0, weight=1)
    frame_botones.grid_columnconfigure(1, weight=1)
    
    def confirmar():
        try:
            tasa = float(entrada.get())
            ventana.destroy()
            abrir_ventana_conciliacion("PE", tasa)
        except:
            messagebox.showerror("Error", "❌ Tasa inválida. Debe ser un número.")

    ttk.Button(frame_botones, text="✅ Confirmar", command=confirmar).grid(
              row=0, column=0, padx=5, sticky="ew")
    ttk.Button(frame_botones, text="❌ Cancelar", command=ventana.destroy).grid(
              row=0, column=1, padx=5, sticky="ew")

def main():
    root = tk.Tk()
    root.title("Conciliador LATAM - Universal")
    root.geometry("500x700")
    root.minsize(400, 550)
    
    import os
    import sys
    
    """
    try:
        if getattr(sys, 'frozen', False):
            # Si es ejecutable (.exe), buscar en el directorio del ejecutable
            base_path = sys._MEIPASS
            ruta_icono = os.path.join(base_path, "logo2.ico")
        else:
            # Si es script Python, usar ruta completa
            ruta_icono = "C:/Users/HelioEspinosa/PayU/Sitio Facturacion - Documentos/02 Facturacion/02 MEC LATAM/04.InvoicesLatam/Informes Python- Facturacion/Aplicativo conciliaciones/Logos/ICONO/logo2.ico"
        
        root.iconbitmap(ruta_icono)
    except Exception as e:
        print(f"No se pudo cargar el icono: {e}")
    """ 
    #este pedazo de codigo :  es el que me coloca iconos en toda la app   
    try:
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
            ruta_icono = os.path.join(base_path, "logo2.ico")
        else:
            ruta_icono = "C:/Users/HelioEspinosa/PayU/Sitio Facturacion - Documentos/02 Facturacion/02 MEC LATAM/04.InvoicesLatam/Informes Python- Facturacion/Aplicativo conciliaciones/Logos/ICONO/logo2.ico"
        
        # Para el ícono de la ventana (esquina superior izquierda)
        root.iconbitmap(ruta_icono)
        
        # Para el ícono de la barra de tareas (método adicional con PIL)
        icon_img = Image.open(ruta_icono)
        icon_photo = ImageTk.PhotoImage(icon_img)
        root.iconphoto(True, icon_photo)
        root.icon_reference = icon_photo  # Mantener referencia
        
    except Exception as e:
        print(f"No se pudo cargar el icono: {e}")     
        
    
    
    # Configurar grid principal de manera responsive
    root.grid_rowconfigure(0, weight=0)  # Logo
    root.grid_rowconfigure(1, weight=0)  # Título
    root.grid_rowconfigure(2, weight=0)  # Info formatos
    root.grid_rowconfigure(3, weight=1)  # Botones países
    root.grid_columnconfigure(0, weight=1)
    root.grid_rowconfigure(0, weight=0)
    
    # Logo
    try:
        ruta_logo = "C:/Users/HelioEspinosa/PayU/Sitio Facturacion - Documentos/02 Facturacion/02 MEC LATAM/04.InvoicesLatam/Informes Python- Facturacion/Aplicativo conciliaciones/Logos/logo.png"
        logo = Image.open(ruta_logo).resize((150, 80))
        logo_img = ImageTk.PhotoImage(logo)
        logo_label = tk.Label(root, image=logo_img)
        logo_label.image = logo_img
        logo_label.grid(row=0, column=0, pady=15, sticky="n")
    except Exception as e:
        print(f"No se pudo cargar el logo: {e}")
        tk.Label(root, text="PAYU", font=("Helvetica", 14, "bold")).grid(
                row=0, column=0, pady=15, sticky="n")

    # Título con información de capacidades
    titulo_frame = tk.Frame(root)
    titulo_frame.grid(row=1, column=0, pady=10, sticky="ew")
    
    tk.Label(titulo_frame, text="PAYU - Conciliador LATAM", 
            font=("Helvetica", 14, "bold")).pack()
    
    tk.Label(titulo_frame, text="🚀 Con soporte universal de archivos", 
            font=("Helvetica", 10, "italic"), fg="blue").pack()

    # Frame informativo sobre capacidades
    info_frame = tk.Frame(root, relief=tk.RAISED, bd=2, bg="#e8f4fd")
    info_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
    
    tk.Label(info_frame, text="📋 FORMATOS SOPORTADOS", 
            font=("Helvetica", 11, "bold"), bg="#e8f4fd").pack(pady=(10, 5))
    
    tk.Label(info_frame, text="• CSV: Separadores automáticos (,;|\\t) • Codificación inteligente", 
            font=("Helvetica", 9), bg="#e8f4fd").pack()
    
    tk.Label(info_frame, text="• Excel: .xlsx (moderno) • .xls (97-2003) • .xlsm/.xlsb", 
            font=("Helvetica", 9), bg="#e8f4fd").pack(pady=(0, 10))

    # Frame para países con scroll si es necesario
    canvas = tk.Canvas(root)
    scrollbar_main = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar_main.set)

    canvas.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
    scrollbar_main.grid(row=3, column=1, sticky="ns")

    # Configurar grid para el canvas
    root.grid_columnconfigure(0, weight=1)
    
    # Botones de países con mejor descripción
    paises = ["AR", "PE", "CO", "BR", "CL", "MX", "PA"]
    for i, pais in enumerate(paises):
        if pais == "PE":
            btn = ttk.Button(scrollable_frame, text=f"🇵🇪 Conciliación PSP {pais} (con conversión USD)", 
                           command=pedir_tasa_pe)
        else:
            btn = ttk.Button(scrollable_frame, text=f"🌎 Conciliación PSP {pais}", 
                           command=lambda p=pais: abrir_ventana_conciliacion(p))
        
        btn.grid(row=i, column=0, pady=5, padx=10, sticky="ew")
        scrollable_frame.grid_columnconfigure(0, weight=1)

    # Binding para scroll con mouse wheel
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas.bind_all("<MouseWheel>", _on_mousewheel)

    root.mainloop()

if __name__ == "__main__":
    main()