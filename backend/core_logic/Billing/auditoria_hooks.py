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

# Contenido para: auditoria_hooks.py

import tkinter as tk
from tkinter import messagebox, Toplevel, Text, Scrollbar
from blockchain_auditoria import BlockchainAudit
from auditoria_agente import ConciliacionAgent
import pandas as pd
import json
from typing import Dict, Any

# --- CONFIGURACIÓN CENTRALIZADA ---

# Instancia única del Ledger
# Se inicializa una vez y se reutiliza
_ledger = BlockchainAudit()

# Instancia única del Agente
# El Agente necesita el Ledger para escribir en él
_agent = ConciliacionAgent(ledger=_ledger)


def get_audit_ledger():
    """Función pública para obtener la instancia del ledger."""
    return _ledger

# --- HOOKS DE AUDITORÍA ---

def audit_resumen_hook(resumen: Dict[str, pd.DataFrame], diff_threshold: float = 1.0) -> list:
    """
    Hook para auditar el resultado de una conciliación de INGRESOS.
    """
    print(f"[Hook] Iniciando auditoría de Resumen de Ingresos...")
    _agent.diff_threshold = diff_threshold
    
    try:
        hallazgos = _agent.audit_resumen(resumen)
        print(f"[Hook] Auditoría de Resumen completada. Hallazgos: {len(hallazgos)}")
        return hallazgos
    except Exception as e:
        print(f"[Hook] ERROR en audit_resumen_hook: {e}")
        return []

def audit_tpv_hook(resultado_df: pd.DataFrame, diff_threshold: float = 1.0) -> list:
    """
    Hook para auditar el resultado de una conciliación de TPV.
    """
    print(f"[Hook] Iniciando auditoría de TPV...")
    _agent.diff_threshold = diff_threshold
    
    try:
        hallazgos_tpv = _agent.audit_tpv(resultado_df)
        print(f"[Hook] Auditoría de TPV completada. Hallazgos: {len(hallazgos_tpv)}")
        return hallazgos_tpv
    except Exception as e:
        print(f"[Hook] ERROR en audit_tpv_hook: {e}")
        return []

# --- INTEGRACIÓN CON TKINTER ---

def attach_audit_button(parent_window_instance, button_text: str = "🔒 Ver Auditoría"):
    """
    Adjunta un botón de auditoría a una ventana de resultados de Tkinter.
    """
    if not hasattr(parent_window_instance, 'window'):
        print("[Hook] No se pudo adjuntar botón: la instancia no tiene un atributo 'window'")
        return

    try:
        # Intentamos encontrar un frame donde poner el botón
        target_frame = None
        if hasattr(parent_window_instance, 'export_frame'):
            # Si existe 'export_frame' (como en IngresosWindow)
            target_frame = parent_window_instance.export_frame
        elif hasattr(parent_window_instance, 'window'):
            # Si no, usamos la ventana principal
            target_frame = parent_window_instance.window
        else:
            target_frame = parent_window_instance # Fallback

        audit_button = tk.Button(
            target_frame, 
            text=button_text, 
            command=lambda: _show_audit_report(parent_window_instance.window),
            bg="#333", 
            fg="#FFF",
            font=("Helvetica", 9, "bold")
        )
        
        # Intentamos empaquetarlo (esto es frágil, depende de la ventana padre)
        try:
            if hasattr(target_frame, 'grid_columnconfigure'): # Si usa grid
                 if hasattr(parent_window_instance, 'export_frame'):
                     audit_button.grid(row=0, column=1, padx=5, pady=5, sticky="ew") # Al lado de exportar
                 else:
                     audit_button.pack(pady=10, padx=20, fill='x')
            else: # Si usa pack
                audit_button.pack(pady=10, padx=20, fill='x')
        except Exception as e_pack:
             print(f"[Hook] Error al empaquetar botón, intentando pack() simple: {e_pack}")
             audit_button.pack(pady=10, padx=20, fill='x') # Fallback a pack

    except Exception as e:
        print(f"[Hook] ERROR al adjuntar botón de auditoría: {e}")

def _show_audit_report(parent):
    """Muestra la ventana con el reporte de auditoría."""
    ledger = get_audit_ledger()
    try:
        is_valid = ledger.is_valid()
    except Exception as e:
        is_valid = False
        print(f"Error validando ledger: {e}")
    
    report_window = Toplevel(parent)
    report_window.title("Reporte de Auditoría (Blockchain)")
    report_window.geometry("700x500")
    report_window.transient(parent)
    report_window.grab_set()

    # Frame superior para el estado
    status_frame = tk.Frame(report_window, pady=10)
    status_frame.pack(fill='x')
    
    status_text = "✅ CADENA VÁLIDA" if is_valid else "❌ ALERTA: CADENA CORRUPTA O INVÁLIDA"
    status_color = "green" if is_valid else "red"
    
    tk.Label(status_frame, text=status_text, font=("Helvetica", 12, "bold"), fg=status_color).pack()
    tk.Label(status_frame, text=f"Total de registros de auditoría: {len(ledger.chain)}", font=("Helvetica", 9)).pack()

    # Frame para el texto del log
    text_frame = tk.Frame(report_window, padx=10, pady=10)
    text_frame.pack(fill='both', expand=True)

    text_widget = Text(text_frame, wrap='word', font=("Courier", 9))
    scrollbar = Scrollbar(text_frame, command=text_widget.yview)
    text_widget.configure(yscrollcommand=scrollbar.set)
    
    scrollbar.pack(side='right', fill='y')
    text_widget.pack(side='left', fill='both', expand=True)

    # Insertar los bloques en el widget
    try:
        for block in reversed(ledger.chain): # Mostrar los más nuevos primero
            text_widget.insert('1.0', f"--- BLOQUE {block.index} ---\n")
            text_widget.insert('1.0', f"Hash: {block.hash}\n")
            text_widget.insert('1.0', f"Prev. Hash: {block.previous_hash}\n")
            text_widget.insert('1.0', f"Timestamp: {pd.to_datetime(block.timestamp, unit='s')}\n")
            
            # Formatear el registro
            record_str = json.dumps(block.record, indent=2, ensure_ascii=False, default=str)
            text_widget.insert('1.0', f"Registro:\n{record_str}\n\n")
    except Exception as e_text:
        text_widget.insert('1.0', f"\n\nERROR MOSTRANDO BLOQUES: {e_text}")

    text_widget.configure(state='disabled')