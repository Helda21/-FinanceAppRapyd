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

from csv import writer
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import hashlib
import json
import os
import pyexcel as pe
from pathlib import Path
import sys  
import threading # Para que la UI no se congele mientras la IA piensa
# Add module path for dependencies
sys.path.insert(0, r'd:\Informes Python - Facturacion\Aplicativo Conciliaciones\Aplicacion')

from . import conciliacionTPV as cf
from . import conciliadorPA as cpPA
from .  import conciliadorCL as cpCL
from .  import conciliadorPE as cpPE
from .  import conciliadorAR as cpAR
from . import conciliadorMX as cpMX
from . import conciliadorCO as cpCO
from . import conciliadorBR as cpBR
import pandas as pd
import importlib
import sys, os
import re, os, json
from .gestion_relaciones import RelacionesWindow
from .executive_dashboard import ExecutiveDashboardWindow
from .executive_loader import ExecutiveLoaderWindow
from .TSP import ExecutiveLoaderWindowtsp
from . import conciliacionTPV as cf
from .asistente_ai import AsistenteConciliacion
# ================================================
# ESTILOS MODERNOS (UI)
# ================================================
class AppStyle:
    @staticmethod
    def apply(root):
        """Aplica tema Rapyd (degradado azul→morado→rosa + amarillo + blanco)"""
        style = ttk.Style(root)
        
        # 🎨 Paleta de colores Rapyd: Degradado azul→morado→rosa
        # Usamos el color base del degradado (morado-ish como representación)
        BG_MAIN = "#4a0a7c"      # Morado base para el degradado azul→morado→rosa
        BG_CARD = "#2d1b4e"      # Fondo más oscuro para tarjetas
        FG_PRIMARY = "#ffffff"   # Blanco puro para textos
        FG_SECONDARY = "#e0d5ff" # Blanco grisáceo muy claro
        
        # Colores Rapyd auténticos
        RAPYD_PURPLE = "#6b21a8"   # Morado Rapyd
        RAPYD_YELLOW = "#fcd34d"  # Amarillo vibrante Rapyd
        RAPYD_YELLOW_LIGHT = "#fde68a"  # Amarillo más claro
        SUCCESS = "#22c55e"      # Verde éxito
        WARNING = "#f59e0b"      # Naranja warning
        DANGER = "#ef4444"       # Rojo peligro
        
        # Tema base
        try:
            style.theme_use("clam")
        except Exception:
            pass
        
        root.configure(bg=BG_MAIN)
        
        # Tipografía global moderna
        style.configure(".", font=("Segoe UI", 9), background=BG_MAIN, foreground=FG_PRIMARY)
        
        # Frames - fondo morado + texto blanco
        style.configure("TFrame", background=BG_MAIN, relief="flat", borderwidth=0, foreground=FG_PRIMARY)
        style.configure("TLabelframe", background=BG_MAIN, foreground=FG_PRIMARY, relief="flat", borderwidth=1)
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground=FG_PRIMARY)
        
        # Card style (tarjeta moderna con borde sutil)
        style.configure(
            "Card.TFrame",
            background=BG_CARD,
            relief="flat",
            borderwidth=0,
            foreground=FG_PRIMARY
        )
        
        # ⚪ Labels con estilos - TODO EN BLANCO
        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 18, "bold"),
            foreground=RAPYD_YELLOW,  # Título en amarillo
            background=BG_MAIN
        )
        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 10),
            foreground=FG_SECONDARY,  # Blanco suave
            background=BG_MAIN
        )
        style.configure(
            "Body.TLabel",
            font=("Segoe UI", 9),
            foreground=FG_PRIMARY,  # Blanco puro
            background=BG_CARD
        )
        style.configure(
            "Muted.TLabel",
            font=("Segoe UI", 8),
            foreground=FG_SECONDARY,  # Blanco suave
            background=BG_MAIN
        )
        style.configure(
            "Success.TLabel",
            font=("Segoe UI", 9, "bold"),
            foreground=SUCCESS,
            background=BG_MAIN
        )
        style.configure(
            "Rapyd.TLabel",
            font=("Segoe UI", 10, "bold"),
            foreground=RAPYD_YELLOW,  # Amarillo para resaltes
            background=BG_MAIN
        )
        
        # Entries: bordes sutiles, texto blanco
        style.configure(
            "TEntry",
            padding=8,
            relief="solid",
            borderwidth=1,
            font=("Segoe UI", 9),
            foreground=FG_PRIMARY,
            background="#ffffff"
        )
        
        # 🟡 Botón primario (Rapyd Amarillo) - ACCIÓN PRINCIPAL
        style.configure(
            "Accent.TButton",
            padding=(14, 10),
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            foreground="#000000",
            background=RAPYD_YELLOW
        )
        style.map(
            "Accent.TButton",
            background=[
                ("disabled", "#e5e7eb"),
                ("pressed", "#f4d025"),
                ("active", RAPYD_YELLOW_LIGHT),
            ],
            foreground=[("disabled", "#9ca3af"), ("!disabled", "#000000")]
        )
        
        # 🟣 Botón secundario (Rapyd Púrpura claro)
        style.configure(
            "Action.TButton",
            padding=(14, 10),
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            foreground="white",
            background=RAPYD_PURPLE
        )
        style.map(
            "Action.TButton",
            background=[
                ("disabled", "#e5e7eb"),
                ("pressed", "#7c3aed"),
                ("active", "#a855f7"),
            ],
            foreground=[("disabled", "#9ca3af"), ("!disabled", "white")]
        )
        
        # Botón secundario (fondo morado claro)
        style.configure(
            "Secondary.TButton",
            padding=(14, 10),
            relief="flat",
            font=("Segoe UI", 9),
            foreground="#000000",
            background=RAPYD_YELLOW
        )
        style.map(
            "Secondary.TButton",
            background=[
                ("disabled", "#e5e7eb"),
                ("pressed", "#f4d025"),
                ("active", RAPYD_YELLOW_LIGHT),
            ],
            foreground=[("disabled", "#9ca3af"), ("!disabled", "#000000")]
        )
        
        # Botón de éxito
        style.configure(
            "Success.TButton",
            padding=(14, 10),
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            foreground="white",
            background=SUCCESS
        )
        style.map(
            "Success.TButton",
            background=[
                ("active", "#059669"),
                ("pressed", "#047857"),
            ]
        )
        
        # Botón de peligro
        style.configure(
            "Danger.TButton",
            padding=(14, 10),
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            foreground="white",
            background=DANGER
        )
        style.map(
            "Danger.TButton",
            background=[
                ("active", "#dc2626"),
                ("pressed", "#b91c1c"),
            ]
        )
        
        # Pestañas modernas con colores Rapyd
        style.configure(
            "TNotebook",
            background=BG_MAIN,
            borderwidth=0,
            relief="flat"
        )
        style.configure(
            "TNotebook.Tab",
            padding=(16, 10),
            font=("Segoe UI", 9),
            background="#e8eef7",
            foreground="#000000"
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_CARD)],
            foreground=[("selected", RAPYD_YELLOW)]
        )
        
        # Treeview para tablas con texto negro
        style.configure(
            "Treeview",
            font=("Segoe UI", 9),
            foreground="#000000",
            background="#ffffff",
            fieldbackground="#ffffff"
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            foreground="#000000",
            background="#e8eef7"
        )
        style.map(
            "Treeview",
            background=[("selected", "#0078d4")],
            foreground=[("selected", "#ffffff")]
        )

    @staticmethod
    def apply_bg_recursive(widget, bg_color="#4a0a7c"):
        """Aplica recursivamente el fondo morado a un widget y todos sus hijos"""
        try:
            if isinstance(widget, tk.Frame) or isinstance(widget, tk.Toplevel):
                widget.configure(bg=bg_color)
        except tk.TclError:
            pass
        
        # Aplicar a todos los widgets hijos
        for child in widget.winfo_children():
            AppStyle.apply_bg_recursive(child, bg_color)

# --- Auditoría (mini-blockchain + agente) ---
try:
    from .auditoria_hooks import (
        audit_resumen_hook,
        audit_tpv_hook,
        attach_audit_button,
        get_audit_ledger
    )
except Exception as _e_audit:
    print("[AUDITORIA] No se pudieron importar los hooks:", _e_audit)





def resource_path(relative_path):
    """Devuelve la ruta absoluta del recurso, compatible con PyInstaller o ejecución normal."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return os.path.join(meipass, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# Constantes
USERS_FILE = resource_path("users.json")
DEFAULT_ADMIN_CODE = "PayU2023"
SUPPORTED_FORMATS = [
    ("Todos los archivos soportados", "*.xlsx *.xls *.csv"),
    ("Archivos Excel modernos", "*.xlsx"),
    ("Archivos Excel antiguos", "*.xls"), 
    ("Archivos CSV", "*.csv"),
    ("Todos los archivos", "*.*")
]



# ================================================
# UTILIDADES DE AUTENTICACIÓN
# ================================================
class AuthManager:
    @staticmethod
    def initialize_users():
        """Inicializa el archivo de usuarios si no existe"""
        if not os.path.exists(USERS_FILE):
            default_users = {
                "admin": {
                    "password": AuthManager.hash_password("admin123"),
                    "email": "admin@payu.com"
                }
            }
            with open(USERS_FILE, 'w') as f:
                json.dump(default_users, f)

    @staticmethod
    def hash_password(password):
        """Encripta la contraseña usando SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def load_users():
        """Carga los usuarios desde el archivo JSON"""
        try:
            with open(USERS_FILE, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    @staticmethod
    def save_users(users):
        """Guarda los usuarios en el archivo JSON"""
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=4)

    @staticmethod
    def authenticate(username, password):
        """Autentica un usuario"""
        users = AuthManager.load_users()
        return (username in users and 
                users[username]["password"] == AuthManager.hash_password(password))

# ================================================
# UTILIDADES DE UI
# ================================================
class UIUtils:
    @staticmethod
    def center_window(window):
        """Centra una ventana en la pantalla"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')

    @staticmethod
    def load_logo(parent, size=(150, 80), row=0, column=0):
        """Muestra el logo RAPYD en texto blanco con estilo moderno"""
        try:
            # Crear un label con "RAPYD" en texto blanco y estilo moderno
            logo_label = tk.Label(
                parent, 
                text="Rapyd",
                font=("Montserrat ExtraBold Italic", 52, "bold"),
                fg="#ffffff",  # Blanco puro
                bg="#4a0a7c",  # Fondo morado
                pady=10,
                padx=20
            )
            logo_label.grid(row=row, column=column, pady=15)
            return logo_label
        except Exception as e:
            print(f"Error creando logo: {e}")
            fallback = tk.Label(
                parent, 
                text="RAPYD",
                font=("Arial", 20, "bold"),
                fg="#ffffff",
                bg="#4a0a7c"
            )
            fallback.grid(row=row, column=column, pady=15)
            return fallback

    @staticmethod
    def create_progress_window(parent, title="Procesando..."):
        """Crea una ventana de progreso estándar"""
        progress_window = tk.Toplevel(parent)
        progress_window.title(title)
        progress_window.geometry("400x150")
        progress_window.transient(parent)
        progress_window.grab_set()
        
        UIUtils.center_window(progress_window)
        
        tk.Label(progress_window, text="🔄 Procesando archivos...", 
                font=("Helvetica", 12)).pack(pady=20)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(pady=10, padx=40, fill='x')
        progress_bar.start()
        
        status_label = tk.Label(progress_window, text="Leyendo archivos...", 
                              font=("Helvetica", 10))
        status_label.pack(pady=10)
        
        return progress_window, status_label

# ================================================
# GESTORES DE ARCHIVOS
# ================================================
class FileManager:
    def __init__(self):
        self.rutas = {"ns": None, "bbdd": None, "lista_ar": None}
        self.archivos_info = {"ns": "", "bbdd": "", "lista_ar": ""} 

    def seleccionar_archivo(self, tipo, title_suffix=""):
        """Selecciona archivos con soporte universal"""
        ruta = filedialog.askopenfilename(
            title=f"Seleccionar archivo {tipo.upper()} {title_suffix}",
            filetypes=SUPPORTED_FORMATS
        )
        
        if ruta:
            try:
                info = cf.info_archivo(ruta)
                
                # Manejar valores nulos de forma segura
                extension = info.get('extension', 'Desconocido') or 'Desconocido'
                nombre = info.get('nombre', 'Sin nombre') or 'Sin nombre'
                tamaño_mb = info.get('tamaño_mb', 'N/A') or 'N/A'
                
                extension_info = {
                    '.csv': 'CSV',
                    '.xlsx': 'Excel moderno',
                    '.xls': 'Excel antiguo (97-2003)',
                    '.xlsm': 'Excel con macros', 
                    '.xlsb': 'Excel binario'
                }.get(extension, f"Archivo {extension}")
                
                archivo_info = (f"📁 {nombre}\n"
                            f"📊 Tipo: {extension_info}\n" 
                            f"💾 Tamaño: {tamaño_mb} MB")
                
                self.rutas[tipo] = ruta
                self.archivos_info[tipo] = archivo_info
                
                messagebox.showinfo("Archivo cargado", 
                                f"✅ {tipo.upper()} cargado exitosamente:\n\n{archivo_info}")
                return True
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al analizar el archivo:\n{str(e)}")
                return False
        return False

    def reset_archivos(self):
        """Resetea todos los archivos cargados"""
        self.rutas = {"ns": None, "bbdd": None, "lista_ar": None}
        self.archivos_info = {"ns": "", "bbdd": "", "lista_ar": ""}

    def archivos_listos(self, incluir_lista_ar=False):
        """Verifica si los archivos necesarios están cargados"""
        basic_ready = self.rutas["ns"] and self.rutas["bbdd"]
        if incluir_lista_ar:
            return basic_ready and self.rutas["lista_ar"]
        return basic_ready

# ================================================
# VENTANAS DE AUTENTICACIÓN
# ================================================
class LoginWindow:
    def __init__(self, root, on_login_success):
        self.root = root  # 👈 Esta es la ventana principal Tk()
        self.on_login_success = on_login_success
        
        # Definir atributos explícitamente
        self.user_entry = None
        self.pass_entry = None
        
        self.setup_ui()

    def setup_ui(self):
        self.root.title("PayU - Autenticación")
        self.root.geometry("400x500")
        self.root.minsize(350, 450)

        # Fondo principal morado Rapyd
        self.root.configure(bg="#4a0a7c")

        # Configuración del grid
        for i in range(6):
            self.root.grid_rowconfigure(i, weight=1 if i in [0, 5] else 0)
        self.root.grid_columnconfigure(0, weight=1)

        # Logo
        UIUtils.load_logo(self.root, row=0, column=0)

        # Título bonito
        titulo = ttk.Label(self.root, text="Bienvenido a FinanceApp", style="Title.TLabel")
        titulo.grid(row=1, column=0, pady=(0, 5))

        subtitulo = ttk.Label(self.root, text="Inicia sesión con tu usuario corporativo", style="Subtitle.TLabel")
        subtitulo.grid(row=2, column=0, pady=(0, 10))

        # Frame de login como tarjeta
        self._create_login_frame()

        # Botones adicionales
        self._create_action_buttons()

        # Footer
        ttk.Label(self.root, text="Versión 4.0 - Rapyd LATAM", style="Muted.TLabel").grid(row=5, column=0, pady=10)

        # Aplicar fondo morado recursivamente a toda la ventana
        AppStyle.apply_bg_recursive(self.root, "#4a0a7c")

        UIUtils.center_window(self.root)

    def _create_login_frame(self):
        """Crea el frame de login con estilos modernos"""
        # Frame transparente (sin Card.TFrame) para que el fondo morado sea visible
        login_frame = tk.Frame(self.root, bg="#4a0a7c")
        login_frame.grid(row=3, column=0, pady=20, padx=60, sticky="ew")
        login_frame.grid_columnconfigure(1, weight=1)

        # Label de usuario en blanco
        user_label = tk.Label(login_frame, text="Usuario:", fg="#ffffff", bg="#4a0a7c", font=("Segoe UI", 10))
        user_label.grid(row=0, column=0, pady=12, sticky="e", padx=(0, 15))
        
        # Entry con fondo blanco y texto negro
        self.user_entry = tk.Entry(login_frame, width=30, bg="#ffffff", fg="#000000", font=("Segoe UI", 10))
        self.user_entry.grid(row=0, column=1, padx=0, pady=12, sticky="ew")

        # Label de contraseña en blanco
        pass_label = tk.Label(login_frame, text="Contraseña:", fg="#ffffff", bg="#4a0a7c", font=("Segoe UI", 10))
        pass_label.grid(row=1, column=0, pady=12, sticky="e", padx=(0, 15))
        
        # Entry contraseña con fondo blanco y texto negro
        self.pass_entry = tk.Entry(login_frame, show="•", width=30, bg="#ffffff", fg="#000000", font=("Segoe UI", 10))
        self.pass_entry.grid(row=1, column=1, padx=0, pady=12, sticky="ew")

        # Botón Ingresar
        ttk.Button(login_frame, text="🔓 Ingresar", style="Accent.TButton", command=self.login).grid(
            row=2, column=0, columnspan=2, pady=(25, 10), sticky="ew"
        )
        
        
    def _create_action_buttons(self):
        """Crea los botones de acción con estilo moderno"""
        buttons_frame = ttk.Frame(self.root, style="TFrame")
        buttons_frame.grid(row=4, column=0, pady=15, sticky="ew", padx=60)
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)

        ttk.Button(
            buttons_frame,
            text="🔑 Cambiar Contraseña",
            style="Secondary.TButton",
            command=self.open_change_password
        ).grid(row=0, column=0, padx=8, sticky="ew")

        ttk.Button(
            buttons_frame,
            text="❓ Recuperar Acceso",
            style="Secondary.TButton",
            command=self.open_recover_password
        ).grid(row=0, column=1, padx=8, sticky="ew")

    def login(self):
        username = self.user_entry.get()
        password = self.pass_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Por favor ingrese usuario y contraseña")
            return

        if AuthManager.authenticate(username, password):
            messagebox.showinfo("Éxito", f"Bienvenido, {username}!")
            self.root.destroy()
            self.on_login_success()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    def open_change_password(self):
        ChangePasswordWindow(self.root)

    def open_recover_password(self):
        RecoverPasswordWindow(self.root)

class ChangePasswordWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Recuperar Contraseña")
        self.window.geometry("400x350")
        
        # Crear los entries directamente
        self.user_entry = ttk.Entry()
        self.email_entry = ttk.Entry()
        self.code_entry = ttk.Entry()
        self.new_pass_entry = ttk.Entry(show="*")
        self.confirm_pass_entry = ttk.Entry(show="*")
        
        self.setup_ui()

    def setup_ui(self):
        # Configuración del grid
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_rowconfigure(4, weight=1)
        self.window.grid_columnconfigure(0, weight=1)
        
        # Fondo morado
        self.window.configure(bg="#4a0a7c")
        
        # Logo pequeño - usar self.window
        UIUtils.load_logo(self.window, size=(100, 50), row=0, column=0) # 👈 Cambiado

        # Frame de recuperación
        recover_frame = tk.LabelFrame(self.window, text="Recuperar Contraseña", 
                                     font=("Helvetica", 10, "bold"),
                                     bg="#4a0a7c", fg="#ffffff")
        recover_frame.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        recover_frame.grid_columnconfigure(1, weight=1)
        
        # Usar los entries ya creados
        fields = [
            ("Usuario:", self.user_entry),
            ("Email registrado:", self.email_entry),
            ("Código de recuperación:", self.code_entry),
            ("Nueva Contraseña:", self.new_pass_entry),
            ("Confirmar Nueva:", self.confirm_pass_entry)
        ]
        
        for i, (label_text, entry_widget) in enumerate(fields):
            tk.Label(recover_frame, text=label_text).grid(row=i, column=0, padx=5, pady=5, sticky="e")
            entry_widget.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
        
        # Información del código
        tk.Label(self.window, text="Contacte al administrador para obtener el código", 
                font=("Helvetica", 8), fg="gray").grid(row=2, column=0, pady=5)
        
        # Botones
        buttons_frame = tk.Frame(self.window)
        buttons_frame.grid(row=3, column=0, pady=10, sticky="ew")
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(buttons_frame, text="Recuperar", style="Accent.TButton", command=self.recover_password).grid(
            row=0, column=0, padx=5, sticky="ew")
        ttk.Button(buttons_frame, text="Cancelar", style="Accent.TButton", command=self.window.destroy).grid(
            row=0, column=1, padx=5, sticky="ew")
        
        # Aplicar fondo morado recursivamente a toda la ventana ChangePassword
        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")
        
        UIUtils.center_window(self.window)

    def recover_password(self):
        # Ahora podemos acceder directamente porque los entries están inicializados
        username = self.user_entry.get()
        email = self.email_entry.get()
        recovery_code = self.code_entry.get()
        new_pass = self.new_pass_entry.get()
        confirm_pass = self.confirm_pass_entry.get()

        if not all([username, email, recovery_code, new_pass, confirm_pass]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        if new_pass != confirm_pass:
            messagebox.showerror("Error", "Las nuevas contraseñas no coinciden")
            return

        if recovery_code != DEFAULT_ADMIN_CODE:
            messagebox.showerror("Error", "Código de recuperación incorrecto")
            return

        users = AuthManager.load_users()
        if username not in users:
            messagebox.showerror("Error", "Usuario no encontrado")
            return

        if users[username]["email"].lower() != email.lower():
            messagebox.showerror("Error", "El email no coincide con el registrado")
            return

        users[username]["password"] = AuthManager.hash_password(new_pass)
        AuthManager.save_users(users)
        messagebox.showinfo("Éxito", "Contraseña restablecida exitosamente")
        self.window.destroy()

class RecoverPasswordWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Recuperar Contraseña")
        self.window.geometry("400x350")
        
        # Crear los entries directamente - SIN type hints, SIN None
        self.user_entry = ttk.Entry()
        self.email_entry = ttk.Entry()
        self.code_entry = ttk.Entry()
        self.new_pass_entry = ttk.Entry(show="*")
        self.confirm_pass_entry = ttk.Entry(show="*")
        
        self.setup_ui()

    def setup_ui(self):
        # Configuración del grid
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_rowconfigure(5, weight=1)
        self.window.grid_columnconfigure(0, weight=1)
        
        # Logo pequeño
        UIUtils.load_logo(self.window, size=(100, 50), row=0, column=0)

        # Frame de recuperación
        recover_frame = tk.LabelFrame(self.window, text="Recuperar Contraseña", 
                                     font=("Helvetica", 10, "bold"))
        recover_frame.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        recover_frame.grid_columnconfigure(1, weight=1)
        
        # Usar los entries ya creados - sin setattr
        fields = [
            ("Usuario:", self.user_entry),
            ("Email registrado:", self.email_entry),
            ("Código de recuperación:", self.code_entry),
            ("Nueva Contraseña:", self.new_pass_entry),
            ("Confirmar Nueva:", self.confirm_pass_entry)
        ]
        
        for i, (label_text, entry_widget) in enumerate(fields):
            tk.Label(recover_frame, text=label_text).grid(row=i, column=0, padx=5, pady=5, sticky="e")
            entry_widget.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
        
        # Información del código
        tk.Label(self.window, text="Contacte al administrador para obtener el código", 
                font=("Helvetica", 8), fg="white", bg="#4a0a7c").grid(row=2, column=0, pady=5)
        
        # Botones
        buttons_frame = tk.Frame(self.window, bg="#4a0a7c")
        buttons_frame.grid(row=3, column=0, pady=10, sticky="ew")
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(buttons_frame, text="Recuperar", style="Accent.TButton", command=self.recover_password).grid(
            row=0, column=0, padx=5, sticky="ew")
        ttk.Button(buttons_frame, text="Cancelar", style="Accent.TButton", command=self.window.destroy).grid(
            row=0, column=1, padx=5, sticky="ew")
        
        # Aplicar fondo morado recursivamente a RecoverPasswordWindow
        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")
        
        UIUtils.center_window(self.window)

    def recover_password(self):
        # Ahora podemos acceder directamente porque los entries están inicializados
        username = self.user_entry.get()
        email = self.email_entry.get()
        recovery_code = self.code_entry.get()
        new_pass = self.new_pass_entry.get()
        confirm_pass = self.confirm_pass_entry.get()

        if not all([username, email, recovery_code, new_pass, confirm_pass]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        if new_pass != confirm_pass:
            messagebox.showerror("Error", "Las nuevas contraseñas no coinciden")
            return

        if recovery_code != DEFAULT_ADMIN_CODE:
            messagebox.showerror("Error", "Código de recuperación incorrecto")
            return

        users = AuthManager.load_users()
        if username not in users:
            messagebox.showerror("Error", "Usuario no encontrado")
            return

        if users[username]["email"].lower() != email.lower():
            messagebox.showerror("Error", "El email no coincide con el registrado")
            return

        users[username]["password"] = AuthManager.hash_password(new_pass)
        AuthManager.save_users(users)
        messagebox.showinfo("Éxito", "Contraseña restablecida exitosamente")
        self.window.destroy()

    def recover_password(self):
        # Verificar que los entries estén inicializados
        if not all([self.user_entry, self.email_entry, self.code_entry, self.new_pass_entry, self.confirm_pass_entry]):
            messagebox.showerror("Error", "Error de inicialización del formulario")
            return

        # Obtener valores de forma segura
        username = self.user_entry.get() if self.user_entry else ""
        email = self.email_entry.get() if self.email_entry else ""
        recovery_code = self.code_entry.get() if self.code_entry else ""
        new_pass = self.new_pass_entry.get() if self.new_pass_entry else ""
        confirm_pass = self.confirm_pass_entry.get() if self.confirm_pass_entry else ""

        if not all([username, email, recovery_code, new_pass, confirm_pass]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        if new_pass != confirm_pass:
            messagebox.showerror("Error", "Las nuevas contraseñas no coinciden")
            return

        if recovery_code != DEFAULT_ADMIN_CODE:
            messagebox.showerror("Error", "Código de recuperación incorrecto")
            return

        users = AuthManager.load_users()
        if username not in users:
            messagebox.showerror("Error", "Usuario no encontrado")
            return

        if users[username]["email"].lower() != email.lower():
            messagebox.showerror("Error", "El email no coincide con el registrado")
            return

        users[username]["password"] = AuthManager.hash_password(new_pass)
        AuthManager.save_users(users)
        messagebox.showinfo("Éxito", "Contraseña restablecida exitosamente")
        self.window.destroy()

# ================================================
# APLICACIÓN PRINCIPAL
# ================================================
class ConciliadorApp:
    def __init__(self, root):
        root.app = self  
        self.root = root
        self.file_manager = FileManager()
        self.setup_main_ui()
    def setup_main_ui(self):
        """Configura la interfaz principal"""
        self.root.title("Conciliador LATAM - Universal")
        self.root.geometry("500x700")
        self.root.minsize(400, 550)
        
        # Fondo morado
        self.root.configure(bg="#4a0a7c")
        
        # Configurar grid principal
        self.root.grid_rowconfigure(0, weight=0)  # Logo
        self.root.grid_rowconfigure(1, weight=0)  # Título
        self.root.grid_rowconfigure(2, weight=0)  # Info formatos
        self.root.grid_rowconfigure(3, weight=1)  # Botones países
        self.root.grid_columnconfigure(0, weight=1)
        
        # Componentes UI
        UIUtils.load_logo(self.root, row=0, column=0)
        self._create_title_section()
        self._create_info_section()
        self._create_countries_section()
        
        # Aplicar fondo morado recursivamente
        AppStyle.apply_bg_recursive(self.root, "#4a0a7c")

    def _create_title_section(self):
        """Crea la sección del título"""
        titulo_frame = tk.Frame(self.root, bg="#4a0a7c")
        titulo_frame.grid(row=1, column=0, pady=10, sticky="ew")
        
        tk.Label(titulo_frame, text="Rapyd - Conciliador LATAM", 
                font=("Helvetica", 24, "bold"), fg="#ffffff", bg="#4a0a7c").pack()
        
        tk.Label(titulo_frame, text="🚀 Con soporte universal de archivos", 
                font=("Helvetica", 10, "italic"), fg="#fcd34d", bg="#4a0a7c").pack()

    def _create_info_section(self):
        """Crea la sección informativa"""
        info_frame = tk.Frame(self.root, bg="#4a0a7c")
        info_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
        
        tk.Label(info_frame, text="📋 FORMATOS SOPORTADOS", 
                font=("Helvetica", 11, "bold"), fg="#fcd34d", bg="#4a0a7c").pack(pady=(10, 5))
        
        tk.Label(info_frame, text="• CSV: Separadores automáticos (,;|\\t) • Codificación inteligente", 
                font=("Helvetica", 9), fg="#ffffff", bg="#4a0a7c").pack()
        
        tk.Label(info_frame, text="• Excel: .xlsx (moderno) • .xls (97-2003) • .xlsm/.xlsb", 
                font=("Helvetica", 9), fg="#ffffff", bg="#4a0a7c").pack(pady=(0, 10))

    def _create_countries_section(self):
        """Crea la sección de países"""
        # Contenedor para hacer la sección responsive
        container = tk.Frame(self.root, bg="#4a0a7c")
        container.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=20, pady=10)

        # Hacer que la fila/columna del root y del contenedor sean expandibles
        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Canvas y scrollbar dentro del contenedor
        canvas = tk.Canvas(container, bg="#4a0a7c", highlightthickness=0)
        scrollbar_main = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#4a0a7c")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # Crear ventana en el canvas y mantener su ancho sincronizado con el canvas
        window_id = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        def _on_canvas_config(e):
            canvas.itemconfig(window_id, width=e.width)

        canvas.bind("<Configure>", _on_canvas_config)
        canvas.configure(yscrollcommand=scrollbar_main.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar_main.grid(row=0, column=1, sticky="ns")

    def _create_countries_section(self):
        """Crea la sección de países"""
        # Contenedor para hacer la sección responsive
        container = tk.Frame(self.root, bg="#4a0a7c")
        container.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=20, pady=10)

        # Hacer que la fila/columna del root y del contenedor sean expandibles
        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Canvas y scrollbar dentro del contenedor
        canvas = tk.Canvas(container, bg="#4a0a7c", highlightthickness=0)
        scrollbar_main = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#4a0a7c")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # Crear ventana en el canvas y mantener su ancho sincronizado con el canvas
        window_id = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        def _on_canvas_config(e):
            canvas.itemconfig(window_id, width=e.width)

        canvas.bind("<Configure>", _on_canvas_config)
        canvas.configure(yscrollcommand=scrollbar_main.set)

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar_main.grid(row=0, column=1, sticky="ns")

        ttk.Button(scrollable_frame,
              text="⚙️ Gestionar Medios de Pago",
              command=self.abrir_gestor_medios_pago,
              style='Accent.TButton').grid(row=0, column=0, pady=10, padx=10, sticky="ew")
        
        ttk.Button(
                scrollable_frame,
                text="📊 Executive Analytics (Lider)",
                command=lambda: ExecutiveLoaderWindow(self.root),
                style="Action.TButton"
            ).grid(row=1, column=0, pady=10, padx=10, sticky="ew")

        ttk.Button(
            scrollable_frame,
            text="📊 Conciliacion TSP",
            command=lambda: ExecutiveLoaderWindowtsp(self.root),
            style="Action.TButton"
        ).grid(row=2, column=0, pady=10, padx=10, sticky="ew")
        
        scrollable_frame.grid_columnconfigure(0, weight=1)
        
        # Separador visual
        ttk.Separator(scrollable_frame, orient='horizontal').grid(row=3, column=0, sticky="ew", pady=10)

        # Botones de países (empiezan en row=2)
        paises = ["AR", "PE", "CO", "BR", "CL", "MX", "PA"]
        for i, pais in enumerate(paises):
            text = f"🇵🇪 Conciliación PSP {pais} (con conversión USD)" if pais == "PE" else f"🌎 Conciliación PSP {pais}"
            btn = ttk.Button(scrollable_frame, text=text, style="Accent.TButton",
                           command=lambda p=pais: self.abrir_ventana_pais(p))
            btn.grid(row=i+4, column=0, pady=5, padx=10, sticky="ew")

        # Binding para scroll con mouse wheel
        def _on_mousewheel(event):
            scrollable_frame.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)


    def abrir_ventana_pais(self, pais):
        """Abre la ventana de selección para un país"""
        ConciliationSelector(self.root, pais)

    def abrir_gestor_medios_pago(self):
        """Abre la ventana de gestión de medios de pago"""
        try:
            GestorMediosPagoWindow(self.root)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el gestor de medios de pago:\n{str(e)}")
            print(f"Error detallado: {e}")

# ================================================
# SELECTOR DE TIPO DE CONCILIACIÓN
# ================================================
class ConciliationSelector:
    def __init__(self, parent, pais):
        self.parent = parent
        self.pais = pais
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def setup_ui(self):
        """Configura la interfaz del selector"""
        self.window.title(f"Conciliaciones PSP - {self.pais}")
        self.window.geometry("250x200")
        self.window.minsize(200, 180)
        
        # Fondo morado
        self.window.configure(bg="#4a0a7c")
        if self.pais == "PA":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )
        elif self.pais == "CL":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )
        elif self.pais == "PE":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )    
        elif self.pais == "AR":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )          

        elif self.pais == "BR":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )
        elif self.pais == "CO":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )
        elif self.pais == "MX":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos,
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )                      
        else:
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=lambda: messagebox.showinfo(
                    "Info: Funcionalidad en desarrollo",
                    f"La conciliación de ingresos para {self.pais} aún no está disponible."
                ),
                bg="#fcd34d",
                fg="#000000",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                pady=10
            )
        
        btn_ingresos.pack(pady=10, padx=20, fill=tk.X)
        
        btn_tpv = tk.Button(
            self.window,
            text="Conciliación TPV",
            command=self.abrir_tpv,
            bg="#fcd34d",
            fg="#000000",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            pady=10
        )
        btn_tpv.pack(pady=10, padx=20, fill=tk.X)
        
        btn_volver = tk.Button(
            self.window,
            text="Volver Atrás",
            command=self.window.destroy,
            bg="#fcd34d",
            fg="#000000",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            pady=10
        )
        btn_volver.pack(pady=10, padx=20, fill=tk.X)
        
        # Aplicar fondo morado recursivamente
        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")

    def abrir_tpv(self):
        self.window.destroy()

                # CORRECCIÓN: Usar self.parent directamente (que es el root/tk.Tk)
                # No extraigas .app aquí, porque Toplevel necesita el widget gráfico, no la lógica.
        tk_root = self.parent 

        if self.pais == "PE":
                  # Pasamos el root gráfico
            TasaInputWindow(tk_root, self.pais, ingresos=False)
        else:
              # Pasamos el root gráfico
            ResultWindowTPV(tk_root, self.pais)

            

    def abrir_ingresos(self):
        """Abre la ventana de conciliación de ingresos"""
        self.window.destroy()
        if self.pais == "PE":
            TasaInputWindow(self.parent, self.pais, ingresos=True)
        else:
            # ✅ Crear instancia con todos los argumentos requeridos
            # Inicializar resumen vacío y archivos_info vacío
            resumen_vacio = {
                'medios_pago': pd.DataFrame(),
                'cuentas_contables': pd.DataFrame(),
                'conciliacion_concepto': pd.DataFrame(),
                'bbdd_clasificado': pd.DataFrame(),
                'netsuite_procesado': pd.DataFrame()
            }
            archivos_info_vacio = {'ns': '', 'bbdd': '', 'lista_ar': ''}
            
            IngresosWindow(self.parent, resumen_vacio, self.pais, archivos_info_vacio)

# ================================================
# VENTANA DE ENTRADA DE TASA (PERÚ)
# ================================================
class TasaInputWindow:
    def __init__(self, parent, pais, ingresos=False):
        self.parent = parent
        self.pais = pais
        self.ingresos = ingresos  # flag: True → Ingresos, False → TPV
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def setup_ui(self):
        self.window.title("Tasa para Perú")
        self.window.geometry("350x180")
        self.window.minsize(300, 150)
        
        tk.Label(self.window, text="Ingrese la tasa de conversión (ej. 3.85):", 
                 font=("Helvetica", 10)).grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        
        self.entrada = ttk.Entry(self.window, font=("Helvetica", 10))
        self.entrada.grid(row=2, column=0, pady=5, padx=20, sticky="ew")
        
        frame_botones = tk.Frame(self.window)
        frame_botones.grid(row=3, column=0, pady=15, padx=20, sticky="ew")
        frame_botones.grid_columnconfigure(0, weight=1)
        frame_botones.grid_columnconfigure(1, weight=1)
        
        ttk.Button(frame_botones, text="✅ Confirmar", style="Accent.TButton", command=self.confirmar).grid(
                  row=0, column=0, padx=5, sticky="ew")
        ttk.Button(frame_botones, text="❌ Cancelar", style="Accent.TButton", command=self.window.destroy).grid(
                  row=0, column=1, padx=5, sticky="ew")

    def confirmar(self):
        try:
            tasa = float(self.entrada.get())  # 👈 aquí se captura la tasa digitada
            self.window.destroy()
            if self.ingresos:
                IngresosWindow(self.parent, self.pais, tasa)
            else:
                ResultWindowTPV(self.parent, self.pais, tasa)
        except ValueError:
            messagebox.showerror("Error", "❌ Tasa inválida. Debe ser un número.")

# ================================================
# VENTANA PRINCIPAL DE CONCILIACIÓN TPV
# ================================================
class VentanaChatIA:
    def __init__(self, parent, resumen_data):
        self.window = tk.Toplevel(parent)
        self.window.title("🤖 Asistente IA Local (Ollama)")
        self.window.geometry("500x600")
        self.window.configure(bg="#2d1b4e") 
        
        self.resumen_data = resumen_data
        
        # YA NO PEDIMOS API KEY PORQUE ES LOCAL
        self.setup_ui()
        self.inicializar_asistente()

    def setup_ui(self):
        # Área de historial de chat
        self.chat_history = tk.Text(self.window, bg="#1e1e1e", fg="#ffffff", 
                                   font=("Segoe UI", 10), wrap=tk.WORD, state='disabled')
        self.chat_history.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Tags para colores
        self.chat_history.tag_config("user", foreground="#fcd34d", justify='right') 
        self.chat_history.tag_config("bot", foreground="#ffffff", justify='left')
        self.chat_history.tag_config("system", foreground="#aaaaaa", font=("Segoe UI", 9, "italic"))

        # Frame inferior para entrada
        input_frame = tk.Frame(self.window, bg="#2d1b4e")
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.entry_msg = tk.Entry(input_frame, font=("Segoe UI", 11))
        self.entry_msg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.entry_msg.bind("<Return>", self.enviar_mensaje)
        
        btn_send = tk.Button(input_frame, text="Enviar 🚀", bg="#6b21a8", fg="white",
                            command=self.enviar_mensaje)
        btn_send.pack(side=tk.RIGHT)

    def inicializar_asistente(self):
        self.mostrar_mensaje("Sistema", "Conectando con FinanceIA (IA Local)...", "system")
        
        def _init():
            try:
                # Inicializamos SIN api_key
                self.asistente = AsistenteConciliacion() 
                self.asistente.preparar_contexto(self.resumen_data)
                
                msg_bienvenida = "¡Hola! Soy tu IA Local. Ya he leído los datos de la conciliación y los he guardado en mi memoria. ¿Qué quieres saber?"
                self.window.after(0, lambda: self.mostrar_mensaje("IA", msg_bienvenida, "bot"))
            except Exception as e:
                error_str = str(e)
                self.window.after(0, lambda: self.mostrar_mensaje("Sistema", f"Error: {error_str}", "system"))

        threading.Thread(target=_init, daemon=True).start()

    def enviar_mensaje(self, event=None):
        msg = self.entry_msg.get()
        if not msg: return
        
        self.mostrar_mensaje("Tú", msg, "user")
        self.entry_msg.delete(0, tk.END)
        
        def _ask():
            # Llamada al método que ya modificaste en asistente_ai.py
            respuesta = self.asistente.enviar_mensaje(msg)
            self.window.after(0, lambda: self.mostrar_mensaje("IA", respuesta, "bot"))
            
        threading.Thread(target=_ask, daemon=True).start()

    def mostrar_mensaje(self, sender, msg, tag):
        self.chat_history.config(state='normal')
        self.chat_history.insert(tk.END, f"\n{sender}: {msg}\n", tag)
        self.chat_history.see(tk.END)
        self.chat_history.config(state='disabled')

class ResultWindowTPV:
    def __init__(self, parent, pais, tasa_conversion=None):
            self.parent = parent
            self.pais = pais
            self.tasa_conversion = tasa_conversion
            
            # CORRECCIÓN: Acceder al file_manager a través del atributo .app que guardaste en root
            if hasattr(self.parent, 'app'):
                self.file_manager = self.parent.app.file_manager
            else:
                # Fallback por si acaso
                self.file_manager = getattr(self.parent, 'file_manager', None)
                
            self.window = tk.Toplevel(parent) # Ahora parent es tk.Tk, esto funcionará
            self.setup_ui()

    def setup_ui(self):
        """Configura la interfaz principal de conciliación"""
        self.window.title(f"Conciliación PSP - {self.pais}")
        self.window.geometry("600x800")
        self.window.minsize(400, 600)
        
        # Fondo morado
        self.window.configure(bg="#4a0a7c")
        
        # Configurar grid principal
        self.window.grid_rowconfigure(0, weight=0)  # Header
        self.window.grid_rowconfigure(1, weight=0)  # Tasa conversion
        self.window.grid_rowconfigure(2, weight=0)  # Info formatos
        self.window.grid_rowconfigure(3, weight=1)  # Botones archivos
        self.window.grid_rowconfigure(4, weight=0)  # Botón lista AR
        self.window.grid_rowconfigure(5, weight=1)  # Botones acciones
        self.window.grid_rowconfigure(6, weight=0)  # Status info
        self.window.grid_rowconfigure(7, weight=0)  # Boton volver
        self.window.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_format_info()
        self._create_file_buttons()
        self._create_status_frame()
        self._create_action_buttons()

    def _create_header(self):
        """Crea el header de la ventana"""
        header_label = ttk.Label(self.window, text=f"Conciliación para {self.pais}", style="Title.TLabel")
        header_label.grid(row=0, column=0, pady=10, padx=20, sticky="ew")

        if self.pais == "PE" and self.tasa_conversion:
            tasa_label = tk.Label(self.window, text=f"Tasa de conversión aplicada: {self.tasa_conversion}", 
                                fg="blue", font=("Helvetica", 10))
            tasa_label.grid(row=1, column=0, pady=5, padx=20, sticky="ew")

    def _create_format_info(self):
        """Crea la información sobre formatos soportados"""
        # Usar tarjeta (Card) para el cuadro de formatos
        formatos_frame = ttk.Frame(self.window, style="Card.TFrame")
        formatos_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
        formatos_frame.grid_columnconfigure(0, weight=1)

        formatos_label = ttk.Label(formatos_frame,
                                   text="✅ Formatos soportados: CSV, Excel .xlsx (moderno), Excel .xls (97-2003)",
                                   style="Rapyd.TLabel",
                                   anchor="center")
        formatos_label.grid(row=0, column=0, pady=8, padx=8, sticky="ew")

        formatos_detail = ttk.Label(formatos_frame,
                                    text="• CSV: Detección automática de separadores (,;|\\t) y codificación\n• Excel: Soporte completo para versiones antiguas y modernas",
                                    style="Subtitle.TLabel",
                                    justify=tk.LEFT)
        formatos_detail.grid(row=1, column=0, pady=(0, 8), padx=12, sticky="ew")

    def _create_file_buttons(self):
        """Crea los botones para cargar archivos"""
        # Mantener fondo morado y permitir expansión
        frame_botones_archivos = ttk.Frame(self.window, style="TFrame")
        frame_botones_archivos.grid(row=3, column=0, pady=20, padx=20, sticky="ew")
        frame_botones_archivos.grid_columnconfigure(0, weight=1)
        
        ttk.Button(frame_botones_archivos, text="📁 Cargar archivo NetSuite (CSV/Excel)", style="Accent.TButton",
                  command=lambda: self._seleccionar_archivo("ns")).grid(
                  row=0, column=0, pady=5, sticky="ew")
        
        ttk.Button(frame_botones_archivos, text="📊 Cargar archivo BBDD (CSV/Excel)", style="Accent.TButton",
                  command=lambda: self._seleccionar_archivo("bbdd")).grid(
                  row=1, column=0, pady=5, sticky="ew")
        
        # Botón especial para lista de pagadores AR
        if self.pais == "AR":
            ttk.Button(self.window, text="📝 Cargar lista de pagadores AR (CSV/Excel)", style="Accent.TButton",
                      command=self._seleccionar_lista_ar).grid(
                      row=4, column=0, pady=5, padx=20, sticky="ew")

    def _create_status_frame(self):
        """Crea el frame de estado de archivos"""
        # Usar tarjeta para el estado (fondo oscuro con texto claro)
        self.status_frame = ttk.Frame(self.window, style="Card.TFrame")
        self.status_frame.grid(row=6, column=0, pady=15, padx=20, sticky="ew")
        self.status_frame.grid_columnconfigure(0, weight=1)
        self.status_frame.grid_columnconfigure(1, weight=1)

        # Labels para mostrar información de archivos (usar estilo Body para fondo Card)
        self.status_ns_label = ttk.Label(self.status_frame, text="NetSuite: No cargado",
                                         style="Body.TLabel", foreground="#ff4444", anchor="w")
        self.status_ns_label.grid(row=0, column=0, padx=10, pady=6, sticky="w")

        self.status_bbdd_label = ttk.Label(self.status_frame, text="BBDD: No cargado",
                                           style="Body.TLabel", foreground="#ff4444", anchor="w")
        self.status_bbdd_label.grid(row=0, column=1, padx=10, pady=6, sticky="w")

        # Label para lista AR
        self.status_lista_ar_label = ttk.Label(self.status_frame, text="Lista AR: No cargada",
                                               style="Body.TLabel", foreground="#ff4444", anchor="w")
        if self.pais == "AR":
            self.status_lista_ar_label.grid(row=1, column=0, padx=10, pady=6, sticky="w")

    def _create_action_buttons(self):
        """Crea los botones de acción"""
        frame_botones_acciones = tk.Frame(self.window)
        frame_botones_acciones.grid(row=5, column=0, pady=20, padx=20, sticky="ew")
        frame_botones_acciones.grid_columnconfigure(0, weight=1)
        frame_botones_acciones.grid_columnconfigure(1, weight=1)
        
        ttk.Button(frame_botones_acciones, text="🔄 Conciliar", style="Accent.TButton",
                command=self.conciliar).grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        
        ttk.Button(frame_botones_acciones, text="🗑️ Resetear archivos", style="Accent.TButton",
                command=self.resetear_archivos).grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        
        # 👉 BOTÓN DE GESTIÓN CON MANEJO DE ERRORES
        try:
            ttk.Button(frame_botones_acciones, text="⚙️ Gestionar Relaciones", style="Accent.TButton",
                    command=self.abrir_gestionar_relaciones).grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        except Exception as e:
            print(f"⚠️ Error creando botón de gestión: {e}")
        
        ttk.Button(self.window, text="⬅️ Volver al inicio", style="Accent.TButton",
                command=self.window.destroy).grid(row=7, column=0, pady=15, padx=20, sticky="ew")
        
        # Aplicar fondo morado recursivamente a toda la ventana
        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")

    def abrir_gestionar_relaciones(self):
        """Abre la ventana de gestión de relaciones de forma segura"""
        try:
            RelacionesWindow(self.window)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la gestión de relaciones:\n{str(e)}")
            print(f"Error detallado: {e}")

    def _seleccionar_archivo(self, tipo):
        """Selecciona un archivo y actualiza el estado"""
        if self.file_manager.seleccionar_archivo(tipo):
            self._actualizar_status()

    def _seleccionar_lista_ar(self):
        """Selecciona el archivo de lista de pagadores para AR"""
        ruta = filedialog.askopenfilename(
            title="Seleccionar lista de pagadores AR",
            filetypes=SUPPORTED_FORMATS
        )
        
        if ruta:
            try:
                temp_df = cf.leer_archivo_universal(ruta)
                if 'cuenta_id' not in temp_df.columns:
                    messagebox.showerror("Error", "El archivo debe contener una columna llamada 'cuenta_id'")
                    return
                
                info = cf.info_archivo(ruta)
                
                # Manejar valores nulos de forma segura
                extension = info.get('extension', 'Desconocido') or 'Desconocido'
                nombre = info.get('nombre', 'Sin nombre') or 'Sin nombre'
                tamaño_mb = info.get('tamaño_mb', 'N/A') or 'N/A'
                
                archivo_info = (f"📁 {nombre}\n"
                            f"📊 Tipo: {extension}\n"
                            f"💾 Tamaño: {tamaño_mb} MB\n"
                            f"📝 Registros: {len(temp_df)}")
                
                self.file_manager.rutas["lista_ar"] = ruta
                self.file_manager.archivos_info["lista_ar"] = archivo_info
                self._actualizar_status()
                
                messagebox.showinfo("Lista AR cargada", 
                                f"✅ Lista de pagadores AR cargada exitosamente:\n\n{archivo_info}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al analizar el archivo:\n{str(e)}")

    def _actualizar_status(self):
        """Actualiza la información visual de los archivos cargados"""

        # NetSuite
        if self.file_manager.rutas["ns"]:
            self.status_ns_label.config(
                text=f"NetSuite: ✅ Cargado\n{self.file_manager.archivos_info['ns']}"
            )
        else:
            self.status_ns_label.config(
                text="NetSuite: ❌ No cargado"
            )

        # BBDD
        if self.file_manager.rutas["bbdd"]:
            self.status_bbdd_label.config(
                text=f"BBDD: ✅ Cargado\n{self.file_manager.archivos_info['bbdd']}"
            )
        else:
            self.status_bbdd_label.config(
                text="BBDD: ❌ No cargado"
            )

        # Lista AR (solo AR)
        if self.pais == "AR":
            if self.file_manager.rutas["lista_ar"]:
                self.status_lista_ar_label.config(
                    text=f"Lista AR: ✅ Cargada\n{self.file_manager.archivos_info['lista_ar']}"
                )
            else:
                self.status_lista_ar_label.config(
                    text="Lista AR: ❌ No cargada"
                )



    def resetear_archivos(self):
        """Resetea todos los archivos cargados"""
        self.file_manager.reset_archivos()
        self._actualizar_status()
        messagebox.showinfo("Reset", "✅ Archivos reseteados. Puedes volver a cargarlos.")

    def conciliar(self):
        """Ejecuta el proceso de conciliación TPV según el país"""
        if not self.file_manager.archivos_listos():
            messagebox.showwarning("Archivos faltantes", 
                                "⚠️ Debes cargar ambos archivos antes de conciliar.")
            return

        # Mostrar ventana de progreso
        progress_window, status_label = UIUtils.create_progress_window(self.window)

        try:
            # Actualizar status del progreso
            status_label.config(text="Analizando formatos de archivo...")
            progress_window.update()
            
            # 👇👇👇 CORRECIÓN IMPORTANTE - PARA TPV USAR conciliacionTPV.py 👇👇👇
            if self.pais == "PE":
                # PARA CONCILIACIÓN TPV DE PERÚ, usar conciliacionTPV.py
                from conciliacionTPV import conciliar_archivos
                resultado_df = conciliar_archivos(
                    self.file_manager.rutas["ns"], 
                    self.file_manager.rutas["bbdd"],
                    pais=self.pais,
                    tasa_conversion=self.tasa_conversion
                )
            else:
                # Para otros países, usar la función original de TPV
                resultado_df = cf.conciliar_archivos(
                    self.file_manager.rutas["ns"], 
                    self.file_manager.rutas["bbdd"],
                    pais=self.pais,
                    tasa_conversion=self.tasa_conversion
                )
            
            progress_window.destroy()

            if resultado_df.empty:
                messagebox.showinfo("Conciliación", "ℹ️ No se encontraron datos para conciliar.")
                return

            # Mostrar resultados TPV
            TPVResultWindow(self.window, resultado_df, self.pais, 
                        self.file_manager.archivos_info, self.tasa_conversion)

        except Exception as e:
            if 'progress_window' in locals():
                progress_window.destroy()
            messagebox.showerror("Error", f"❌ Ocurrió un error durante la conciliación TPV:\n\n{str(e)}")

class TPVResultWindow:
    """Ventana de resultados específica para conciliación TPV"""
    def __init__(self, parent, resultado_df, pais, archivos_info, tasa_conversion=None):
        self.parent = parent
        self.resultado_df = resultado_df
        self.pais = pais
        self.archivos_info = archivos_info
        self.tasa_conversion = tasa_conversion
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def setup_ui(self):
        """Configura la interfaz de resultados TPV"""
        self.window.title(f"Resultado Conciliación TPV - {self.pais}")
        self.window.geometry("1400x900")
        self.window.minsize(800, 600)
        
        # Fondo morado
        self.window.configure(bg="#4a0a7c")
        
        # Configurar grid principal
        self.window.grid_rowconfigure(0, weight=0)  # Logo
        self.window.grid_rowconfigure(1, weight=0)  # Info archivos
        self.window.grid_rowconfigure(2, weight=0)  # Estadísticas
        self.window.grid_rowconfigure(3, weight=0)  # Botones exportar
        self.window.grid_rowconfigure(4, weight=1)  # Tabla de resultados
        self.window.grid_columnconfigure(0, weight=1)
        
        # Logo
        UIUtils.load_logo(self.window, row=0, column=0)
        
        # Información de archivos procesados
        self._create_file_info()
        
        # Estadísticas de conciliación
        self._create_statistics()
        
        # Botones de exportar
        self._create_export_buttons()
        
        # Tabla de resultados
        self._create_results_table()
        
        # Aplicar fondo morado recursivamente a toda la ventana
        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")

    def _create_file_info(self):
        """Crea la información de archivos procesados"""
        info_frame = tk.LabelFrame(self.window, text="Archivos Procesados", 
                                  font=("Helvetica", 10, "bold"))
        info_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_columnconfigure(1, weight=1)

        # Info NetSuite
        ns_info = f"📄 NetSuite:\n{self.archivos_info.get('ns', 'No cargado')}"
        tk.Label(info_frame, text=ns_info, 
                font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
                row=0, column=0, padx=10, pady=5, sticky="w")
        
        # Info BBDD con tasa si aplica
        bbdd_info = f"📊 Base de Datos:\n{self.archivos_info.get('bbdd', 'No cargado')}"
        if self.pais == "PE" and self.tasa_conversion:
            bbdd_info += f"\n💱 Tasa aplicada: {self.tasa_conversion}"
        
        tk.Label(info_frame, text=bbdd_info, 
                font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
                row=0, column=1, padx=10, pady=5, sticky="w")

        # Información adicional para Argentina
        if self.pais == "AR" and self.archivos_info.get('lista_ar'):
            tk.Label(info_frame, text=f"📝 Lista Pagadores AR:\n{self.archivos_info.get('lista_ar', 'No cargada')}", 
                    font=("Helvetica", 9), justify=tk.LEFT, fg="green").grid(
                    row=1, column=0, columnspan=2, padx=10, pady=5, sticky="w")

    def _create_statistics(self):
        """Crea las estadísticas de conciliación"""
        stats_frame = tk.LabelFrame(self.window, text="Estadísticas de Conciliación TPV", 
                                   font=("Helvetica", 10, "bold"))
        stats_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        stats_frame.grid_columnconfigure(2, weight=1)

        # Calcular estadísticas
        total_registros = len(self.resultado_df)
        con_diferencias = 0
        sin_diferencias = 0
        
        if 'Diferencia' in self.resultado_df.columns:
            con_diferencias = len(self.resultado_df[self.resultado_df['Diferencia'] != 0])
            sin_diferencias = total_registros - con_diferencias
        
        # Calcular totales por origen
        solo_ns = 0
        solo_bbdd = 0
        en_ambos = 0
        
        if 'Origen' in self.resultado_df.columns:
            solo_ns = len(self.resultado_df[self.resultado_df['Origen'] == 'Solo en NetSuite'])
            solo_bbdd = len(self.resultado_df[self.resultado_df['Origen'] == 'Solo en Base de Datos'])
            en_ambos = len(self.resultado_df[self.resultado_df['Origen'] == 'Está en ambos documentos'])

        # Widgets de estadísticas
        tk.Label(stats_frame, text=f"📊 Total Registros\n{total_registros:,}", 
                font=("Helvetica", 10, "bold"), fg="blue").grid(row=0, column=0, padx=10, pady=5)
        
        tk.Label(stats_frame, text=f"✅ Conciliados\n{sin_diferencias:,}", 
                font=("Helvetica", 10, "bold"), fg="green").grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(stats_frame, text=f"⚠️ Con Diferencias\n{con_diferencias:,}", 
                font=("Helvetica", 10, "bold"), fg="orange").grid(row=0, column=2, padx=10, pady=5)

        # Segunda fila con distribución por origen
        tk.Label(stats_frame, text=f"📝 Solo NetSuite: {solo_ns}", 
                font=("Helvetica", 9), fg="red").grid(row=1, column=0, padx=5, pady=2)
        
        tk.Label(stats_frame, text=f"🔄 En ambos: {en_ambos}", 
                font=("Helvetica", 9), fg="green").grid(row=1, column=1, padx=5, pady=2)
        
        tk.Label(stats_frame, text=f"💾 Solo BBDD: {solo_bbdd}", 
                font=("Helvetica", 9), fg="blue").grid(row=1, column=2, padx=5, pady=2)

    def _create_export_buttons(self):
        """Crea los botones de exportar"""
        export_frame = tk.Frame(self.window, bg="#4a0a7c") # Asegura el fondo correcto
        export_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        
        # Configuramos columnas para que se expandan y centren
        export_frame.grid_columnconfigure(0, weight=1)
        export_frame.grid_columnconfigure(1, weight=0) # Botón Exportar
        export_frame.grid_columnconfigure(2, weight=0) # Botón IA
        export_frame.grid_columnconfigure(3, weight=1)
        
        # 1. Botón Exportar a Excel (CORREGIDO)
        ttk.Button(export_frame, text="📥 Exportar Resultados a Excel", 
                        # 👇 AQUÍ ESTABA EL ERROR, CAMBIA 'exportar_resultados' POR 'exportar_excel'
                        command=self.exportar_excel, 
                        style='Accent.TButton').grid(row=0, column=1, padx=5, sticky="ew")

        # 2. Botón Ask AI Agent
        ttk.Button(export_frame, text="🤖 Ask AI Agent", 
                        command=self.abrir_chat_ia, 
                        style='Action.TButton').grid(row=0, column=2, padx=5, sticky="ew")

    # ADD THIS METHOD TO THE CLASS TPVResultWindow
    def abrir_chat_ia(self):
        # Pass the dataframe self.resultado_df
        VentanaChatIA(self.window, self.resultado_df)

    def _create_results_table(self):
        """Crea la tabla de resultados"""
        table_frame = ttk.LabelFrame(self.window, text="Resultados de Conciliación TPV")
        table_frame.grid(row=4, column=0, sticky="nsew", padx=20, pady=10)
        
        # Frame para scrollbars y tabla
        tree_frame = ttk.Frame(table_frame)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(tree_frame)
        scroll_y.pack(side='right', fill='y')
        
        scroll_x = ttk.Scrollbar(tree_frame, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')
        
        # Treeview
        self.tree = ttk.Treeview(
            tree_frame,
            columns=list(self.resultado_df.columns),
            show='headings',
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        self.tree.pack(fill='both', expand=True)
        
        # Configurar scrollbars
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        # Configurar columnas y headers
        for col in self.resultado_df.columns:
            self.tree.heading(col, text=col)
            # Ajustar ancho de columna
            max_width = max(len(str(col)), 
                          max([len(str(val)) for val in self.resultado_df[col].astype(str)[:100]], default=0))
            self.tree.column(col, width=min(max_width * 8, 200), anchor='center')
        
        # Insertar datos
        for _, row in self.resultado_df.iterrows():
            values = []
            for val in row:
                if pd.isna(val):
                    values.append("")
                elif isinstance(val, (int, float)):
                    values.append(f"{val:,.2f}" if isinstance(val, float) else f"{val:,}")
                else:
                    values.append(str(val))
            self.tree.insert('', 'end', values=values)

        # Configurar colores por tipo de registro
        self._configure_row_colors()

    def _configure_row_colors(self):
        """Configura colores de filas según el estado de conciliación"""
        # Configurar tags para colores
        self.tree.tag_configure('conciliado', background='#d4edda', foreground='#000000')  # Verde claro + texto negro
        self.tree.tag_configure('diferencia', background='#fff3cd', foreground='#000000')   # Amarillo claro + texto negro
        self.tree.tag_configure('solo_ns', background='#f8d7da', foreground='#000000')      # Rojo claro + texto negro
        self.tree.tag_configure('solo_bbdd', background='#d1ecf1', foreground='#000000')    # Azul claro + texto negro
        
        # Aplicar colores según los datos
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            
            if 'Diferencia' in self.resultado_df.columns and 'Origen' in self.resultado_df.columns:
                diferencia_idx = list(self.resultado_df.columns).index('Diferencia')
                origen_idx = list(self.resultado_df.columns).index('Origen')
                
                try:
                    diferencia = float(values[diferencia_idx]) if values[diferencia_idx] else 0
                    origen = values[origen_idx] if origen_idx < len(values) else ""
                    
                    if diferencia == 0 and 'ambos' in origen.lower():
                        self.tree.item(item, tags=('conciliado',))
                    elif diferencia != 0 and 'ambos' in origen.lower():
                        self.tree.item(item, tags=('diferencia',))
                    elif 'netsuite' in origen.lower():
                        self.tree.item(item, tags=('solo_ns',))
                    elif 'base' in origen.lower():
                        self.tree.item(item, tags=('solo_bbdd',))
                except (ValueError, IndexError):
                    pass

    def exportar_excel(self):
        """Exporta los resultados a Excel"""
        nombre_archivo = f"Conciliacion_TPV_{self.pais}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx"
        
        ruta = filedialog.asksaveasfilename(
            initialfile=nombre_archivo,
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx")]
        )
        
        if ruta:
            try:
                with pd.ExcelWriter(ruta, engine='openpyxl') as writer:
                    # Exportar resultados principales
                    self.resultado_df.to_excel(writer, sheet_name='Conciliacion_TPV', index=False)
                    
                    # Crear hoja de resumen
                    self._crear_hoja_resumen_tpv(writer)
                
                messagebox.showinfo("Éxito", f"✅ Archivo exportado exitosamente:\n{ruta}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ No se pudo exportar: {str(e)}")

    def exportar_csv(self):
        """Exporta los resultados a CSV"""
        nombre_archivo = f"Conciliacion_TPV_{self.pais}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv"
        
        ruta = filedialog.asksaveasfilename(
            initialfile=nombre_archivo,
            defaultextension=".csv",
            filetypes=[("Archivos CSV", "*.csv")]
        )
        
        if ruta:
            try:
                self.resultado_df.to_csv(ruta, index=False, encoding='utf-8-sig')
                messagebox.showinfo("Éxito", f"✅ Archivo CSV exportado exitosamente:\n{ruta}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ No se pudo exportar CSV: {str(e)}")

    def _crear_hoja_resumen_tpv(self, writer):
        """Crea una hoja de resumen específica para TPV"""
        try:
            resumen_data = []
            
            # Estadísticas generales
            resumen_data.append(['=== CONCILIACIÓN TPV - RESUMEN ===', ''])
            resumen_data.append(['Fecha de procesamiento', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')])
            resumen_data.append(['País', self.pais])
            if self.tasa_conversion:
                resumen_data.append(['Tasa de conversión aplicada', self.tasa_conversion])
            resumen_data.append(['', ''])
            
            # Estadísticas de conciliación
            total_registros = len(self.resultado_df)
            resumen_data.append(['=== ESTADÍSTICAS DE CONCILIACIÓN ===', ''])
            resumen_data.append(['Total de registros procesados', total_registros])
            
            if 'Diferencia' in self.resultado_df.columns:
                con_diferencias = len(self.resultado_df[self.resultado_df['Diferencia'] != 0])
                sin_diferencias = total_registros - con_diferencias
                resumen_data.append(['Registros conciliados (diferencia = 0)', sin_diferencias])
                resumen_data.append(['Registros con diferencias', con_diferencias])
                
                total_diferencias = self.resultado_df['Diferencia'].sum()
                resumen_data.append(['Suma total de diferencias', f"${total_diferencias:,.2f}"])
            
            if 'Origen' in self.resultado_df.columns:
                resumen_data.append(['', ''])
                resumen_data.append(['=== DISTRIBUCIÓN POR ORIGEN ===', ''])
                origen_counts = self.resultado_df['Origen'].value_counts()
                for origen, count in origen_counts.items():
                    resumen_data.append([origen, count])
            
            # Información de archivos
            resumen_data.append(['', ''])
            resumen_data.append(['=== ARCHIVOS PROCESADOS ===', ''])
            resumen_data.append(['NetSuite', self.archivos_info.get('ns', 'No disponible')])
            resumen_data.append(['Base de Datos', self.archivos_info.get('bbdd', 'No disponible')])
            if self.pais == "AR" and self.archivos_info.get('lista_ar'):
                resumen_data.append(['Lista Pagadores AR', self.archivos_info.get('lista_ar', 'No disponible')])
            
            # Convertir a DataFrame y exportar
            df_resumen = pd.DataFrame(resumen_data, columns=['Concepto', 'Valor'])
            df_resumen.to_excel(writer, sheet_name='Resumen_TPV', index=False)
            
        except Exception as e:
            print(f"⚠️ Error creando hoja de resumen TPV: {str(e)}")
            # Crear resumen básico en caso de error
            df_basico = pd.DataFrame({
                'Mensaje': ['Error creando resumen detallado'],
                'Error': [str(e)],
                'Fecha': [pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')]
            })
            df_basico.to_excel(writer, sheet_name='Resumen_TPV', index=False)


# ================================================
# GESTOR DE MEDIOS DE PAGO (PARA TU ESTRUCTURA ACTUAL)
# ================================================
class GestorMediosPagoWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Gestión de Medios de Pago - Mapeos Estáticos")
        self.window.geometry("900x700")
        self.window.minsize(800, 600)
        
        self.medios_pago_file = "medios_pago.json"
        self.datos = self.cargar_medios_pago()
        
        self.setup_ui()

    def cargar_medios_pago(self):
        """Carga los medios de pago desde el archivo JSON"""
        try:
            if os.path.exists(self.medios_pago_file):
                with open(self.medios_pago_file, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                    # Asegurarnos de que tenga la estructura completa
                    if "mapeos_estaticos" not in datos:
                        datos["mapeos_estaticos"] = {}
                    if "config_fuzzy" not in datos:
                        datos["config_fuzzy"] = {}
                    if "version" not in datos:
                        datos["version"] = "1.0"
                    if "ultima_actualizacion" not in datos:
                        datos["ultima_actualizacion"] = pd.Timestamp.now().strftime('%Y-%m-%d')
                    return datos
            else:
                # Estructura inicial completa
                datos_iniciales = {
                    "version": "1.0",
                    "ultima_actualizacion": pd.Timestamp.now().strftime('%Y-%m-%d'),
                    "mapeos_estaticos": {
                        "MASTERCARD": ["MASTER CARD", "MC", "MASTERCARD CREDIT", "MASTERCARD DEBIT"],
                        "VISA": ["VISA", "VISA CREDIT", "VISA DEBIT", "VISA ELECTRON"],
                        "AMEX": ["AMEX", "AMERICAN EXPRESS", "AMERICANEXPRESS"],
                        "MANDATO DE MARCAS": ["MANDATO MARCAS", "MANDATE", "BRAND MANDATE"],
                        "REVENUE_FX": ["REVENUE-FX", "REVENUE FX", "FX REVENUE", "FOREIGN EXCHANGE"],
                        "- NONE -": ["NONE", "SIN MEDIO", "NO MEDIO", "SIN METODO"]
                    },
                    "config_fuzzy": {
                        "umbral_minimo": 80,
                        "usar_fuzzy": True,
                        "scorer": "token_sort_ratio"
                    }
                }
                self.guardar_medios_pago(datos_iniciales)
                return datos_iniciales
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los medios de pago: {str(e)}")
            return {
                "version": "1.0",
                "ultima_actualizacion": pd.Timestamp.now().strftime('%Y-%m-%d'),
                "mapeos_estaticos": {},
                "config_fuzzy": {
                    "umbral_minimo": 80,
                    "usar_fuzzy": True,
                    "scorer": "token_sort_ratio"
                }
            }

    def guardar_medios_pago(self, data=None):
        """Guarda los medios de pago en el archivo JSON"""
        try:
            datos_a_guardar = data or self.datos
            
            # Asegurar estructura completa
            if "version" not in datos_a_guardar:
                datos_a_guardar["version"] = "1.0"
            if "ultima_actualizacion" not in datos_a_guardar:
                datos_a_guardar["ultima_actualizacion"] = pd.Timestamp.now().strftime('%Y-%m-%d')
            if "mapeos_estaticos" not in datos_a_guardar:
                datos_a_guardar["mapeos_estaticos"] = {}
            if "config_fuzzy" not in datos_a_guardar:
                datos_a_guardar["config_fuzzy"] = {
                    "umbral_minimo": 80,
                    "usar_fuzzy": True,
                    "scorer": "token_sort_ratio"
                }
                
            with open(self.medios_pago_file, 'w', encoding='utf-8') as f:
                json.dump(datos_a_guardar, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron guardar los medios de pago: {str(e)}")
            return False

    def setup_ui(self):
        """Configura la interfaz del gestor"""
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        self.crear_pestana_mapeos()
        self.crear_pestana_config()
        
        ttk.Button(main_frame, text="Cerrar", 
                  command=self.window.destroy).pack(pady=10)

    def crear_pestana_mapeos(self):
        """Crea la pestaña de mapeos estáticos"""
        frame_mapeos = ttk.Frame(self.notebook)
        self.notebook.add(frame_mapeos, text="Mapeos Estáticos")
        
        # Frame del formulario
        form_frame = ttk.LabelFrame(frame_mapeos, text="Agregar/Editar Medio de Pago")
        form_frame.pack(fill='x', padx=10, pady=10)
        
        # Medio principal
        medio_frame = ttk.Frame(form_frame)
        medio_frame.pack(fill='x', padx=5, pady=5)
        ttk.Label(medio_frame, text="Medio Principal:").pack(side='left', padx=5)
        self.medio_principal_entry = ttk.Entry(medio_frame, width=30)
        self.medio_principal_entry.pack(side='left', padx=5, fill='x', expand=True)
        
        # Variantes
        variantes_frame = ttk.Frame(form_frame)
        variantes_frame.pack(fill='x', padx=5, pady=5)
        ttk.Label(variantes_frame, text="Variantes (una por línea):").pack(side='left', padx=5, anchor='n')
        
        text_frame = ttk.Frame(variantes_frame)
        text_frame.pack(side='left', padx=5, fill='x', expand=True)
        self.variantes_text = tk.Text(text_frame, width=40, height=6)
        self.variantes_text.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame, command=self.variantes_text.yview)
        scrollbar.pack(side='right', fill='y')
        self.variantes_text.config(yscrollcommand=scrollbar.set)
        
        # BOTONES DEL FORMULARIO
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill='x', padx=5, pady=10)
        
        ttk.Button(button_frame, text="➕ Agregar Nuevo", 
                  command=self.agregar_medio).pack(side='left', padx=5, fill='x', expand=True)
        ttk.Button(button_frame, text="✏️ Actualizar", 
                  command=self.actualizar_medio).pack(side='left', padx=5, fill='x', expand=True)
        ttk.Button(button_frame, text="❌ Cancelar", 
                  command=self.cancelar_edicion).pack(side='left', padx=5, fill='x', expand=True)
        
        # Frame de la lista
        list_frame = ttk.LabelFrame(frame_mapeos, text="Medios de Pago Existentes")
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tree_frame = ttk.Frame(list_frame)
        tree_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        columns = ('Medio Principal', 'N° Variantes', 'Variantes')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        self.tree.heading('Medio Principal', text='Medio Principal')
        self.tree.heading('N° Variantes', text='N° Variantes') 
        self.tree.heading('Variantes', text='Variantes')
        self.tree.column('Medio Principal', width=200)
        self.tree.column('N° Variantes', width=100)
        self.tree.column('Variantes', width=400)
        
        v_scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Botones de acción
        action_frame = ttk.Frame(list_frame)
        action_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Button(action_frame, text="✏️ Editar", 
                  command=self.editar_medio).pack(side='left', padx=5)
        ttk.Button(action_frame, text="🗑️ Eliminar", 
                  command=self.eliminar_medio).pack(side='left', padx=5)
        ttk.Button(action_frame, text="🔄 Actualizar Lista", 
                  command=self.actualizar_lista).pack(side='right', padx=5)
        
        self.medio_editando = None
        self.tree.bind('<Double-1>', self.on_double_click)
        self.actualizar_lista()

    def crear_pestana_config(self):
        """Crea la pestaña de configuración fuzzy"""
        frame_config = ttk.Frame(self.notebook)
        self.notebook.add(frame_config, text="Configuración Fuzzy")
        
        form_frame = ttk.LabelFrame(frame_config, text="Configuración de Búsqueda Fuzzy")
        form_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        self.usar_fuzzy_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(form_frame, 
                       text="Usar búsqueda fuzzy", 
                       variable=self.usar_fuzzy_var,
                       command=self.toggle_fuzzy_config).pack(anchor='w', pady=10)
        
        umbral_frame = ttk.Frame(form_frame)
        umbral_frame.pack(fill='x', pady=5)
        ttk.Label(umbral_frame, text="Umbral mínimo (%):").pack(side='left', padx=5)
        self.umbral_spinbox = ttk.Spinbox(umbral_frame, from_=0, to=100, width=10)
        self.umbral_spinbox.pack(side='left', padx=5)
        self.umbral_spinbox.set(80)
        
        scorer_frame = ttk.Frame(form_frame)
        scorer_frame.pack(fill='x', pady=5)
        ttk.Label(scorer_frame, text="Algoritmo:").pack(side='left', padx=5)
        self.scorer_combobox = ttk.Combobox(scorer_frame, width=20, 
                                          values=["token_sort_ratio", "partial_ratio", "ratio", "token_set_ratio"])
        self.scorer_combobox.pack(side='left', padx=5)
        self.scorer_combobox.set("token_sort_ratio")
        
        ttk.Button(form_frame, text="💾 Guardar Configuración", 
                  command=self.guardar_config).pack(pady=20)
        
        self.cargar_config_actual()

    def toggle_fuzzy_config(self):
        """Habilita/deshabilita los controles de fuzzy"""
        estado = self.usar_fuzzy_var.get()
        state = 'normal' if estado else 'disabled'
        self.umbral_spinbox.config(state=state)
        self.scorer_combobox.config(state=state)

    def cargar_config_actual(self):
        """Carga la configuración fuzzy actual"""
        config = self.datos.get("config_fuzzy", {})
        self.usar_fuzzy_var.set(config.get("usar_fuzzy", True))
        self.umbral_spinbox.delete(0, tk.END)
        self.umbral_spinbox.insert(0, str(config.get("umbral_minimo", 80)))
        self.scorer_combobox.set(config.get("scorer", "token_sort_ratio"))
        self.toggle_fuzzy_config()

    def guardar_config(self):
        """Guarda la configuración fuzzy"""
        try:
            self.datos["config_fuzzy"] = {
                "usar_fuzzy": self.usar_fuzzy_var.get(),
                "umbral_minimo": int(self.umbral_spinbox.get()),
                "scorer": self.scorer_combobox.get()
            }
            
            if self.guardar_medios_pago():
                messagebox.showinfo("Éxito", "Configuración guardada correctamente")
        except ValueError:
            messagebox.showerror("Error", "El umbral debe ser un número entero")

    # ✅ MÉTODOS FALTANTES AÑADIDOS:

    def actualizar_lista(self):
        """Actualiza la lista de medios de pago en el treeview"""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Cargar medios de pago
        mapeos = self.datos.get("mapeos_estaticos", {})
        for medio_principal, variantes in mapeos.items():
            num_variantes = len(variantes)
            variantes_str = ", ".join(variantes[:5])  # Mostrar primeras 5 variantes
            if num_variantes > 5:
                variantes_str += f"... (+{num_variantes - 5} más)"
            
            self.tree.insert('', 'end', values=(
                medio_principal,
                num_variantes,
                variantes_str
            ))

    def agregar_medio(self):
        """Agrega un nuevo medio de pago con sus variantes"""
        medio_principal = self.medio_principal_entry.get().strip()
        variantes_text = self.variantes_text.get("1.0", tk.END).strip()
        
        if not medio_principal:
            messagebox.showwarning("Campo requerido", "El medio principal es obligatorio")
            return
        
        if not variantes_text:
            messagebox.showwarning("Campo requerido", "Debe agregar al menos una variante")
            return
        
        # Procesar variantes (una por línea)
        variantes = [v.strip() for v in variantes_text.split('\n') if v.strip()]
        
        # Verificar si el medio principal ya existe
        mapeos = self.datos.get("mapeos_estaticos", {})
        if medio_principal in mapeos:
            messagebox.showwarning("Medio existente", f"El medio principal '{medio_principal}' ya existe")
            return
        
        # Agregar nuevo medio
        mapeos[medio_principal] = variantes
        self.datos["mapeos_estaticos"] = mapeos
        self.datos["ultima_actualizacion"] = pd.Timestamp.now().strftime('%Y-%m-%d')
        
        if self.guardar_medios_pago():
            messagebox.showinfo("Éxito", f"Medio de pago '{medio_principal}' agregado con {len(variantes)} variantes")
            self.limpiar_formulario()
            self.actualizar_lista()

    def editar_medio(self):
        """Prepara el formulario para editar un medio existente"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Por favor seleccione un medio de pago para editar")
            return
        
        item = seleccion[0]
        medio_principal = self.tree.item(item, 'values')[0]
        
        # Cargar datos del medio
        mapeos = self.datos.get("mapeos_estaticos", {})
        variantes = mapeos.get(medio_principal, [])
        
        # Llenar formulario
        self.medio_principal_entry.delete(0, tk.END)
        self.medio_principal_entry.insert(0, medio_principal)
        self.medio_principal_entry.config(state='readonly')  # No editar el nombre principal
        
        self.variantes_text.delete("1.0", tk.END)
        self.variantes_text.insert("1.0", "\n".join(variantes))
        
        self.medio_editando = medio_principal

    def actualizar_medio(self):
        """Actualiza las variantes de un medio existente"""
        if not self.medio_editando:
            messagebox.showwarning("Edición requerida", "Por favor seleccione un medio de pago para editar primero")
            return
        
        variantes_text = self.variantes_text.get("1.0", tk.END).strip()
        
        if not variantes_text:
            messagebox.showwarning("Campo requerido", "Debe agregar al menos una variante")
            return
        
        # Procesar variantes
        variantes = [v.strip() for v in variantes_text.split('\n') if v.strip()]
        
        # Actualizar medio
        mapeos = self.datos.get("mapeos_estaticos", {})
        if self.medio_editando in mapeos:
            mapeos[self.medio_editando] = variantes
            self.datos["ultima_actualizacion"] = pd.Timestamp.now().strftime('%Y-%m-%d')
            
            if self.guardar_medios_pago():
                messagebox.showinfo("Éxito", f"Medio de pago '{self.medio_editando}' actualizado")
                self.cancelar_edicion()
                self.actualizar_lista()

    def eliminar_medio(self):
        """Elimina un medio de pago completo"""
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Selección requerida", "Por favor seleccione un medio de pago para eliminar")
            return
        
        item = seleccion[0]
        medio_principal = self.tree.item(item, 'values')[0]
        
        # Confirmar eliminación
        respuesta = messagebox.askyesno(
            "Confirmar eliminación", 
            f"¿Está seguro de que desea eliminar el medio de pago:\n'{medio_principal}'?\n\nSe eliminarán todas sus variantes."
        )
        
        if respuesta:
            # Eliminar medio
            mapeos = self.datos.get("mapeos_estaticos", {})
            if medio_principal in mapeos:
                del mapeos[medio_principal]
                self.datos["ultima_actualizacion"] = pd.Timestamp.now().strftime('%Y-%m-%d')
                
                if self.guardar_medios_pago():
                    messagebox.showinfo("Éxito", "Medio de pago eliminado correctamente")
                    self.actualizar_lista()

    def cancelar_edicion(self):
        """Cancela la edición actual"""
        self.medio_editando = None
        self.limpiar_formulario()

    def limpiar_formulario(self):
        """Limpia el formulario"""
        self.medio_principal_entry.config(state='normal')
        self.medio_principal_entry.delete(0, tk.END)
        self.variantes_text.delete("1.0", tk.END)

    def on_double_click(self, event):
        """Maneja el doble click en un item"""
        self.editar_medio()




# ================================================
# VENTANA DE CONCILIACIÓN DE INGRESOS (PANAMÁ)
# ================================================
class IngresosWindow:
    def __init__(self, parent, resumen, pais, archivos_info, tasa_conversion=None):  # 👈 Agregar tasa_conversion
        self.parent = parent
        self.resumen = resumen
        self.pais = pais
        self.archivos_info = archivos_info
        self.file_manager = FileManager()
        self.tasa_conversion = tasa_conversion  # 👈 Definir el atributo
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def abrir_gestionar_relaciones(self):
        """Abre la ventana de gestión de relaciones de forma segura"""
        try:
            RelacionesWindow(self.window)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la gestión de relaciones:\n{str(e)}")
            print(f"Error detallado: {e}")

    def setup_ui(self):
        """Configura la interfaz de conciliación de ingresos"""
        self.window.title(f"Conciliación Ingresos PSP - {self.pais}")
        self.window.geometry("600x800")
        self.window.minsize(400, 600)
        
        # Configurar grid principal
        self.window.grid_rowconfigure(0, weight=0)  # Header
        self.window.grid_rowconfigure(1, weight=0)  # Info formatos
        self.window.grid_rowconfigure(2, weight=1)  # Botones archivos
        self.window.grid_rowconfigure(3, weight=1)  # Botones acciones
        self.window.grid_rowconfigure(4, weight=0)  # Status info
        self.window.grid_rowconfigure(5, weight=0)  # Boton volver
        self.window.grid_columnconfigure(0, weight=1)

        self._create_header()
        self._create_format_info()
        self._create_file_buttons()
        self._create_status_frame()
        self._create_action_buttons()

    def _create_header(self):
        """Crea el header de la ventana"""
        header_label = tk.Label(self.window, text=f"Conciliación Ingresos para {self.pais}", 
                              font=("Helvetica", 12, "bold"))
        header_label.grid(row=0, column=0, pady=10, padx=20, sticky="ew")

    def _create_format_info(self):
        """Crea la información sobre formatos soportados"""
        formatos_frame = tk.Frame(self.window, relief=tk.RAISED, bd=1, bg="#f0f0f0")
        formatos_frame.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        
        formatos_label = tk.Label(formatos_frame, 
                                text="✅ Formatos soportados: CSV, Excel .xlsx (moderno), Excel .xls (97-2003)",
                                font=("Helvetica", 9, "bold"), fg="green", bg="#f0f0f0")
        formatos_label.pack(pady=5)
        
        formatos_detail = tk.Label(formatos_frame,
                                 text="• CSV: Detección automática de separadores (,;|\\t) y codificación\n• Excel: Soporte completo para versiones antiguas y modernas",
                                 font=("Helvetica", 8), fg="gray", bg="#f0f0f0", justify=tk.LEFT)
        formatos_detail.pack(pady=(0, 5))

    def _create_file_buttons(self):
        """Crea los botones para cargar archivos"""
        frame_botones_archivos = tk.Frame(self.window)
        frame_botones_archivos.grid(row=2, column=0, pady=20, padx=20, sticky="ew")
        frame_botones_archivos.grid_columnconfigure(0, weight=1)
        
        ttk.Button(frame_botones_archivos, text="📁 Cargar archivo NetSuite (CSV/Excel)", 
                  command=lambda: self._seleccionar_archivo("ns")).grid(
                  row=0, column=0, pady=5, sticky="ew")
        
        ttk.Button(frame_botones_archivos, text="📊 Cargar archivo BBDD (CSV/Excel)", 
                  command=lambda: self._seleccionar_archivo("bbdd")).grid(
                  row=1, column=0, pady=5, sticky="ew")

    def _create_status_frame(self):
        """Crea el frame de estado de archivos"""
        self.status_frame = tk.LabelFrame(self.window, text="Estado de Archivos", 
                                         font=("Helvetica", 10, "bold"))
        self.status_frame.grid(row=4, column=0, pady=15, padx=20, sticky="ew")
        self.status_frame.grid_columnconfigure(0, weight=1)
        self.status_frame.grid_columnconfigure(1, weight=1)

        # Labels para mostrar información de archivos
        self.status_ns_label = tk.Label(self.status_frame, text="NetSuite: No cargado", 
                                       font=("Helvetica", 9), fg="red", justify=tk.LEFT)
        self.status_ns_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.status_bbdd_label = tk.Label(self.status_frame, text="BBDD: No cargado", 
                                         font=("Helvetica", 9), fg="red", justify=tk.LEFT)
        self.status_bbdd_label.grid(row=0, column=1, padx=10, pady=5, sticky="w")

    def _create_action_buttons(self):
        """Crea los botones de acción"""
        frame_botones_acciones = tk.Frame(self.window)
        frame_botones_acciones.grid(row=3, column=0, pady=20, padx=20, sticky="ew")  # Cambié de row=5 a row=3
        frame_botones_acciones.grid_columnconfigure(0, weight=1)
        frame_botones_acciones.grid_columnconfigure(1, weight=1)
        
        ttk.Button(frame_botones_acciones, text="🔄 Conciliar", 
                command=self.conciliar).grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        
        ttk.Button(frame_botones_acciones, text="🗑️ Resetear archivos", 
                command=self.resetear_archivos).grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        
        # 👉 BOTÓN DE GESTIÓN EN FILA SEPARADA Y CON TRY-CATCH
        try:
            ttk.Button(frame_botones_acciones, text="⚙️ Gestionar Relaciones", 
                    command=self.abrir_gestionar_relaciones).grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        except Exception as e:
            print(f"⚠️ Error creando botón de gestión: {e}")
        
        # Botón volver ahora en row=5 
        ttk.Button(self.window, text="⬅️ Volver al inicio", 
                command=self.window.destroy).grid(row=5, column=0, pady=15, padx=20, sticky="ew")

    def _seleccionar_archivo(self, tipo):
        """Selecciona un archivo y actualiza el estado"""
        if tipo == "ns":
            # Para NetSuite usar el módulo original
            if self.file_manager.seleccionar_archivo(tipo):
                self._actualizar_status()
        else:
            # Para BBDD usar el módulo de Panamá
            ruta = filedialog.askopenfilename(
                title=f"Seleccionar archivo {tipo.upper()}",
                filetypes=SUPPORTED_FORMATS
            )
            
            if ruta:
                try:
                    info = cpPA.info_archivo(ruta) if hasattr(cpPA, 'info_archivo') else self._get_file_info(ruta)
                    
                    extension_info = {
                        '.csv': 'CSV',
                        '.xlsx': 'Excel moderno',
                        '.xls': 'Excel antiguo (97-2003)',
                        '.xlsm': 'Excel con macros',
                        '.xlsb': 'Excel binario'
                    }.get(info.get('extension', ''), f"Archivo {info.get('extension', 'desconocido')}")
                    
                    archivo_info = (f"📁 {info.get('nombre', 'N/A')}\n"
                                  f"📊 Tipo: {extension_info}\n" 
                                  f"💾 Tamaño: {info.get('tamaño_mb', 'N/A')} MB")
                    
                    self.file_manager.rutas[tipo] = ruta
                    self.file_manager.archivos_info[tipo] = archivo_info
                    
                    self._actualizar_status()
                    messagebox.showinfo("Archivo cargado", 
                                      f"✅ {tipo.upper()} cargado exitosamente:\n\n{archivo_info}")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Error al analizar el archivo:\n{str(e)}")

    def _get_file_info(self, ruta):
        """Obtiene información básica del archivo si no está disponible en cpPA"""
        from pathlib import Path
        archivo = Path(ruta)
        tamaño_mb = round(archivo.stat().st_size / (1024 * 1024), 2)
        
        return {
            'nombre': archivo.name,
            'extension': archivo.suffix.lower(),
            'tamaño_mb': tamaño_mb
        }

    def _actualizar_status(self):
        """Actualiza la información visual de los archivos cargados"""
        # NetSuite
        if self.file_manager.rutas["ns"]:
            self.status_ns_label.config(text=f"NetSuite: ✅ Cargado\n{self.file_manager.archivos_info['ns']}", 
                                       fg="green", justify=tk.LEFT)
        else:
            self.status_ns_label.config(text="NetSuite: ❌ No cargado", fg="red", justify=tk.LEFT)
        
        # BBDD
        if self.file_manager.rutas["bbdd"]:
            self.status_bbdd_label.config(text=f"BBDD: ✅ Cargado\n{self.file_manager.archivos_info['bbdd']}", 
                                         fg="green", justify=tk.LEFT)
        else:
            self.status_bbdd_label.config(text="BBDD: ❌ No cargado", fg="red", justify=tk.LEFT)

    def resetear_archivos(self):
        """Resetea todos los archivos cargados"""
        self.file_manager.reset_archivos()
        self._actualizar_status()
        messagebox.showinfo("Reset", "✅ Archivos reseteados. Puedes volver a cargarlos.")

    def conciliar(self):
        """Ejecuta el proceso de conciliación de ingresos según el país"""
        if not self.file_manager.archivos_listos():
            messagebox.showwarning("Archivos faltantes", 
                                "⚠️ Debes cargar ambos archivos antes de conciliar.")
            return

        # Mostrar ventana de progreso
        progress_window, status_label = UIUtils.create_progress_window(self.window)

        try:
            # Actualizar status del progreso
            status_label.config(text="Analizando formatos de archivo...")
            progress_window.update()
            
            # DETECTAR PAÍS Y USAR EL MÓDULO CORRESPONDIENTE
            if self.pais == "PA":
                resumen = cpPA.conciliar_archivos_pa(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )
            elif self.pais == "CL":
                # CORRECIÓN: Usar la función correcta para Chile
                resumen = cpCL.conciliar_archivos_cl(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )
            elif self.pais == "PE":
                resumen = cpPE.conciliar_archivos_pe(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )
            elif self.pais == "AR":
                resumen = cpAR.conciliar_archivos_ar(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )
            elif self.pais == "BR":
                resumen = cpBR.conciliar_archivos_br(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )
            elif self.pais == "CO":
                resumen = cpCO.conciliar_archivos_co(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )   
            elif self.pais == "MX":
                resumen = cpMX.conciliar_archivos_mx(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )                                        
            else:
                # Para otros países usar el módulo genérico existente
                messagebox.showinfo("País no soportado", 
                                f"La conciliación de ingresos para {self.pais} aún no está implementada.")
                progress_window.destroy()
                return
            
            progress_window.destroy()

            # CORRECIÓN: Verificar si el resumen es válido
            if not resumen:
                messagebox.showinfo("Conciliación", "ℹ️ No se generaron resultados (resumen vacío).")
                return
                
            # Verificar si hay datos en las secciones principales
            tiene_datos = False
            if isinstance(resumen, dict):
                # Incluir también bbdd_clasificado y ns_procesado, ya que si tienen datos, la ventana debe abrirse
                for key in ['medios_pago', 'cuentas_contables', 'conciliacion_concepto', 'bbdd_clasificado', 'ns_procesado']:
                    if key in resumen and isinstance(resumen[key], pd.DataFrame) and not resumen[key].empty:
                        tiene_datos = True
                        break
            
            if not tiene_datos:
                messagebox.showinfo("Conciliación", 
                                "ℹ️ No se encontraron datos coincidentes para conciliar.\n\n"
                                "Posibles causas:\n"
                                "• Los archivos no tienen datos coincidentes\n"
                                "• Las columnas de cuenta_id no coinciden\n"
                                "• Los formatos de archivo son incompatibles")
                return

            # Mostrar resultados
            IngresosResultWindow(self.window, resumen, self.pais, self.file_manager.archivos_info, self.tasa_conversion)

        except Exception as e:
            if 'progress_window' in locals():
                progress_window.destroy()
            # Mostrar error más detallado
            error_msg = f"❌ Ocurrió un error durante la conciliación:\n\n{str(e)}"
            import traceback
            error_details = traceback.format_exc()
            print(f"Error detallado: {error_details}")  # Para debugging
            messagebox.showerror("Error", error_msg)       


class TreeviewFilterManager:
    def __init__(self, tree, dataframe, on_update_callback=None):
        self.tree = tree
        self.df_original = dataframe.copy()
        self.df_filtered = dataframe.copy()
        self.filters = {} 
        self.on_update_callback = on_update_callback
        self._bind_headers()

    def _bind_headers(self):
        for col in self.df_original.columns:
            self.tree.heading(col, text=col, command=lambda c=col: self._show_filter_popup(c))

    def _show_filter_popup(self, col):
        popup = tk.Toplevel()
        popup.title(f"Filtrar: {col}")
        popup.geometry("250x300")
        
        x = self.tree.winfo_pointerx()
        y = self.tree.winfo_pointery()
        popup.geometry(f"+{x}+{y}")
        
        frame = ttk.Frame(popup, padding=5)
        frame.pack(fill='both', expand=True)

        is_numeric = pd.api.types.is_numeric_dtype(self.df_original[col])
        vars_map = {}
        
        def apply():
            selected = []
            if is_numeric:
                if vars_map['Positivos'].get(): selected.append('pos')
                if vars_map['Negativos'].get(): selected.append('neg')
                if vars_map['Ceros'].get(): selected.append('zero')
            else:
                for val, var in vars_map.items():
                    if var.get(): selected.append(val)
            self._apply_filter(col, selected, is_numeric)
            popup.destroy()

        canvas = tk.Canvas(frame, bg="#ffffff")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)
        
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        if is_numeric:
            options = ["Positivos", "Negativos", "Ceros"]
            for opt in options:
                var = tk.BooleanVar(value=True)
                if col in self.filters:
                    state = False
                    prev = self.filters[col]['values']
                    if (opt=="Positivos" and 'pos' in prev) or \
                       (opt=="Negativos" and 'neg' in prev) or \
                       (opt=="Ceros" and 'zero' in prev): state = True
                    var.set(state)
                vars_map[opt] = var
                ttk.Checkbutton(scroll_frame, text=opt, variable=var).pack(anchor='w', padx=5)
        else:
            unique_vals = sorted(self.df_original[col].astype(str).unique())
            if len(unique_vals) > 200:
                ttk.Label(scroll_frame, text="(Mostrando primeros 200 valores)").pack()
                unique_vals = unique_vals[:200]
            for val in unique_vals:
                var = tk.BooleanVar(value=True)
                if col in self.filters:
                    if val not in self.filters[col]['values']: var.set(False)
                vars_map[val] = var
                ttk.Checkbutton(scroll_frame, text=val, variable=var).pack(anchor='w', padx=5)

        ttk.Button(frame, text="✅ Aplicar Filtro", command=apply).pack(fill='x', pady=5)
        
        def clear_col():
            if col in self.filters:
                del self.filters[col]
                self._refresh_tree()
            popup.destroy()
        ttk.Button(frame, text="🗑️ Limpiar filtro columna", command=clear_col).pack(fill='x')

    def _apply_filter(self, col, selected_values, is_numeric):
        self.filters[col] = {'type': 'numeric' if is_numeric else 'text', 'values': selected_values}
        self._refresh_tree()

    def _refresh_tree(self):
        df_temp = self.df_original.copy()
        for col, rules in self.filters.items():
            vals = rules['values']
            if rules['type'] == 'numeric':
                mask = pd.Series([False] * len(df_temp), index=df_temp.index)
                if 'pos' in vals: mask |= (df_temp[col] > 0)
                if 'neg' in vals: mask |= (df_temp[col] < 0)
                if 'zero' in vals: mask |= (df_temp[col] == 0)
                df_temp = df_temp[mask]
            else:
                df_temp = df_temp[df_temp[col].astype(str).isin(vals)]
        
        self.df_filtered = df_temp
        self._update_tree_display()

    def _update_tree_display(self):
        # Limpiar
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Insertar (limitado visualmente para rendimiento, pero filtra sobre todo)
        limit = 5000 
        df_show = self.df_filtered.head(limit)
        
        for _, row in df_show.iterrows():
            values = []
            for val in row:
                if pd.isna(val): values.append("")
                elif isinstance(val, (int, float)): 
                    values.append(f"{val:,.2f}" if isinstance(val, float) else f"{val:,}")
                else: values.append(str(val))
            
            # --- LÓGICA DE COLORES ---
            tags = ()
            if 'Diferencia' in self.df_filtered.columns:
                 try:
                     diff = float(row['Diferencia'])
                     if diff == 0: tags = ('conciliado',)
                     else: tags = ('diferencia',)
                 except: pass
            
            self.tree.insert('', 'end', values=values, tags=tags)
        
        # Callback para actualizar estadísticas con el DF filtrado
        if self.on_update_callback:
            self.on_update_callback(self.df_filtered)
# ================================================
# VENTANA DE RESULTADOS PARA INGRESOS (PANAMÁ)
# ================================================
class IngresosResultWindow:
    def __init__(self, parent, resumen, pais, archivos_info, tasa_conversion=None):
        self.parent = parent
        self.resumen = resumen
        self.pais = pais
        self.archivos_info = archivos_info
        self.tasa_conversion = tasa_conversion
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    ###########################################################################
    # UI PRINCIPAL
    ###########################################################################
    def setup_ui(self):
        self.window.title(f"Resultado Conciliación Ingresos - {self.pais}")
        self.window.geometry("1400x900")
        self.window.minsize(800, 600)

        self.window.configure(bg="#4a0a7c")

        self.window.grid_rowconfigure(0, weight=0)
        self.window.grid_rowconfigure(1, weight=0)
        self.window.grid_rowconfigure(2, weight=0)
        self.window.grid_rowconfigure(3, weight=1)
        self.window.grid_columnconfigure(0, weight=1)

        # Logo
        UIUtils.load_logo(self.window, row=0, column=0)

        # Info archivos
        self._create_file_info()

        # Botones exportar / IA
        self._create_export_buttons()

        # Notebook
        self._create_results_notebook()

        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")

    ###########################################################################
    # INFORMACIÓN DE ARCHIVOS
    ###########################################################################
    def _create_file_info(self):
        info_frame = tk.LabelFrame(self.window, text="Archivos Procesados",
                                   font=("Helvetica", 10, "bold"))
        info_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_columnconfigure(1, weight=1)

        ns_info = f"📄 NetSuite:\n{self.archivos_info.get('ns', 'No cargado')}"
        tk.Label(info_frame, text=ns_info,
                 font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
            row=0, column=0, padx=10, pady=5, sticky="w")

        bbdd_info = f"📊 Base de Datos:\n{self.archivos_info.get('bbdd', 'No cargado')}"

        if self.pais == "PE" and self.tasa_conversion:
            bbdd_info += f"\n💱 Tasa USD→PEN aplicada: {self.tasa_conversion}"

        tk.Label(info_frame, text=bbdd_info,
                 font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
            row=0, column=1, padx=10, pady=5, sticky="w")

    ###########################################################################
    # BOTONES DE EXPORTACIÓN
    ###########################################################################
    def _create_export_buttons(self):
        export_frame = tk.Frame(self.window)
        export_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)

        export_frame.grid_columnconfigure(0, weight=1)
        export_frame.grid_columnconfigure(1, weight=0)
        export_frame.grid_columnconfigure(2, weight=0)
        export_frame.grid_columnconfigure(3, weight=1)

        ttk.Button(export_frame, text="📥 Exportar Resultados a Excel",
                   command=self.exportar_resultados,
                   style='Accent.TButton').grid(row=0, column=1, padx=5, sticky="ew")

        ttk.Button(export_frame, text="🤖 Ask AI Agent",
                   command=self.abrir_chat_ia,
                   style='Action.TButton').grid(row=0, column=2, padx=5, sticky="ew")

    def abrir_chat_ia(self):
        VentanaChatIA(self.window, self.resumen)

    ###########################################################################
    # EXPORTAR RESULTADOS A EXCEL
    ###########################################################################
    def exportar_resultados(self):
        nombre_archivo = f"Conciliacion_Ingresos_{self.pais}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx"

        ruta = filedialog.asksaveasfilename(
            initialfile=nombre_archivo,
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx")]
        )

        if not ruta:
            return

        try:
            df_ns = self.resumen.get('netsuite_procesado', pd.DataFrame())
            df_bbdd = self.resumen.get('bbdd_clasificado', pd.DataFrame())
            df_cuentas_contables = self.resumen.get('cuentas_contables', pd.DataFrame())

            resumen_df = self.generar_resumen_clasico(
                df_ns=df_ns,
                df_bbdd=df_bbdd,
                df_conciliado=df_bbdd,
                df_cuentas_contables=df_cuentas_contables
            )

            with pd.ExcelWriter(ruta, engine='openpyxl') as writer:

                if 'medios_pago' in self.resumen:
                    self.resumen['medios_pago'].to_excel(writer, sheet_name='Medios_Pago', index=False)

                if 'cuentas_contables' in self.resumen:
                    self.resumen['cuentas_contables'].to_excel(writer, sheet_name='Cuentas_Contables', index=False)

                if 'conciliacion_concepto' in self.resumen:
                    self.resumen['conciliacion_concepto'].to_excel(writer, sheet_name='Conciliacion_Concepto', index=False)

                if 'bbdd_clasificado' in self.resumen:
                    self.resumen['bbdd_clasificado'].to_excel(writer, sheet_name='BBDD_Clasificado', index=False)

                if 'netsuite_procesado' in self.resumen:
                    self.resumen['netsuite_procesado'].to_excel(writer, sheet_name='NetSuite_Procesado', index=False)

                resumen_df.to_excel(writer, sheet_name="Resumen", index=False)

            self.mostrar_resumen_en_interfaz(resumen_df)

            messagebox.showinfo("Éxito", f"Archivo exportado exitosamente:\n{ruta}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {str(e)}")

    ###########################################################################
    # CREAR NOTEBOOK COMPLETO
    ###########################################################################
    def _create_results_notebook(self):
        self.notebook = ttk.Notebook(self.window)
        self.notebook.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)

        # Tab 1: Medios de Pago
        self._add_tab("🔄 Medios de Pago", self.resumen.get("medios_pago", pd.DataFrame()))

              # Tab extra SOLO para BR — Medios de Pago (Installments)
        if self.pais == "BR" and "medios_pago_br" in self.resumen:
            self._add_tab("💳 Medios Pago BR (Installments)", self.resumen.get("medios_pago_br", pd.DataFrame()))

        # Tab 2: Cuentas Contables
        self._add_tab("📊 Cuentas Contables", self.resumen.get("cuentas_contables", pd.DataFrame()))

        # Tab 3: Conciliación Concepto
        self._add_tab("📝 Conciliación por Concepto", self.resumen.get("conciliacion_concepto", pd.DataFrame()))

        # Tab 4: BBDD Clasificado
        self._add_tab("📋 BBDD Clasificado", self.resumen.get("bbdd_clasificado", pd.DataFrame()), limit=1000)

        # Tab 5: NetSuite Procesado
        self._add_tab("📄 NetSuite Procesado", self.resumen.get("netsuite_procesado", pd.DataFrame()), limit=1000)

        # Tab 6: Resumen Clásico — visible en pantalla
        self.tab_resumen = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_resumen, text="📘 Resumen")
        tk.Label(self.tab_resumen, text="El Resumen clásico aparecerá aquí luego de exportar.",
                 font=("Helvetica", 12)).pack(pady=30)

    ###########################################################################
    # FUNCIÓN GENÉRICA PARA AGREGAR TABS
    ###########################################################################
    def _add_tab(self, titulo, df, limit=None):
        frame = ttk.Frame(self.notebook)

        if df.empty:
            tk.Label(frame, text=f"No hay datos para {titulo}",
                     font=("Helvetica", 12), fg="orange").pack(expand=True)
        else:
            self._create_data_table(frame, df, titulo, limit_rows=limit)

        self.notebook.add(frame, text=titulo)

    ###########################################################################
    # INSERTAR EL RESUMEN EN LA INTERFAZ
    ###########################################################################
    def mostrar_resumen_en_interfaz(self, resumen_df):
        """Muestra el resumen clásico dentro de la pestaña 'Resumen' en la interfaz."""
        for widget in self.tab_resumen.winfo_children():
            widget.destroy()

        frame = ttk.Frame(self.tab_resumen)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Scroll
        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Crear tabla estilo simple
        for index, row in resumen_df.iterrows():
            lbl_concepto = tk.Label(scroll_frame, text=row["Concepto"], font=("Helvetica", 10, "bold"), anchor="w")
            lbl_valor = tk.Label(scroll_frame, text=row["Valor"], font=("Helvetica", 10), anchor="w")

            lbl_concepto.grid(row=index, column=0, sticky="w", padx=5, pady=2)
            lbl_valor.grid(row=index, column=1, sticky="w", padx=20, pady=2)

    ###########################################################################
    # TABLA DINÁMICA
    ###########################################################################
    def _create_data_table(self, parent, dataframe, title, limit_rows=None):
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        if dataframe.empty:
            tk.Label(main_frame, text=f"No hay datos para {title}", 
                     font=("Helvetica", 12), fg="orange").pack()
            return

        # --- SECCIÓN DE ESTADÍSTICAS (MODIFICADA PARA SER DINÁMICA) ---
        stats_frame = ttk.LabelFrame(main_frame, text=f"Estadísticas - {title}")
        stats_frame.pack(fill='x', pady=(0, 10))
        
        # Variable dinámica para el texto
        self.stats_var = tk.StringVar()
        
        # Label usando textvariable en lugar de text fijo
        tk.Label(stats_frame, textvariable=self.stats_var, 
                 font=("Helvetica", 10, "bold")).pack()

        # FUNCIÓN QUE REPLICA TU LÓGICA ORIGINAL PERO DINÁMICA
        def recalcular_estadisticas(df_actual):
            total = len(df_actual)
            
            if "Diferencia" in df_actual.columns:
                # Nos aseguramos de tratar la columna como números para evitar errores
                col_diff = pd.to_numeric(df_actual["Diferencia"], errors='coerce').fillna(0)
                
                con_diff = (col_diff != 0).sum()
                sin_diff = (col_diff == 0).sum()
                
                txt = f"Total: {total} | Con diferencias: {con_diff} | Sin diferencias: {sin_diff}"
                
                # Opcional: Agregar indicador si hay filtro activo
                if len(dataframe) > total:
                    txt += "  (Filtro Activo 🔍)"
            else:
                txt = f"Total: {total}"
                
            self.stats_var.set(txt)

        # --- CREACIÓN DEL TREEVIEW (IGUAL QUE TU CÓDIGO) ---
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill='both', expand=True)
        
        scroll_y = ttk.Scrollbar(table_frame)
        scroll_y.pack(side='right', fill='y')
        scroll_x = ttk.Scrollbar(table_frame, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')
        
        tree = ttk.Treeview(
            table_frame,
            columns=list(dataframe.columns),
            show='headings',
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        tree.pack(fill='both', expand=True)
        
        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)

        # Configurar columnas
        for col in dataframe.columns:
            max_width = max(len(str(col)), 
                          max([len(str(v)) for v in dataframe[col].astype(str)[:100]], default=0))
            tree.column(col, width=min(max_width * 8, 250), anchor='center')
            # IMPORTANTE: El encabezado ahora lo maneja el FilterManager en su __init__
        
        # Configurar Tags de colores (Necesarios para que el Manager los pinte)
        tree.tag_configure('conciliado', background='#d4edda', foreground='#000000')
        tree.tag_configure('diferencia', background='#fff3cd', foreground='#000000')

        # === CONEXIÓN DEL FILTRO ===
        # 1. Instanciamos el manager pasando la función de recálculo
        manager = TreeviewFilterManager(tree, dataframe, on_update_callback=recalcular_estadisticas)
        
        # 2. Inicializamos la vista (esto llenará la tabla y pondrá el texto inicial)
        manager._refresh_tree()
    

    def generar_resumen_clasico(self, df_ns, df_bbdd, df_conciliado, df_cuentas_contables):
        """Genera el resumen clásico exactamente como en tu versión original."""
        resumen_data = []

        # ==========================================
        # FECHA DE PROCESAMIENTO
        # ==========================================
        resumen_data.append(["Fecha de procesamiento", pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")])
        resumen_data.append(["", ""])

        # ==========================================
        # BBDD CLASIFICADO
        # ==========================================
        if isinstance(df_bbdd, pd.DataFrame) and not df_bbdd.empty:
            resumen_data.append(["=== BBDD CLASIFICADO ===", ""])
            resumen_data.append(["Total registros", len(df_bbdd)])
            resumen_data.append(["Total columnas", len(df_bbdd.columns)])
            resumen_data.append(["", ""])

        # ==========================================
        # NETSUITE PROCESADO
        # ==========================================
        if isinstance(df_ns, pd.DataFrame) and not df_ns.empty:
            resumen_data.append(["=== NETSUITE PROCESADO ===", ""])
            resumen_data.append(["Total registros", len(df_ns)])
            resumen_data.append(["Total columnas", len(df_ns.columns)])
            resumen_data.append(["", ""])

        # ==========================================
        # CUENTAS CONTABLES resumidas
        # ==========================================
        if isinstance(df_cuentas_contables, pd.DataFrame) and not df_cuentas_contables.empty:
            resumen_data.append(["=== CONCILIACIÓN CUENTAS CONTABLES ===", ""])

            for _, row in df_cuentas_contables.iterrows():
                cuenta = str(row.get("Cuenta Contable", ""))
                val_bbdd = float(row.get("Valor_BBDD", 0))
                resumen_data.append([
                    cuenta,
                    f"${val_bbdd:,.2f}"
                ])

            resumen_data.append(["", ""])

        # ==========================================
        # CLASIFICACIÓN DINÁMICA POR CUENTAS (wide)
        # ==========================================
        if isinstance(df_bbdd, pd.DataFrame) and not df_bbdd.empty:
            resumen_data.append(["=== CLASIFICACIÓN CUENTAS CONTABLES ===", ""])

            cols_cc = [c for c in df_bbdd.columns if str(c).strip().isdigit() or str(c)[:2].isdigit()]

            for col in cols_cc:
                serie = pd.to_numeric(df_bbdd[col], errors="coerce").fillna(0)
                total = float(serie.sum())
                registros = int((serie != 0).sum())
                resumen_data.append([col, f"${total:,.2f} ({registros} reg)"])

        # Convertir a DataFrame
        resumen_df = pd.DataFrame(resumen_data, columns=["Concepto", "Valor"])
        return resumen_df

def exportar_resultados(self):
    """Exporta los resultados a Excel con manejo de DataFrames vacíos"""
    # Cambiar el nombre del archivo según el país
    pais_nombre = getattr(self, 'pais', 'General')
    nombre_archivo = f"Conciliacion_Ingresos_{pais_nombre}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx"
    
    ruta = filedialog.asksaveasfilename(
        initialfile=nombre_archivo,
        defaultextension=".xlsx",
        filetypes=[("Archivos Excel", "*.xlsx")]
    )
    
    if ruta:
        try:
            with pd.ExcelWriter(ruta, engine='openpyxl') as writer:
                hojas_exportadas = 0
                
                # Función helper para crear DataFrame informativo vacío
                def crear_df_info_vacio(tipo_conciliacion):
                    return pd.DataFrame({
                        'Mensaje': [f'No hay datos disponibles para {tipo_conciliacion}'],
                        'Posibles_Causas': ['Archivos sin datos coincidentes o error en procesamiento'],
                        'Fecha_Proceso': [pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')]
                    })
                
                # EXPORTAR CADA HOJA - SIEMPRE SE EXPORTA ALGO
                # Medios de Pago
                df_medios = self.resumen.get('medios_pago', pd.DataFrame())
                if isinstance(df_medios, pd.DataFrame) and not df_medios.empty:
                    df_medios.to_excel(writer, sheet_name='Medios_Pago', index=False)
                else:
                    crear_df_info_vacio('Medios de Pago').to_excel(writer, sheet_name='Medios_Pago', index=False)
                hojas_exportadas += 1
                
                # Cuentas Contables  
                df_cuentas = self.resumen.get('cuentas_contables', pd.DataFrame())
                if isinstance(df_cuentas, pd.DataFrame) and not df_cuentas.empty:
                    df_cuentas.to_excel(writer, sheet_name='Cuentas_Contables', index=False)
                else:
                    crear_df_info_vacio('Cuentas Contables').to_excel(writer, sheet_name='Cuentas_Contables', index=False)
                hojas_exportadas += 1
                
                # Conciliación por Concepto - SIEMPRE SE EXPORTA
                df_concepto = self.resumen.get('conciliacion_concepto', pd.DataFrame())
                if isinstance(df_concepto, pd.DataFrame) and not df_concepto.empty:
                    df_concepto.to_excel(writer, sheet_name='Conciliacion_Concepto', index=False)
                else:
                    crear_df_info_vacio('Conciliación por Concepto').to_excel(writer, sheet_name='Conciliacion_Concepto', index=False)
                hojas_exportadas += 1
                
                # BBDD Clasificado (solo si tiene datos)
                df_bbdd = self.resumen.get('bbdd_clasificado', pd.DataFrame())
                if isinstance(df_bbdd, pd.DataFrame) and not df_bbdd.empty:
                    df_bbdd.head(10000).to_excel(writer, sheet_name='BBDD_Clasificado', index=False)
                    hojas_exportadas += 1
                
                # NetSuite Procesado (solo si tiene datos)
                df_ns = self.resumen.get('netsuite_procesado', pd.DataFrame())
                if isinstance(df_ns, pd.DataFrame) and not df_ns.empty:
                    df_ns.head(10000).to_excel(writer, sheet_name='NetSuite_Procesado', index=False)
                    hojas_exportadas += 1
                
                                # Armar dataframes necesarios para el resumen clásico
                df_conciliado = df_bbdd  # conciliación real proviene de BBDD_Clasificado
                df_cuentas_contables = df_cuentas  # totales por cuenta

                # Crear hoja de resumen clásico EXACTA como antes
                resumen_df = self.generar_resumen_clasico(
                    df_ns=df_ns,
                    df_bbdd=df_bbdd,
                    df_conciliado=df_conciliado,
                    df_cuentas_contables=df_cuentas_contables
                )

                # Exportar al Excel
                resumen_df.to_excel(writer, sheet_name="Resumen", index=False)
                hojas_exportadas += 1
            
            # Mensaje de éxito más informativo
            mensaje_exito = f"✅ Archivo exportado exitosamente:\n{ruta}\n\n"
            mensaje_exito += f"📊 Hojas exportadas: {hojas_exportadas}\n"
            
            # Contar registros por hoja
            for nombre, df in [
                ('Medios de Pago', self.resumen.get('medios_pago', pd.DataFrame())),
                ('Cuentas Contables', self.resumen.get('cuentas_contables', pd.DataFrame())),
                ('Conciliación por Concepto', self.resumen.get('conciliacion_concepto', pd.DataFrame()))
            ]:
                if isinstance(df, pd.DataFrame):
                    if df.empty:
                        mensaje_exito += f"• {nombre}: Sin datos\n"
                    else:
                        mensaje_exito += f"• {nombre}: {len(df)} registros\n"
            
            messagebox.showinfo("Éxito", mensaje_exito)
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ No se pudo exportar: {str(e)}")


def _label_to_wide_col(label: str) -> str:
    """
    Convierte un label de cuenta (NS o relaciones) a nombre de columna estilo wide.
    Ej: '42040 Agregador - Ingresos (PSP) : Comision transferencias FX'
        -> '42040_Comision_transferencias_FX'
    """
    m = re.match(r'^\s*(\d{4,5})', str(label or ""))
    codigo = m.group(1) if m else "00000"
    parte = str(label).split(":", 1)[-1] if ":" in str(label) else str(label)
    slug = "_".join(re.findall(r"[A-Za-z0-9]+", parte)).strip("_")
    return f"{codigo}_{slug}" if slug else codigo


def _extract_code_from_label(label: str):
    """Devuelve el código de cuenta (4–5 dígitos) desde un label '42040 ...' o None."""
    m = re.match(r'^\s*(\d{4,5})', str(label or ""))
    return m.group(1) if m else None

def _crear_hoja_resumen_mejorada(self, writer):
    """Hoja de resumen dinámica: BBDD + Relaciones + ReglasV2 + NetSuite + comparativo."""
    try:
        resumen_data = []

        # === Encabezado / estadísticas de cada componente ===
        resumen_data.append(['=== ESTADÍSTICAS GENERALES ===', ''])
        resumen_data.append(['Fecha de procesamiento', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')])
        resumen_data.append(['País', getattr(self, 'pais', 'No especificado')])
        resumen_data.append(['', ''])

        componentes = [
            ('medios_pago', 'MEDIOS DE PAGO'),
            ('cuentas_contables', 'CUENTAS CONTABLES'),
            ('conciliacion_concepto', 'CONCILIACIÓN POR CONCEPTO'),
            ('bbdd_clasificado', 'BBDD CLASIFICADO'),
            ('netsuite_procesado', 'NETSUITE PROCESADO'),
        ]

        for key, titulo in componentes:
            df = self.resumen.get(key, pd.DataFrame())
            resumen_data.append([f'=== {titulo} ===', ''])
            if isinstance(df, pd.DataFrame):
                if df.empty:
                    resumen_data.append(['Estado', 'Sin datos disponibles'])
                    resumen_data.append(['Registros', '0'])
                else:
                    resumen_data.append(['Estado', 'Datos disponibles'])
                    resumen_data.append(['Total registros', len(df)])
                    resumen_data.append(['Total columnas', len(df.columns)])
                    if 'Diferencia' in df.columns:
                        dif = pd.to_numeric(df['Diferencia'], errors='coerce').fillna(0)
                        resumen_data.append(['Registros con diferencias', int((dif != 0).sum())])
                        resumen_data.append(['Registros sin diferencias', int((dif == 0).sum())])
                        resumen_data.append(['Total diferencias', f"${dif.sum():,.2f}"])
            else:
                resumen_data.append(['Estado', f'Tipo no válido: {type(df)}'])
                resumen_data.append(['Registros', 'N/A'])
            resumen_data.append(['', ''])

        # === CLASIFICACIÓN CUENTAS CONTABLES (BBDD WIDE DINÁMICO) ===
        bbdd_class = self.resumen.get('bbdd_clasificado', pd.DataFrame())
        if isinstance(bbdd_class, pd.DataFrame) and not bbdd_class.empty:
            resumen_data.append(['=== CLASIFICACIÓN CUENTAS CONTABLES (BBDD) ===', ''])

            # 1) Detectar columnas que representan cuentas contables en el wide: 42001_, 42040_, etc.
            cols_cc = [c for c in bbdd_class.columns if re.match(r'^\s*\d{4,5}\b', str(c))]

            # 2) Forzar presencia de cuentas definidas por Relaciones o ReglasV2 aunque ese día estén en 0
            try:
                from gestion_relaciones import cargar_relaciones
                rels = cargar_relaciones()
                for r in rels:
                    label = (r.get("cuenta_label") or r.get("cuenta") or "").strip()
                    if not label:
                        continue
                    col = _label_to_wide_col(label)
                    if col not in bbdd_class.columns:
                        bbdd_class[col] = 0.0
                    if col not in cols_cc:
                        cols_cc.append(col)
            except Exception as e:
                print(f"[Resumen] Aviso al leer relaciones: {e}")

            try:
                if os.path.exists("rules_v2.json"):
                    with open("rules_v2.json", "r", encoding="utf-8") as f:
                        reglas_v2 = json.load(f)
                    for r in reglas_v2:
                        act = (r.get("action") or {})
                        labels = []
                        if act.get("route") == "assign" and act.get("assign_to"):
                            labels.append(act["assign_to"])
                        elif act.get("route") == "split":
                            for it in act.get("split", []):
                                if it.get("account"):
                                    labels.append(it["account"])
                        for label in labels:
                            col = _label_to_wide_col(label)
                            if col not in bbdd_class.columns:
                                bbdd_class[col] = 0.0
                            if col not in cols_cc:
                                cols_cc.append(col)
            except Exception as e:
                print(f"[Resumen] Aviso al leer rules_v2.json: {e}")

            # 3) Ordenar por código y nombre
            def _sort_key(col):
                m = re.match(r'^\s*(\d{4,5})', str(col))
                num = int(m.group(1)) if m else 99999
                return (num, str(col))
            cols_cc = sorted(set(cols_cc), key=_sort_key)

            # 4) Imprimir totales BBDD wide
            for col in cols_cc:
                serie = pd.to_numeric(bbdd_class[col], errors='coerce').fillna(0)
                total = serie.sum()
                registros = int((serie != 0).sum())
                resumen_data.append([str(col), f"${total:,.2f} ({registros} reg)"])

            resumen_data.append(['', ''])

        # === CUENTAS CONTABLES (SOLO NETSUITE) ===
        df_ns = self.resumen.get('netsuite_procesado', pd.DataFrame())
        if isinstance(df_ns, pd.DataFrame) and not df_ns.empty:
            resumen_data.append(['=== CUENTAS CONTABLES (NETSUITE) ===', ''])

            # Detectar columna de monto en NS
            ns_amount_col = None
            for cand in ['Amount', 'Sum of Subtotal', 'Subtotal', 'Importe', 'Monto']:
                if cand in df_ns.columns:
                    ns_amount_col = cand
                    break

            if ns_amount_col and 'Account' in df_ns.columns:
                # Agrupar directamente sin renombrar
                tot_ns = df_ns.groupby('Account', as_index=False)[ns_amount_col].sum()
                
                for _, row in tot_ns.iterrows():
                    # Usar el nombre original de la columna
                    resumen_data.append([str(row['Account']), f"${row[ns_amount_col]:,.2f}"])
            else:
                resumen_data.append(['Aviso', 'No encontré columnas Account/Amount en NS'])
            resumen_data.append(['', ''])

        # === COMPARATIVO BBDD vs NETSUITE POR CÓDIGO ===
        if (isinstance(bbdd_class, pd.DataFrame) and not bbdd_class.empty) or (isinstance(df_ns, pd.DataFrame) and not df_ns.empty):
            resumen_data.append(['=== COMPARATIVO BBDD vs NETSUITE (por código) ===', ''])

            # 1) Totales BBDD por código (suma de todas las columnas que comiencen con ese código)
            bbdd_por_codigo = {}
            if isinstance(bbdd_class, pd.DataFrame) and not bbdd_class.empty:
                for col in bbdd_class.columns:
                    m = re.match(r'^\s*(\d{4,5})\b', str(col))
                    if not m:
                        continue
                    code = m.group(1)
                    bbdd_por_codigo.setdefault(code, 0.0)
                    bbdd_por_codigo[code] += pd.to_numeric(bbdd_class[col], errors='coerce').fillna(0).sum()

            # 2) Totales NS por código (parseando Account)
            ns_por_codigo = {}
            if isinstance(df_ns, pd.DataFrame) and not df_ns.empty:
                amount_col = None
                for cand in ['Amount', 'Sum of Subtotal', 'Subtotal', 'Importe', 'Monto']:
                    if cand in df_ns.columns:
                        amount_col = cand
                        break
                if amount_col and 'Account' in df_ns.columns:
                    for _, row in df_ns[['Account', amount_col]].iterrows():
                        code = _extract_code_from_label(row['Account'])
                        if not code:
                            continue
                        ns_por_codigo.setdefault(code, 0.0)
                        ns_por_codigo[code] += pd.to_numeric(row[amount_col], errors='coerce') if pd.notna(row[amount_col]) else 0.0

            # 3) Unir todos los códigos y mostrar diferencias
            all_codes = sorted(set(bbdd_por_codigo.keys()) | set(ns_por_codigo.keys()))
            for code in all_codes:
                v_bbdd = bbdd_por_codigo.get(code, 0.0)
                v_ns = ns_por_codigo.get(code, 0.0)
                diff = v_bbdd - v_ns
                resumen_data.append([f"Código {code} (BBDD vs NS)", f"${v_bbdd:,.2f} vs ${v_ns:,.2f}  →  Δ ${diff:,.2f}"])
            resumen_data.append(['', ''])

        # === Pie de página ===
        resumen_data.append(['=== INFORMACIÓN DEL SISTEMA ===', ''])
        resumen_data.append(['Módulo', f"conciliador{getattr(self, 'pais', 'XX')}.py"])
        resumen_data.append(['Versión interfaz', 'rev.py v1.1'])
        resumen_data.append(['Soporte archivos', 'CSV, Excel .xlsx/.xls universal'])

        # Exportar
        df_resumen = pd.DataFrame(resumen_data, columns=['Concepto', 'Valor'])
        df_resumen.to_excel(writer, sheet_name='Resumen', index=False)
        print("✅ Exportada hoja de resumen mejorada")

    except Exception as e:
        print(f"⚠️ Error creando hoja de resumen: {str(e)}")
        df_basico = pd.DataFrame({
            'Mensaje': ['Error creando resumen detallado'],
            'Error': [str(e)],
            'Fecha': [pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')]
        })
        df_basico.to_excel(writer, sheet_name='Resumen', index=False)


# ================================================
# VENTANA DE RESULTADOS
# ================================================
class ResultWindow:
    def __init__(self, parent, resumen_df, pais, archivos_info, tasa_conversion=None):
        self.parent = parent
        self.resumen_df = resumen_df
        self.pais = pais
        self.archivos_info = archivos_info
        self.tasa_conversion = tasa_conversion
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def setup_ui(self):
        """Configura la interfaz de resultados"""
        self.window.title(f"Resultado Conciliación - {self.pais}")
        self.window.geometry("1400x900")
        self.window.minsize(800, 600)
        
        # Fondo morado
        self.window.configure(bg="#4a0a7c")
        
        tk.Label(self.window, text="Ventana de resultados - En desarrollo", 
                font=("Helvetica", 12, "bold"), bg="#4a0a7c", fg="#ffffff").pack(pady=50)
        
        ttk.Button(self.window, text="Cerrar", style="Accent.TButton",
                  command=self.window.destroy).pack(pady=20)
        
        # Aplicar fondo morado recursivamente
        AppStyle.apply_bg_recursive(self.window, "#4a0a7c")

# ================================================
# ENTRADA PRINCIPAL
# ================================================
def start_application():
    root = tk.Tk()
    AppStyle.apply(root)  # <<--- APLICAMOS ESTILOS MODERNOS
    app = ConciliadorApp(root)
    root.mainloop()

if __name__ == "__main__":
    AuthManager.initialize_users()
    root = tk.Tk()
    AppStyle.apply(root)  # <<--- estilos también en el login
    LoginWindow(root, start_application)
    root.mainloop()