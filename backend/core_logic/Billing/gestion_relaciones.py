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
from tkinter import ttk, messagebox, simpledialog
import json
import os
import re

# =========================
# Config
# =========================
ARCHIVO_RELACIONES = "relaciones_cuentas.json"

# Cuentas protegidas por país (no se pueden asignar desde Relaciones)
PROTECTED_ACCOUNTS = {
    "CL": {
        "42001",  # Agregador - Ingresos (PSP) : Comision Por Transaccion Agregador
        "42002",  # Agregador - Ingresos (PSP) : Comision Por Financiacion Agregador
    },
    "AR": {
        "42001", 
        "42003"
    }
}

# =========================
# Utilidades JSON y compat
# =========================
def _load_relaciones_raw():
    if not os.path.exists(ARCHIVO_RELACIONES):
        return []
    try:
        with open(ARCHIVO_RELACIONES, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception as e:
        print(f"[REL] Error al cargar relaciones: {e}")
        return []

def _parse_codigo_from_label(label: str) -> str:
    m = re.match(r"^\s*(\d{4,})\b", str(label or ""))
    return m.group(1) if m else ""

def _upgrade_schema_if_needed(items):
    """
    Viejo esquema: {"servicio": "...", "cuenta": "42040"}
    Nuevo esquema: {"servicio": "...", "cuenta_label": "42040 Nombre Largo", "pais": "CL"}
    """
    upgraded = []
    for it in items:
        if not isinstance(it, dict):
            continue
        servicio = str(it.get("servicio", "")).strip()
        pais = str(it.get("pais") or "CL").strip().upper()
        if "cuenta_label" in it:
            cuenta_label = str(it.get("cuenta_label", "")).strip()
            if servicio and cuenta_label:
                upgraded.append({"servicio": servicio, "cuenta_label": cuenta_label, "pais": pais})
            continue
        # esquema viejo con "cuenta"
        cuenta = str(it.get("cuenta", "")).strip()
        if servicio and cuenta:
            upgraded.append({"servicio": servicio, "cuenta_label": cuenta, "pais": pais})
    return upgraded

def cargar_relaciones(pais=None):
    """
    Carga las relaciones de cuentas contables desde JSON
    Args:
        pais: "CL" para Chile, "AR" para Argentina, o None para todas
    """
    raw = _load_relaciones_raw()
    data = _upgrade_schema_if_needed(raw)
    if data != raw:
        guardar_relaciones(data)
    
    # Filtrar por país si se especifica
    if pais:
        pais = pais.upper()
        data = [r for r in data if (r.get("pais") or "CL").upper() == pais]
    
    return data

def guardar_relaciones(relaciones):
    """Guarda relaciones (sobrescribe el archivo con la lista dada)"""
    out = []
    for r in relaciones:
        if not isinstance(r, dict):
            continue
        servicio = str(r.get("servicio", "")).strip()
        cuenta_label = str(r.get("cuenta_label", "")).strip()
        pais = str(r.get("pais") or "CL").strip().upper()
        if servicio and cuenta_label:
            out.append({"servicio": servicio, "cuenta_label": cuenta_label, "pais": pais})
    try:
        with open(ARCHIVO_RELACIONES, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"[REL] Error al guardar relaciones: {e}")
        return False

# === NUEVA FUNCIÓN QUE NECESITAS PARA EL APRENDIZAJE ===
def guardar_nuevas_relaciones(nuevas_reglas):
    """
    Agrega nuevas reglas al archivo JSON existente sin borrar lo anterior.
    Evita duplicados automáticamente.
    """
    try:
        # 1. Cargar todo lo existente (sin filtrar por país)
        existentes = cargar_relaciones(pais=None)
        
        # 2. Crear un set de claves para detectar duplicados rápido
        # Clave = (servicio, pais)
        claves_existentes = set()
        for r in existentes:
            s = normalizar_servicio(r.get("servicio"))
            p = str(r.get("pais") or "CL").upper()
            claves_existentes.add((s, p))
            
        agregadas = 0
        
        # 3. Procesar las nuevas
        for nueva in nuevas_reglas:
            servicio = str(nueva.get("servicio", "")).strip()
            cuenta_label = str(nueva.get("cuenta_label") or nueva.get("cuenta", "")).strip()
            pais = str(nueva.get("pais") or "AR").strip().upper()
            
            if not servicio or not cuenta_label:
                continue
                
            # Verificar duplicado
            clave_nueva = (normalizar_servicio(servicio), pais)
            
            if clave_nueva not in claves_existentes:
                existentes.append({
                    "servicio": servicio,
                    "cuenta_label": cuenta_label,
                    "pais": pais
                })
                claves_existentes.add(clave_nueva)
                agregadas += 1
        
        # 4. Guardar si hubo cambios
        if agregadas > 0:
            return guardar_relaciones(existentes)
        
        return True # Retorna True si no hubo errores, aunque no agregara nada
        
    except Exception as e:
        print(f"[REL] Error guardando nuevas relaciones: {e}")
        return False

def normalizar_servicio(s: str) -> str:
    return (s or "").strip().lower()

def es_cuenta_protegida(cuenta_label: str, pais: str = "CL") -> bool:
    codigo = _parse_codigo_from_label(cuenta_label)
    return codigo in PROTECTED_ACCOUNTS.get(pais or "CL", set())

def index_relacion_por_servicio(relaciones, servicio_norm, pais="CL"):
    for i, r in enumerate(relaciones):
        if normalizar_servicio(r.get("servicio")) == servicio_norm and (r.get("pais") or "CL") == (pais or "CL"):
            return i
    return -1

# =========================
# Validación opcional con archivos
# =========================
def validar_relacion_con_archivos(servicio, archivos_paths=None):
    if not archivos_paths:
        return True, ["Sin archivos para validar"]

    servicio_encontrado = False
    detalles_busqueda = []

    try:
        import conciliadorCL as cpCL
    except ImportError:
        return True, ["No se pudo importar conciliadorCL; se omite validación"]

    # Buscar en BBDD
    if 'bbdd' in archivos_paths and archivos_paths['bbdd']:
        try:
            df_bbdd = cpCL.leer_archivo_universal(archivos_paths['bbdd'])
            campos_busqueda = ["tipos_de_movimiento", "tipo_de_transaccion", "medio_de_pago", "payment_method_type"]
            for campo in campos_busqueda:
                if campo in df_bbdd.columns:
                    coincidencias = df_bbdd[campo].astype(str).str.strip().str.lower().eq(servicio.lower()).sum()
                    if coincidencias > 0:
                        servicio_encontrado = True
                        detalles_busqueda.append(f"BBDD: {coincidencias} registros en '{campo}'")
        except Exception as e:
            detalles_busqueda.append(f"Error leyendo BBDD: {str(e)}")

    # Buscar en NetSuite
    if 'ns' in archivos_paths and archivos_paths['ns']:
        try:
            df_ns = cpCL.leer_archivo_universal(archivos_paths['ns'])
            campos_busqueda = ["PL Medio Pago", "Memo (Main)", "Account"]
            for campo in campos_busqueda:
                if campo in df_ns.columns:
                    coincidencias = df_ns[campo].astype(str).str.contains(servicio, case=False, na=False).sum()
                    if coincidencias > 0:
                        servicio_encontrado = True
                        detalles_busqueda.append(f"NS: {coincidencias} registros en '{campo}'")
        except Exception as e:
            detalles_busqueda.append(f"Error leyendo NS: {str(e)}")

    return servicio_encontrado, detalles_busqueda

# =========================
# UI
# =========================
class RelacionesWindow:
    def __init__(self, parent, pais_default="CL"):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Gestión de Relaciones (Servicio → Cuenta Contable)")
        self.window.geometry("900x540")
        self.window.protocol("WM_DELETE_WINDOW", self.cerrar_ventana)

        self.pais_default = (pais_default or "CL").upper()
        self.relaciones = cargar_relaciones(self.pais_default)
        self.archivos_paths = self.obtener_rutas_archivos()

        self.setup_ui()

    def obtener_rutas_archivos(self):
        try:
            current = self.parent
            for _ in range(3):
                if hasattr(current, 'file_manager'):
                    fm = current.file_manager
                    return {'bbdd': fm.rutas.get('bbdd'), 'ns': fm.rutas.get('ns')}
                if hasattr(current, 'parent'):
                    current = current.parent
                else:
                    break
        except:
            pass
        return {}

    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Info
        info = ttk.LabelFrame(main_frame, text="Información", padding=6)
        info.pack(fill=tk.X)
        texto = (
            "Agregue/actualice/elimine relaciones Servicio → Cuenta contable (texto completo). "
            "Las cuentas protegidas no pueden asignarse por esta ventana."
        )
        if self.archivos_paths.get('bbdd') or self.archivos_paths.get('ns'):
            texto += "\n✅ Validación contra archivos activa."
        else:
            texto += "\n➖ Sin archivos para validar (se permite guardar)."
        tk.Label(info, text=texto, justify=tk.LEFT, wraplength=860).pack(anchor="w")

        # Tabla
        table_wrap = ttk.Frame(main_frame)
        table_wrap.pack(fill=tk.BOTH, expand=True, pady=8)

        self.tree = ttk.Treeview(
            table_wrap, columns=("Servicio", "Cuenta", "País", "Estado"), show="headings", height=14
        )
        self.tree.heading("Servicio", text="Servicio / Movimiento")
        self.tree.heading("Cuenta",   text="Cuenta contable (completa)")
        self.tree.heading("País",     text="País")
        self.tree.heading("Estado",   text="Estado")
        self.tree.column("Servicio", width=220, anchor="w")
        self.tree.column("Cuenta",   width=420, anchor="w")
        self.tree.column("País",     width=60,  anchor="center")
        self.tree.column("Estado",   width=180, anchor="w")

        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # Formulario
        form = ttk.LabelFrame(main_frame, text="Edición", padding=8)
        form.pack(fill=tk.X)

        ttk.Label(form, text="Servicio:").grid(row=0, column=0, sticky="w")
        self.ent_serv = ttk.Entry(form, width=35)
        self.ent_serv.grid(row=0, column=1, sticky="w", padx=6)

        ttk.Label(form, text="Cuenta contable (completa):").grid(row=1, column=0, sticky="w")
        self.ent_cuenta = ttk.Entry(form, width=70)
        self.ent_cuenta.grid(row=1, column=1, sticky="w", padx=6, pady=2)

        ttk.Label(form, text="País:").grid(row=0, column=2, sticky="e", padx=(16,0))
        self.ent_pais = ttk.Entry(form, width=8)
        self.ent_pais.grid(row=0, column=3, sticky="w")
        self.ent_pais.insert(0, self.pais_default)

        # Botones CRUD
        btns = ttk.Frame(main_frame)
        btns.pack(fill=tk.X, pady=(6,0))
        ttk.Button(btns, text="➕ Agregar",   command=self.agregar).pack(side="left", padx=4)
        ttk.Button(btns, text="✏️ Actualizar", command=self.actualizar).pack(side="left", padx=4)
        ttk.Button(btns, text="🗑️ Eliminar",  command=self.eliminar).pack(side="left", padx=4)
        ttk.Button(btns, text="🔍 Validar todo", command=self.validar_todas_relaciones).pack(side="left", padx=4)
        ttk.Button(btns, text="🔄 Refrescar", command=self.refrescar).pack(side="left", padx=4)
        ttk.Button(btns, text="❌ Cerrar",    command=self.cerrar_ventana).pack(side="right", padx=4)

        self.refrescar()

    # ==== helpers ====
    def _leer_form(self):
        servicio = self.ent_serv.get().strip()
        cuenta_label = self.ent_cuenta.get().strip()
        pais = (self.ent_pais.get() or "CL").strip().upper()
        return servicio, cuenta_label, pais

    def _validar_form(self, servicio, cuenta_label, pais):
        if not servicio:
            messagebox.showwarning("Validación", "Servicio es obligatorio.")
            return False
        if not cuenta_label:
            messagebox.showwarning("Validación", "Cuenta contable completa es obligatoria.")
            return False
        if es_cuenta_protegida(cuenta_label, pais):
            messagebox.showerror("Bloqueado", f"Esa cuenta está protegida en {pais} y no puede asignarse desde aquí.")
            return False
        return True

    # ==== eventos ====
    def on_select(self, event=None):
        sel = self.tree.focus()
        if not sel:
            return
        vals = self.tree.item(sel, "values")
        if not vals:
            return
        self.ent_serv.delete(0, tk.END);  self.ent_serv.insert(0, str(vals[0]))
        self.ent_cuenta.delete(0, tk.END);self.ent_cuenta.insert(0, str(vals[1]))
        self.ent_pais.delete(0, tk.END);  self.ent_pais.insert(0, str(vals[2]))

    # ==== CRUD ====
    def agregar(self):
        servicio, cuenta_label, pais = self._leer_form()
        if not self._validar_form(servicio, cuenta_label, pais):
            return

        if self.archivos_paths.get('bbdd') or self.archivos_paths.get('ns'):
            encontrado, detalles = validar_relacion_con_archivos(servicio, self.archivos_paths)
            if not encontrado:
                if not messagebox.askyesno("Servicio no encontrado",
                                        "El servicio no se encontró en los archivos cargados.\n¿Desea guardar de todos modos?"):
                    return

        data = cargar_relaciones(self.pais_default)
        i = index_relacion_por_servicio(data, normalizar_servicio(servicio), pais)
        if i >= 0:
            if not messagebox.askyesno("Reemplazar",
                                    f"Ya existe una relación para '{servicio}' en {pais}.\n¿Desea reemplazarla?"):
                return
            data[i] = {"servicio": servicio, "cuenta_label": cuenta_label, "pais": pais}
        else:
            data.append({"servicio": servicio, "cuenta_label": cuenta_label, "pais": pais})

        if guardar_relaciones(data):
            self.refrescar()
            messagebox.showinfo("Guardado", "Relación guardada.")
        else:
            messagebox.showerror("Error", "No se pudo guardar la relación.")

    def actualizar(self):
        servicio, cuenta_label, pais = self._leer_form()
        if not self._validar_form(servicio, cuenta_label, pais):
            return

        data = cargar_relaciones(self.pais_default)
        i = index_relacion_por_servicio(data, normalizar_servicio(servicio), pais)
        if i < 0:
            messagebox.showinfo("Info", "No existe relación para ese servicio/país. Use Agregar.")
            return

        data[i] = {"servicio": servicio, "cuenta_label": cuenta_label, "pais": pais}
        if guardar_relaciones(data):
            self.refrescar()
            messagebox.showinfo("Actualizado", "Relación actualizada.")
        else:
            messagebox.showerror("Error", "No se pudo guardar la actualización.")

    def eliminar(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("Atención", "Seleccione una relación para eliminar.")
            return
        vals = self.tree.item(sel, "values")
        if not vals:
            return
        servicio_sel = str(vals[0]).strip()
        cuenta_sel   = str(vals[1]).strip()
        pais_sel     = str(vals[2]).strip().upper()

        if not messagebox.askyesno("Confirmar",
                                f"¿Eliminar la relación?\n\nServicio: {servicio_sel}\nCuenta: {cuenta_sel}\nPaís: {pais_sel}"):
            return

        data = cargar_relaciones(self.pais_default)
        nuevo = []
        elim = 0
        for r in data:
            if not isinstance(r, dict):
                continue
            if (normalizar_servicio(r.get("servicio")) == normalizar_servicio(servicio_sel)
                and (r.get("pais") or "CL") == pais_sel
                and str(r.get("cuenta_label","")).strip().lower() == cuenta_sel.lower()):
                elim += 1
            else:
                nuevo.append(r)

        if elim == 0:
            messagebox.showerror("Error", "No se encontró la relación para eliminar.")
            return

        if guardar_relaciones(nuevo):
            self.refrescar()
            messagebox.showinfo("Eliminado", f"Relación eliminada. ({elim})")
        else:
            messagebox.showerror("Error", "No se pudo guardar los cambios.")

    def refrescar(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        self.relaciones = cargar_relaciones(self.pais_default)

        for r in self.relaciones:
            if not isinstance(r, dict):
                continue
            servicio = r.get("servicio", "")
            cuenta_label = r.get("cuenta_label", "")
            pais = (r.get("pais") or "CL").upper()

            # Estado/validación
            if self.archivos_paths.get('bbdd') or self.archivos_paths.get('ns'):
                try:
                    encontrado, detalles = validar_relacion_con_archivos(servicio, self.archivos_paths)
                    if encontrado:
                        estado = "✅ " + (", ".join(detalles[:2]) if detalles else "Encontrado")
                    else:
                        estado = "⚠️ No encontrado"
                except Exception as e:
                    estado = f"❓ Error validación: {e}"
            else:
                estado = "➖ Sin validar"

            if es_cuenta_protegida(cuenta_label, pais):
                estado = "⛔ Protegida (no aplicable)"

            self.tree.insert("", tk.END, values=(servicio, cuenta_label, pais, estado))

    def validar_todas_relaciones(self):
        if not (self.archivos_paths.get('bbdd') or self.archivos_paths.get('ns')):
            messagebox.showwarning("Sin archivos", "No hay archivos para validar.")
            return
        resultados = []
        for r in self.relaciones:
            if not isinstance(r, dict):
                continue
            servicio = r.get("servicio", "")
            try:
                ok, det = validar_relacion_con_archivos(servicio, self.archivos_paths)
                resultados.append(f"{'✅' if ok else '❌'} {servicio}: " + (", ".join(det[:3]) if det else ""))
            except Exception as e:
                resultados.append(f"⚠️ {servicio}: {e}")

        ResultWindow(self.window, "Resultados de Validación", "\n".join(resultados) or "Sin resultados")
        self.refrescar()

    def cerrar_ventana(self):
        self.window.destroy()

class ResultWindow:
    def __init__(self, parent, title, content):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("700x420")
        self.window.transient(parent)

        main = ttk.Frame(self.window, padding=12)
        main.pack(fill=tk.BOTH, expand=True)

        txt = tk.Text(main, wrap=tk.WORD, font=("Consolas", 10))
        sb  = ttk.Scrollbar(main, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        txt.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        txt.insert("1.0", content)
        txt.config(state="disabled")

        ttk.Button(main, text="Cerrar", command=self.window.destroy).pack(pady=8)

# === Prueba manual ===
if __name__ == "__main__":
    root = tk.Tk(); root.withdraw()
    RelacionesWindow(root)
    root.mainloop()