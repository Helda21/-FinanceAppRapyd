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
from tkinter import ttk, messagebox
import json
import os

class VentanaAprendizaje:
    def __init__(self, parent, sugerencias, callback_guardar):
        self.window = tk.Toplevel(parent)
        self.window.title("🧠 IA FinOps: Aprendizaje de Nuevos Conceptos")
        self.window.geometry("900x600")
        self.window.configure(bg="#4a0a7c")
        
        self.sugerencias = sugerencias
        self.callback_guardar = callback_guardar
        self.seleccionados = []
        
        self.setup_ui()
        
        # Centrar ventana
        self.window.transient(parent)
        self.window.grab_set()
        self.window.focus_set()

    def setup_ui(self):
        # Header
        header_frame = tk.Frame(self.window, bg="#4a0a7c")
        header_frame.pack(fill='x', padx=20, pady=15)
        
        tk.Label(header_frame, 
                text="⚠️ Se detectaron conceptos nuevos en la BBDD", 
                font=("Segoe UI", 14, "bold"), fg="#fcd34d", bg="#4a0a7c").pack(anchor='w')
        
        tk.Label(header_frame, 
                text="La IA sugiere las siguientes clasificaciones basadas en similitud de texto.\nSelecciona las que sean correctas para guardarlas en la memoria.", 
                font=("Segoe UI", 10), fg="white", bg="#4a0a7c", justify='left').pack(anchor='w', pady=5)

        # Tabla
        tree_frame = tk.Frame(self.window)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        columns = ('origen', 'sugerencia', 'score', 'cuenta', 'estado')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', selectmode='extended')
        
        self.tree.heading('origen', text='Concepto en BBDD (Nuevo)')
        self.tree.heading('sugerencia', text='Se parece a (En JSON)')
        self.tree.heading('score', text='% Similitud')
        self.tree.heading('cuenta', text='Cuenta Contable')
        self.tree.heading('estado', text='Acción')
        
        self.tree.column('origen', width=250)
        self.tree.column('sugerencia', width=250)
        self.tree.column('score', width=80, anchor='center')
        self.tree.column('cuenta', width=100, anchor='center')
        self.tree.column('estado', width=100, anchor='center')
        
        self.tree.pack(side='left', fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Llenar datos
        for item in self.sugerencias:
            # Colorize based on score
            score = item['score']
            tag = 'high' if score > 90 else 'medium'
            
            self.tree.insert('', 'end', values=(
                item['origen_bbdd'],
                item['sugerencia_json'],
                f"{item['score']}%",
                item['cuenta_destino'],
                "Pendiente"
            ), tags=(tag,))

        self.tree.tag_configure('high', foreground='green')
        self.tree.tag_configure('medium', foreground='#b8860b') # Dark golden rod

        # Botones
        btn_frame = tk.Frame(self.window, bg="#4a0a7c")
        btn_frame.pack(fill='x', padx=20, pady=20)
        
        tk.Button(btn_frame, text="✅ Aprobar Seleccionados y Aprender", 
                 command=self.aprobar_seleccion, 
                 bg="#22c55e", fg="white", font=("Segoe UI", 10, "bold"), padx=15, pady=8).pack(side='left')
        
        tk.Button(btn_frame, text="❌ Ignorar Todo y Continuar", 
                 command=self.window.destroy, 
                 bg="#ef4444", fg="white", font=("Segoe UI", 10, "bold"), padx=15, pady=8).pack(side='right')

    def aprobar_seleccion(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Atención", "No has seleccionado ninguna sugerencia para aprobar.")
            return
            
        nuevas_reglas = []
        for item_id in selected_items:
            vals = self.tree.item(item_id)['values']
            nuevas_reglas.append({
                "servicio": vals[0],      # El nombre que viene en la BBDD
                "cuenta_label": vals[1],  # Usamos la etiqueta existente
                "cuenta": str(vals[3]),   # El código de cuenta
                "pais": "AR"              # Forzamos AR
            })
            
        # Llamar al callback para guardar en JSON
        if self.callback_guardar(nuevas_reglas):
            messagebox.showinfo("Éxito", f"¡Aprendizaje completado! Se guardaron {len(nuevas_reglas)} nuevas reglas.\nLa próxima vez se reconocerán automáticamente.")
            self.window.destroy()