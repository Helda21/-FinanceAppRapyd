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
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import hashlib
import json
import os
import pyexcel as pe
from pathlib import Path
import sys
import conciliacionTPV as cf
import conciliadorPA as cpPA
import conciliadorCL as cpCL
import conciliadorPE as cpPE
import pandas as pd
import importlib
import sys, os
from gestion_relaciones import RelacionesWindow 




def resource_path(relative_path):
    """Devuelve la ruta absoluta del recurso, compatible con PyInstaller o ejecución normal."""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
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
        """Carga y muestra el logo si existe"""
        try:
            logo_path = resource_path(os.path.join("Logos", "logo.png"))
            logo = Image.open(logo_path).resize(size)
            logo_img = ImageTk.PhotoImage(logo)
            logo_label = tk.Label(parent, image=logo_img)
            logo_label.image = logo_img
            logo_label.grid(row=row, column=column, pady=15)
            return logo_label
        except Exception as e:
            print(f"Error cargando logo: {e}")
            fallback = tk.Label(parent, text="PAYU", font=("Helvetica", 14, "bold"))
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
        self.root = root
        self.on_login_success = on_login_success
        self.setup_ui()

    def setup_ui(self):
        self.root.title("PayU - Autenticación")
        self.root.geometry("400x500")
        self.root.minsize(350, 450)
        
        # Configuración del grid
        for i in range(6):
            self.root.grid_rowconfigure(i, weight=1 if i in [0, 5] else 0)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Logo
        UIUtils.load_logo(self.root, row=0, column=0)
        
        # Frame de login
        self._create_login_frame()
        
        # Botones adicionales
        self._create_action_buttons()
        
        # Footer
        tk.Label(self.root, text="Versión 1.1 - PayU LATAM", 
                font=("Helvetica", 8), fg="gray").grid(row=5, column=0, pady=10)
        
        UIUtils.center_window(self.root)

    def _create_login_frame(self):
        """Crea el frame de login"""
        login_frame = tk.LabelFrame(self.root, text="Iniciar Sesión", 
                                   font=("Helvetica", 10, "bold"))
        login_frame.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        login_frame.grid_columnconfigure(1, weight=1)
        
        tk.Label(login_frame, text="Usuario:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.user_entry = ttk.Entry(login_frame)
        self.user_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        tk.Label(login_frame, text="Contraseña:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.pass_entry = ttk.Entry(login_frame, show="*")
        self.pass_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Button(login_frame, text="Ingresar", command=self.login).grid(
            row=2, column=0, columnspan=2, pady=10, sticky="ew")

    def _create_action_buttons(self):
        """Crea los botones de acción"""
        buttons_frame = tk.Frame(self.root)
        buttons_frame.grid(row=2, column=0, pady=10, sticky="ew")
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(buttons_frame, text="Cambiar Contraseña", 
                  command=self.open_change_password).grid(row=0, column=0, padx=5, sticky="ew")
        ttk.Button(buttons_frame, text="Recuperar Acceso", 
                  command=self.open_recover_password).grid(row=0, column=1, padx=5, sticky="ew")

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
        self.window.title("Cambiar Contraseña")
        self.window.geometry("400x300")
        self.setup_ui()

    def setup_ui(self):
        # Configuración del grid
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_rowconfigure(4, weight=1)
        self.window.grid_columnconfigure(0, weight=1)
        
        # Logo pequeño
        UIUtils.load_logo(self.window, size=(100, 50), row=0, column=0)

        # Frame de cambio de contraseña
        self._create_change_form()
        
        # Botones
        self._create_buttons()
        
        UIUtils.center_window(self.window)

    def _create_change_form(self):
        """Crea el formulario de cambio de contraseña"""
        change_frame = tk.LabelFrame(self.window, text="Cambiar Contraseña", 
                                   font=("Helvetica", 10, "bold"))
        change_frame.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        change_frame.grid_columnconfigure(1, weight=1)
        
        fields = [
            ("Usuario:", "user_entry"),
            ("Contraseña Actual:", "current_pass_entry"),
            ("Nueva Contraseña:", "new_pass_entry"),
            ("Confirmar Nueva:", "confirm_pass_entry")
        ]
        
        for i, (label_text, attr_name) in enumerate(fields):
            tk.Label(change_frame, text=label_text).grid(row=i, column=0, padx=5, pady=5, sticky="e")
            entry = ttk.Entry(change_frame, show="*" if "pass" in attr_name else None)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
            setattr(self, attr_name, entry)

    def _create_buttons(self):
        """Crea los botones de acción"""
        buttons_frame = tk.Frame(self.window)
        buttons_frame.grid(row=2, column=0, pady=10, sticky="ew")
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(buttons_frame, text="Cambiar", command=self.change_password).grid(
            row=0, column=0, padx=5, sticky="ew")
        ttk.Button(buttons_frame, text="Cancelar", command=self.window.destroy).grid(
            row=0, column=1, padx=5, sticky="ew")

    def change_password(self):
        # Obtener valores
        username = self.user_entry.get()
        current_pass = self.current_pass_entry.get()
        new_pass = self.new_pass_entry.get()
        confirm_pass = self.confirm_pass_entry.get()

        # Validaciones
        if not all([username, current_pass, new_pass, confirm_pass]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        if new_pass != confirm_pass:
            messagebox.showerror("Error", "Las nuevas contraseñas no coinciden")
            return

        # Verificar usuario y contraseña actual
        users = AuthManager.load_users()
        if username not in users:
            messagebox.showerror("Error", "Usuario no encontrado")
            return

        if users[username]["password"] != AuthManager.hash_password(current_pass):
            messagebox.showerror("Error", "Contraseña actual incorrecta")
            return

        # Cambiar contraseña
        users[username]["password"] = AuthManager.hash_password(new_pass)
        AuthManager.save_users(users)
        messagebox.showinfo("Éxito", "Contraseña cambiada exitosamente")
        self.window.destroy()

class RecoverPasswordWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Recuperar Contraseña")
        self.window.geometry("400x350")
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
        
        fields = [
            ("Usuario:", "user_entry"),
            ("Email registrado:", "email_entry"),
            ("Código de recuperación:", "code_entry"),
            ("Nueva Contraseña:", "new_pass_entry"),
            ("Confirmar Nueva:", "confirm_pass_entry")
        ]
        
        for i, (label_text, attr_name) in enumerate(fields):
            tk.Label(recover_frame, text=label_text).grid(row=i, column=0, padx=5, pady=5, sticky="e")
            entry = ttk.Entry(recover_frame, show="*" if "pass" in attr_name else None)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
            setattr(self, attr_name, entry)
        
        # Información del código
        tk.Label(self.window, text="Contacte al administrador para obtener el código", 
                font=("Helvetica", 8), fg="gray").grid(row=2, column=0, pady=5)
        
        # Botones
        buttons_frame = tk.Frame(self.window)
        buttons_frame.grid(row=3, column=0, pady=10, sticky="ew")
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(buttons_frame, text="Recuperar", command=self.recover_password).grid(
            row=0, column=0, padx=5, sticky="ew")
        ttk.Button(buttons_frame, text="Cancelar", command=self.window.destroy).grid(
            row=0, column=1, padx=5, sticky="ew")
        
        UIUtils.center_window(self.window)

    def recover_password(self):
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

# ================================================
# APLICACIÓN PRINCIPAL
# ================================================
class ConciliadorApp:
    def __init__(self, root):
        self.root = root
        self.file_manager = FileManager()
        self.setup_main_ui()

    def setup_main_ui(self):
        """Configura la interfaz principal"""
        self.root.title("Conciliador LATAM - Universal")
        self.root.geometry("500x700")
        self.root.minsize(400, 550)
        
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

    def _create_title_section(self):
        """Crea la sección del título"""
        titulo_frame = tk.Frame(self.root)
        titulo_frame.grid(row=1, column=0, pady=10, sticky="ew")
        
        tk.Label(titulo_frame, text="PAYU - Conciliador LATAM", 
                font=("Helvetica", 14, "bold")).pack()
        
        tk.Label(titulo_frame, text="🚀 Con soporte universal de archivos", 
                font=("Helvetica", 10, "italic"), fg="blue").pack()

    def _create_info_section(self):
        """Crea la sección informativa"""
        info_frame = tk.Frame(self.root, relief=tk.RAISED, bd=2, bg="#e8f4fd")
        info_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
        
        tk.Label(info_frame, text="📋 FORMATOS SOPORTADOS", 
                font=("Helvetica", 11, "bold"), bg="#e8f4fd").pack(pady=(10, 5))
        
        tk.Label(info_frame, text="• CSV: Separadores automáticos (,;|\\t) • Codificación inteligente", 
                font=("Helvetica", 9), bg="#e8f4fd").pack()
        
        tk.Label(info_frame, text="• Excel: .xlsx (moderno) • .xls (97-2003) • .xlsm/.xlsb", 
                font=("Helvetica", 9), bg="#e8f4fd").pack(pady=(0, 10))

    def _create_countries_section(self):
        """Crea la sección de países"""
        # Frame con scroll para países
        canvas = tk.Canvas(self.root)
        scrollbar_main = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar_main.set)

        canvas.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
        scrollbar_main.grid(row=3, column=1, sticky="ns")

        # Botones de países
        paises = ["AR", "PE", "CO", "BR", "CL", "MX", "PA"]
        for i, pais in enumerate(paises):
            text = f"🇵🇪 Conciliación PSP {pais} (con conversión USD)" if pais == "PE" else f"🌎 Conciliación PSP {pais}"
            btn = ttk.Button(scrollable_frame, text=text, 
                           command=lambda p=pais: self.abrir_ventana_pais(p))
            btn.grid(row=i, column=0, pady=5, padx=10, sticky="ew")
            scrollable_frame.grid_columnconfigure(0, weight=1)

        # Binding para scroll con mouse wheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def abrir_ventana_pais(self, pais):
        """Abre la ventana de selección para un país"""
        ConciliationSelector(self.root, pais)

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
        
        # Botones
        if self.pais == "PA":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos
            )
        elif self.pais == "CL":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos
            )
        elif self.pais == "PE":
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=self.abrir_ingresos
            )             
        else:
            btn_ingresos = tk.Button(
                self.window,
                text="Conciliación Ingresos",
                command=lambda: messagebox.showinfo(
                    "Info: Funcionalidad en desarrollo",
                    f"La conciliación de ingresos para {self.pais} aún no está disponible."
                )
            )
        
        btn_ingresos.pack(pady=10, padx=20, fill=tk.X)
        
        btn_tpv = tk.Button(
            self.window,
            text="Conciliación TPV",
            command=self.abrir_tpv
        )
        btn_tpv.pack(pady=10, padx=20, fill=tk.X)
        
        btn_volver = tk.Button(
            self.window,
            text="Volver Atrás",
            command=self.window.destroy
        )
        btn_volver.pack(pady=10, padx=20, fill=tk.X)

    def abrir_tpv(self):
        """Abre la ventana de conciliación TPV"""
        self.window.destroy()
        if self.pais == "PE":
            TasaInputWindow(self.parent, self.pais)
        else:
            ResultWindowTPV(self.parent, self.pais)

    def abrir_ingresos(self):
        """Abre la ventana de conciliación de ingresos"""
        self.window.destroy()
        if self.pais == "PE":
            TasaInputWindow(self.parent, self.pais, ingresos=True)
        else:
            IngresosWindow(self.parent, self.pais)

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
        
        ttk.Button(frame_botones, text="✅ Confirmar", command=self.confirmar).grid(
                  row=0, column=0, padx=5, sticky="ew")
        ttk.Button(frame_botones, text="❌ Cancelar", command=self.window.destroy).grid(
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
class ResultWindowTPV:
    def __init__(self, parent, pais, tasa_conversion=None):
        self.parent = parent
        self.pais = pais
        self.tasa_conversion = tasa_conversion
        self.file_manager = FileManager()
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def setup_ui(self):
        """Configura la interfaz principal de conciliación"""
        self.window.title(f"Conciliación PSP - {self.pais}")
        self.window.geometry("600x800")
        self.window.minsize(400, 600)
        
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
        header_label = tk.Label(self.window, text=f"Conciliación para {self.pais}", 
                              font=("Helvetica", 12, "bold"))
        header_label.grid(row=0, column=0, pady=10, padx=20, sticky="ew")

        if self.pais == "PE" and self.tasa_conversion:
            tasa_label = tk.Label(self.window, text=f"Tasa de conversión aplicada: {self.tasa_conversion}", 
                                fg="blue", font=("Helvetica", 10))
            tasa_label.grid(row=1, column=0, pady=5, padx=20, sticky="ew")

    def _create_format_info(self):
        """Crea la información sobre formatos soportados"""
        formatos_frame = tk.Frame(self.window, relief=tk.RAISED, bd=1, bg="#f0f0f0")
        formatos_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
        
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
        frame_botones_archivos.grid(row=3, column=0, pady=20, padx=20, sticky="ew")
        frame_botones_archivos.grid_columnconfigure(0, weight=1)
        
        ttk.Button(frame_botones_archivos, text="📁 Cargar archivo NetSuite (CSV/Excel)", 
                  command=lambda: self._seleccionar_archivo("ns")).grid(
                  row=0, column=0, pady=5, sticky="ew")
        
        ttk.Button(frame_botones_archivos, text="📊 Cargar archivo BBDD (CSV/Excel)", 
                  command=lambda: self._seleccionar_archivo("bbdd")).grid(
                  row=1, column=0, pady=5, sticky="ew")
        
        # Botón especial para lista de pagadores AR
        if self.pais == "AR":
            ttk.Button(self.window, text="📝 Cargar lista de pagadores AR (CSV/Excel)", 
                      command=self._seleccionar_lista_ar).grid(
                      row=4, column=0, pady=5, padx=20, sticky="ew")

    def _create_status_frame(self):
        """Crea el frame de estado de archivos"""
        self.status_frame = tk.LabelFrame(self.window, text="Estado de Archivos", 
                                         font=("Helvetica", 10, "bold"))
        self.status_frame.grid(row=6, column=0, pady=15, padx=20, sticky="ew")
        self.status_frame.grid_columnconfigure(0, weight=1)
        self.status_frame.grid_columnconfigure(1, weight=1)

        # Labels para mostrar información de archivos
        self.status_ns_label = tk.Label(self.status_frame, text="NetSuite: No cargado", 
                                       font=("Helvetica", 9), fg="red", justify=tk.LEFT)
        self.status_ns_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.status_bbdd_label = tk.Label(self.status_frame, text="BBDD: No cargado", 
                                         font=("Helvetica", 9), fg="red", justify=tk.LEFT)
        self.status_bbdd_label.grid(row=0, column=1, padx=10, pady=5, sticky="w")

        # Label para lista AR
        self.status_lista_ar_label = tk.Label(self.status_frame, text="Lista AR: No cargada", 
                                             font=("Helvetica", 9), fg="red", justify=tk.LEFT)
        if self.pais == "AR":
            self.status_lista_ar_label.grid(row=1, column=0, padx=10, pady=5, sticky="w")

    def _create_action_buttons(self):
        """Crea los botones de acción"""
        frame_botones_acciones = tk.Frame(self.window)
        frame_botones_acciones.grid(row=5, column=0, pady=20, padx=20, sticky="ew")
        frame_botones_acciones.grid_columnconfigure(0, weight=1)
        frame_botones_acciones.grid_columnconfigure(1, weight=1)
        
        ttk.Button(frame_botones_acciones, text="🔄 Conciliar", 
                command=self.conciliar).grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        
        ttk.Button(frame_botones_acciones, text="🗑️ Resetear archivos", 
                command=self.resetear_archivos).grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        
        # 👉 BOTÓN DE GESTIÓN CON MANEJO DE ERRORES
        try:
            ttk.Button(frame_botones_acciones, text="⚙️ Gestionar Relaciones", 
                    command=self.abrir_gestionar_relaciones).grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        except Exception as e:
            print(f"⚠️ Error creando botón de gestión: {e}")
        
        ttk.Button(self.window, text="⬅️ Volver al inicio", 
                command=self.window.destroy).grid(row=7, column=0, pady=15, padx=20, sticky="ew")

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
                archivo_info = (f"📁 {info['nombre']}\n"
                              f"📊 Tipo: {info['extension']}\n"
                              f"💾 Tamaño: {info['tamaño_mb']} MB\n"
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
        
        # Lista AR (solo se muestra si es AR)
        if self.pais == "AR":
            if self.file_manager.rutas["lista_ar"]:
                self.status_lista_ar_label.config(text=f"Lista AR: ✅ Cargada\n{self.file_manager.archivos_info['lista_ar']}", 
                                                 fg="green", justify=tk.LEFT)
            else:
                self.status_lista_ar_label.config(text="Lista AR: ❌ No cargada", fg="red", justify=tk.LEFT)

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
        export_frame = tk.Frame(self.window)
        export_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        export_frame.grid_columnconfigure(0, weight=1)
        export_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Button(export_frame, text="📥 Exportar a Excel", 
                  command=self.exportar_excel, 
                  style='Accent.TButton').grid(row=0, column=0, padx=5, sticky="ew")
        
        ttk.Button(export_frame, text="📋 Exportar a CSV", 
                  command=self.exportar_csv).grid(row=0, column=1, padx=5, sticky="ew")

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
        self.tree.tag_configure('conciliado', background='#d4edda')  # Verde claro
        self.tree.tag_configure('diferencia', background='#fff3cd')   # Amarillo claro
        self.tree.tag_configure('solo_ns', background='#f8d7da')      # Rojo claro
        self.tree.tag_configure('solo_bbdd', background='#d1ecf1')    # Azul claro
        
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
# VENTANA DE CONCILIACIÓN DE INGRESOS (PANAMÁ)
# ================================================
class IngresosWindow:
    def __init__(self, parent, pais, tasa_conversion=None):
        self.parent = parent
        self.pais = pais
        self.tasa_conversion = tasa_conversion   # 👈 aquí guardamos la tasa
        self.file_manager = FileManager()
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
                resumen = cpCL.conciliar_archivos_cl(
                    self.file_manager.rutas["bbdd"], 
                    self.file_manager.rutas["ns"]
                )
            elif self.pais == "PE":
                resumen = cpPE.conciliar_archivos_pe(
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

            if not resumen or ('medios_pago' not in resumen and 'cuentas_contables' not in resumen):
                messagebox.showinfo("Conciliación", "ℹ️ No se encontraron datos para conciliar.")
                return

            # Mostrar resultados
            IngresosResultWindow(self.window, resumen, self.pais, self.file_manager.archivos_info)

        except Exception as e:
            if 'progress_window' in locals():
                progress_window.destroy()
            messagebox.showerror("Error", f"❌ Ocurrió un error durante la conciliación:\n\n{str(e)}")        

# ================================================
# VENTANA DE RESULTADOS PARA INGRESOS (PANAMÁ)
# ================================================
class IngresosResultWindow:
    def __init__(self, parent, resumen, pais, archivos_info):
        self.parent = parent
        self.resumen = resumen
        self.pais = pais
        self.archivos_info = archivos_info
        self.window = tk.Toplevel(parent)
        self.setup_ui()

    def setup_ui(self):
        """Configura la interfaz de resultados"""
        self.window.title(f"Resultado Conciliación Ingresos - {self.pais}")
        self.window.geometry("1400x900")
        self.window.minsize(800, 600)
        
        # Configurar grid principal
        self.window.grid_rowconfigure(0, weight=0)  # Logo
        self.window.grid_rowconfigure(1, weight=0)  # Info archivos
        self.window.grid_rowconfigure(2, weight=0)  # Botones exportar
        self.window.grid_rowconfigure(3, weight=1)  # Notebook con resultados
        self.window.grid_columnconfigure(0, weight=1)
        
        # Logo
        UIUtils.load_logo(self.window, row=0, column=0)
        
        # Información de archivos procesados
        self._create_file_info()
        
        # Botones de exportar
        self._create_export_buttons()
        
        # Notebook con pestañas de resultados
        self._create_results_notebook()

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
        
        # Info BBDD con tasa si es Perú
        bbdd_info = f"📊 Base de Datos:\n{self.archivos_info.get('bbdd', 'No cargado')}"
        
        # Agregar información de tasa si es Perú y existe
        if self.pais == "PE" and hasattr(self, 'tasa_conversion') and self.tasa_conversion:
            bbdd_info += f"\n💱 Tasa USD→PEN aplicada: {self.tasa_conversion}"
        
        tk.Label(info_frame, text=bbdd_info, 
                font=("Helvetica", 9), justify=tk.LEFT, fg="blue").grid(
                row=0, column=1, padx=10, pady=5, sticky="w")

    def _create_export_buttons(self):
        """Crea los botones de exportar"""
        export_frame = tk.Frame(self.window)
        export_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        export_frame.grid_columnconfigure(0, weight=1)
        
        ttk.Button(export_frame, text="📥 Exportar Resultados a Excel", 
                  command=self.exportar_resultados, 
                  style='Accent.TButton').grid(row=0, column=0, pady=5)

    def exportar_resultados(self):
        """Exporta los resultados a Excel con todas las pestañas en un solo archivo"""
        # Cambiar el nombre del archivo según el país
        nombre_archivo = f"Conciliacion_Ingresos_{self.pais}_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx"
        
        ruta = filedialog.asksaveasfilename(
            initialfile=nombre_archivo,  # Usar nombre dinámico
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx")]
        )
        
        if ruta:
            try:
                with pd.ExcelWriter(ruta, engine='openpyxl') as writer:
                    # Exportar cada DataFrame en una hoja separada
                    if 'medios_pago' in self.resumen and not self.resumen['medios_pago'].empty:
                        self.resumen['medios_pago'].to_excel(writer, sheet_name='Medios_Pago', index=False)
                    
                    if 'cuentas_contables' in self.resumen and not self.resumen['cuentas_contables'].empty:
                        self.resumen['cuentas_contables'].to_excel(writer, sheet_name='Cuentas_Contables', index=False)
                    
                    if 'conciliacion_concepto' in self.resumen and not self.resumen['conciliacion_concepto'].empty:
                        self.resumen['conciliacion_concepto'].head(10000).to_excel(writer, sheet_name='conciliacion_concepto', index=False)
                    
                    if 'bbdd_clasificado' in self.resumen and not self.resumen['bbdd_clasificado'].empty:
                        self.resumen['bbdd_clasificado'].head(10000).to_excel(writer, sheet_name='BBDD_Clasificado', index=False)
                    
                    if 'netsuite_procesado' in self.resumen and not self.resumen['netsuite_procesado'].empty:
                        self.resumen['netsuite_procesado'].head(10000).to_excel(writer, sheet_name='NetSuite_Procesado', index=False)
                    
                    # Crear hoja de resumen
                    self._crear_hoja_resumen(writer)
                
                messagebox.showinfo("Éxito", f"✅ Archivo exportado exitosamente:\n{ruta}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ No se pudo exportar: {str(e)}")

    def _crear_hoja_resumen(self, writer):
        """Crea una hoja de resumen con estadísticas principales"""
        try:
            # Crear DataFrame de resumen
            resumen_data = []
            
            # Estadísticas generales
            resumen_data.append(['=== ESTADÍSTICAS GENERALES ===', ''])
            resumen_data.append(['Fecha de procesamiento', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')])
            resumen_data.append(['', ''])
            
            # BBDD Original
            if 'bbdd_clasificado' in self.resumen and not self.resumen['bbdd_clasificado'].empty:
                bbdd = self.resumen['bbdd_clasificado']
                resumen_data.append(['=== BBDD CLASIFICADO ===', ''])
                resumen_data.append(['Total registros', len(bbdd)])
                resumen_data.append(['Total columnas', len(bbdd.columns)])
                resumen_data.append(['', ''])
            
            # NetSuite Procesado
            if 'netsuite_procesado' in self.resumen and not self.resumen['netsuite_procesado'].empty:
                ns = self.resumen['netsuite_procesado']
                resumen_data.append(['=== NETSUITE PROCESADO ===', ''])
                resumen_data.append(['Total registros', len(ns)])
                resumen_data.append(['Total columnas', len(ns.columns)])
                resumen_data.append(['', ''])
            
            # Conciliación Medios de Pago
            if 'medios_pago' in self.resumen and not self.resumen['medios_pago'].empty:
                medios = self.resumen['medios_pago']
                resumen_data.append(['=== CONCILIACIÓN MEDIOS DE PAGO ===', ''])
                resumen_data.append(['Total registros conciliados', len(medios)])
                
                if 'Diferencia' in medios.columns:
                    con_diferencias = len(medios[medios['Diferencia'] != 0])
                    sin_diferencias = len(medios[medios['Diferencia'] == 0])
                    resumen_data.append(['Registros con diferencias', con_diferencias])
                    resumen_data.append(['Registros sin diferencias', sin_diferencias])
                    
                    total_diferencias = medios['Diferencia'].sum()
                    resumen_data.append(['Total diferencias', f"${total_diferencias:,.2f}"])
                resumen_data.append(['', ''])
            
            # Conciliación Cuentas Contables
            if 'cuentas_contables' in self.resumen and not self.resumen['cuentas_contables'].empty:
                cuentas = self.resumen['cuentas_contables']
                resumen_data.append(['=== CONCILIACIÓN CUENTAS CONTABLES ===', ''])
                resumen_data.append(['Total registros conciliados', len(cuentas)])
                
                if 'Diferencia' in cuentas.columns:
                    con_diferencias = len(cuentas[cuentas['Diferencia'] != 0])
                    sin_diferencias = len(cuentas[cuentas['Diferencia'] == 0])
                    resumen_data.append(['Registros con diferencias', con_diferencias])
                    resumen_data.append(['Registros sin diferencias', sin_diferencias])
                    
                    total_diferencias = cuentas['Diferencia'].sum()
                    resumen_data.append(['Total diferencias', f"${total_diferencias:,.2f}"])
                resumen_data.append(['', ''])
            
            # Conciliación por Concepto (NUEVA)
            if 'conciliacion_concepto' in self.resumen and not self.resumen['conciliacion_concepto'].empty:
                concepto = self.resumen['conciliacion_concepto']
                resumen_data.append(['=== CONCILIACIÓN POR CONCEPTO ===', ''])
                resumen_data.append(['Total registros conciliados', len(concepto)])
                
                if 'Diferencia' in concepto.columns:
                    con_diferencias = len(concepto[concepto['Diferencia'] != 0])
                    sin_diferencias = len(concepto[concepto['Diferencia'] == 0])
                    resumen_data.append(['Registros con diferencias', con_diferencias])
                    resumen_data.append(['Registros sin diferencias', sin_diferencias])
                    
                    total_diferencias = concepto['Diferencia'].sum()
                    resumen_data.append(['Total diferencias', f"${total_diferencias:,.2f}"])
                resumen_data.append(['', ''])
            
            # Clasificación por Cuentas Contables
            if 'bbdd_clasificado' in self.resumen and not self.resumen['bbdd_clasificado'].empty:
                bbdd_class = self.resumen['bbdd_clasificado']
                resumen_data.append(['=== CLASIFICACIÓN CUENTAS CONTABLES ===', ''])
                
                cuentas_contables = [
                    '42001_Comision_Transaccion',
                    '42002_Comision_Financiacion', 
                    '42003_Comision_Transferencias',
                    '42039_Gross_Settlement',
                    '43008_Costo_Administrativo',
                    '43009_Fee_3DS',
                    '44007_Otros_Ingresos'
                ]
                
                for cuenta in cuentas_contables:
                    if cuenta in bbdd_class.columns:
                        total_cuenta = bbdd_class[cuenta].sum()
                        registros_cuenta = (bbdd_class[cuenta] != 0).sum()
                        resumen_data.append([cuenta, f"${total_cuenta:,.2f} ({registros_cuenta} reg)"])
            
            # Convertir a DataFrame y exportar
            df_resumen = pd.DataFrame(resumen_data, columns=['Concepto', 'Valor'])
            df_resumen.to_excel(writer, sheet_name='Resumen', index=False)
            
        except Exception as e:
            print(f"⚠️ Error creando hoja de resumen: {str(e)}")

    def _create_results_notebook(self):
        """Crea el notebook con las pestañas de resultados - VERSIÓN QUE SIEMPRE MUESTRA PESTAÑAS"""
        self.notebook = ttk.Notebook(self.window)
        self.notebook.grid(row=3, column=0, sticky="nsew", padx=20, pady=10)
        
        # DEBUG mejorado
        print("\n=== DEBUG: Contenido del resumen ===")
        for key, value in self.resumen.items():
            if isinstance(value, pd.DataFrame):
                print(f"{key}: {len(value)} registros, {len(value.columns)} columnas")
                if len(value) > 0:
                    print(f"  Columnas: {list(value.columns)}")
                    print(f"  Muestra de datos:")
                    print(value.head(2))
                else:
                    print(f"  DataFrame vacío con columnas: {list(value.columns)}")
            else:
                print(f"{key}: {type(value)}")
        
        # PESTAÑA 1: Medios de Pago - SIEMPRE SE MUESTRA
        df_medios = self.resumen.get('medios_pago', pd.DataFrame())
        frame_medios = ttk.Frame(self.notebook)
        
        if isinstance(df_medios, pd.DataFrame):
            if df_medios.empty:
                # Crear mensaje para DataFrame vacío
                tk.Label(frame_medios, 
                        text="📊 No hay datos de conciliación de medios de pago disponibles",
                        font=("Helvetica", 12), 
                        fg="orange").pack(expand=True)
                tk.Label(frame_medios,
                        text="Esto puede deberse a:\n• No se encontraron datos coincidentes\n• Error en el procesamiento\n• Archivos sin información válida",
                        font=("Helvetica", 10),
                        justify='left').pack(pady=20)
            else:
                self._create_data_table(frame_medios, df_medios, "Medios de Pago")
            
            self.notebook.add(frame_medios, text="🔄 Medios de Pago")
            print("✅ Pestaña Medios de Pago creada (siempre visible)")
        
        # PESTAÑA 2: Cuentas Contables - SIEMPRE SE MUESTRA
        df_cuentas = self.resumen.get('cuentas_contables', pd.DataFrame())
        frame_cuentas = ttk.Frame(self.notebook)
        
        if isinstance(df_cuentas, pd.DataFrame):
            if df_cuentas.empty:
                # Crear mensaje para DataFrame vacío
                tk.Label(frame_cuentas,
                        text="📊 No hay datos de conciliación de cuentas contables disponibles", 
                        font=("Helvetica", 12),
                        fg="orange").pack(expand=True)
                tk.Label(frame_cuentas,
                        text="Esto puede deberse a:\n• No se encontraron cuentas contables coincidentes\n• Error en la clasificación\n• Datos insuficientes para análisis",
                        font=("Helvetica", 10),
                        justify='left').pack(pady=20)
            else:
                # Verificar columnas mínimas requeridas
                columnas_requeridas = ['cuenta_id', 'Valor_BBDD', 'Valor_NetSuite', 'Diferencia']
                columnas_faltantes = [col for col in columnas_requeridas if col not in df_cuentas.columns]
                
                if columnas_faltantes:
                    tk.Label(frame_cuentas,
                            text=f"⚠️ Estructura incompleta de cuentas contables\nFaltan columnas: {', '.join(columnas_faltantes)}",
                            font=("Helvetica", 11),
                            fg="red").pack(expand=True)
                else:
                    self._create_data_table(frame_cuentas, df_cuentas, "Cuentas Contables")
            
            self.notebook.add(frame_cuentas, text="📊 Cuentas Contables")
            print("✅ Pestaña Cuentas Contables creada (siempre visible)")
        
        # PESTAÑA 3: Conciliación por Concepto - SIEMPRE SE MUESTRA
        df_concepto = self.resumen.get('conciliacion_concepto', pd.DataFrame())
        frame_concepto = ttk.Frame(self.notebook)
        
        if isinstance(df_concepto, pd.DataFrame):
            if df_concepto.empty:
                # Crear mensaje para DataFrame vacío
                tk.Label(frame_concepto,
                        text="📝 No hay datos de conciliación por concepto disponibles",
                        font=("Helvetica", 12),
                        fg="orange").pack(expand=True)
                
                # Mensaje específico según el país
                if hasattr(self, 'pais') and self.pais == "CL":
                    mensaje_pais = ("Para Chile, la conciliación por concepto incluye:\n"
                                "• 42001 - Comisión por Transacción (con reglas filtradas)\n"
                                "• 42002 - Comisión por Financiación\n" 
                                "• 42003 - Comisión ACH\n"
                                "• 43008 - Costo Administrativo\n\n"
                                "Si no hay datos, verifica que los archivos contengan\n"
                                "las columnas y tipos de transacción requeridos.")
                elif hasattr(self, 'pais') and self.pais == "PA":
                    mensaje_pais = ("Para Panamá, la conciliación por concepto incluye:\n"
                                "• Comisiones por transacción filtradas\n"
                                "• Comisiones de financiación\n"
                                "• Costos administrativos\n\n"
                                "Si no hay datos, verifica la estructura de archivos.")
                else:
                    mensaje_pais = "Verifica que los archivos contengan datos válidos para conciliación."
                
                tk.Label(frame_concepto,
                        text=mensaje_pais,
                        font=("Helvetica", 10),
                        justify='left').pack(pady=20)
            else:
                self._create_data_table(frame_concepto, df_concepto, "Conciliación por Concepto")
            
            self.notebook.add(frame_concepto, text="📝 Conciliación por Concepto")
            print("✅ Pestaña Conciliación por Concepto creada (siempre visible)")
        
        # PESTAÑA 4: BBDD Clasificado - CONDICIONAL PERO CON MENSAJE
        df_bbdd = self.resumen.get('bbdd_clasificado', pd.DataFrame())
        if isinstance(df_bbdd, pd.DataFrame):
            frame_bbdd = ttk.Frame(self.notebook)
            
            if df_bbdd.empty:
                tk.Label(frame_bbdd,
                        text="📋 Base de datos no disponible o vacía",
                        font=("Helvetica", 12),
                        fg="gray").pack(expand=True)
            else:
                self._create_data_table(frame_bbdd, df_bbdd, "BBDD Clasificado", limit_rows=1000)
            
            self.notebook.add(frame_bbdd, text="📋 BBDD Clasificado")
            print("✅ Pestaña BBDD Clasificado creada")
        
        # PESTAÑA 5: NetSuite Procesado - CONDICIONAL PERO CON MENSAJE  
        df_ns = self.resumen.get('netsuite_procesado', pd.DataFrame())
        if isinstance(df_ns, pd.DataFrame):
            frame_ns = ttk.Frame(self.notebook)
            
            if df_ns.empty:
                tk.Label(frame_ns,
                        text="📄 Datos de NetSuite no disponibles o vacíos",
                        font=("Helvetica", 12),
                        fg="gray").pack(expand=True)
            else:
                self._create_data_table(frame_ns, df_ns, "NetSuite Procesado", limit_rows=1000)
            
            self.notebook.add(frame_ns, text="📄 NetSuite Procesado")
            print("✅ Pestaña NetSuite Procesado creada")
        
        # MENSAJE FINAL
        total_pestanas = self.notebook.index("end")
        print(f"📊 Total de pestañas creadas: {total_pestanas}")


    def _create_data_table(self, parent, dataframe, title, limit_rows=None):
        """Crea una tabla de datos en el frame padre - VERSIÓN MEJORADA PARA DATAFRAMES VACÍOS"""
        # Frame principal con estadísticas y tabla
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # MANEJO ESPECIAL PARA DATAFRAMES VACÍOS O INFORMATIVOS
        if dataframe.empty:
            # Mostrar mensaje informativo grande
            info_frame = ttk.LabelFrame(main_frame, text=f"Información - {title}")
            info_frame.pack(fill='both', expand=True, pady=10)
            
            tk.Label(info_frame, 
                    text=f"📊 {title}",
                    font=("Helvetica", 14, "bold")).pack(pady=20)
            
            tk.Label(info_frame,
                    text="No hay datos disponibles para mostrar",
                    font=("Helvetica", 12),
                    fg="orange").pack(pady=10)
            
            tk.Label(info_frame,
                    text="Posibles causas:\n• Archivos sin datos coincidentes\n• Error en el procesamiento\n• Estructura de archivos incorrecta\n• Filtros muy restrictivos",
                    font=("Helvetica", 10),
                    justify='left').pack(pady=20)
            
            return None
        
        # Si tiene datos informativos pero no son datos reales de conciliación
        if len(dataframe) == 1 and any(col in dataframe.columns for col in ['Mensaje', 'Información', 'Error']):
            info_frame = ttk.LabelFrame(main_frame, text=f"Estado - {title}")
            info_frame.pack(fill='both', expand=True, pady=10)
            
            tk.Label(info_frame,
                    text=f"📋 {title}",
                    font=("Helvetica", 14, "bold")).pack(pady=20)
            
            # Mostrar el mensaje del DataFrame
            for col, val in dataframe.iloc[0].items():
                tk.Label(info_frame,
                        text=f"{col}: {val}",
                        font=("Helvetica", 10),
                        wraplength=400).pack(pady=5)
            
            return None
        
        # MANEJO NORMAL PARA DATAFRAMES CON DATOS REALES
        # Estadísticas básicas
        stats_frame = ttk.LabelFrame(main_frame, text=f"Estadísticas - {title}")
        stats_frame.pack(fill='x', pady=(0, 10))
        
        total_registros = len(dataframe)
        if 'Diferencia' in dataframe.columns:
            con_diferencias = len(dataframe[dataframe['Diferencia'] != 0])
            sin_diferencias = total_registros - con_diferencias
            stats_text = f"Total: {total_registros} | Con diferencias: {con_diferencias} | Sin diferencias: {sin_diferencias}"
        else:
            stats_text = f"Total de registros: {total_registros}"
        
        tk.Label(stats_frame, text=stats_text, font=("Helvetica", 10, "bold")).pack(pady=5)
        
        # Frame para la tabla
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill='both', expand=True)
        
        # Scrollbars
        scroll_y = ttk.Scrollbar(table_frame)
        scroll_y.pack(side='right', fill='y')
        
        scroll_x = ttk.Scrollbar(table_frame, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')
        
        # Treeview
        tree = ttk.Treeview(
            table_frame,
            columns=list(dataframe.columns),
            show='headings',
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        tree.pack(fill='both', expand=True)
        
        # Configurar scrollbars
        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)
        
        # Configurar columnas
        for col in dataframe.columns:
            tree.heading(col, text=col)
            # Ajustar ancho de columna según el contenido
            max_width = max(len(str(col)), 
                        max([len(str(val)) for val in dataframe[col].astype(str)[:100]], default=0))
            tree.column(col, width=min(max_width * 8, 200), anchor='center')
        
        # Insertar datos (limitados si es necesario)
        df_to_show = dataframe.head(limit_rows) if limit_rows else dataframe
        
        for _, row in df_to_show.iterrows():
            values = []
            for val in row:
                if pd.isna(val):
                    values.append("")
                elif isinstance(val, (int, float)):
                    values.append(f"{val:,.2f}" if isinstance(val, float) else f"{val:,}")
                else:
                    values.append(str(val))
            tree.insert('', 'end', values=values)
        
        # Mensaje si se limitaron las filas
        if limit_rows and len(dataframe) > limit_rows:
            warning_label = tk.Label(main_frame, 
                                text=f"⚠️ Mostrando primeras {limit_rows} filas de {len(dataframe)} totales",
                                font=("Helvetica", 9), fg="orange")
            warning_label.pack(pady=5)
        
        return tree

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
                
                # Crear hoja de resumen MEJORADA
                self._crear_hoja_resumen_mejorada(writer)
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

def _crear_hoja_resumen_mejorada(self, writer):
    """Crea una hoja de resumen que maneja DataFrames vacíos"""
    try:
        resumen_data = []
        
        # Estadísticas generales
        resumen_data.append(['=== ESTADÍSTICAS GENERALES ===', ''])
        resumen_data.append(['Fecha de procesamiento', pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')])
        resumen_data.append(['País', getattr(self, 'pais', 'No especificado')])
        resumen_data.append(['', ''])
        
        # Análisis de cada componente
        componentes = [
            ('medios_pago', 'MEDIOS DE PAGO'),
            ('cuentas_contables', 'CUENTAS CONTABLES'), 
            ('conciliacion_concepto', 'CONCILIACIÓN POR CONCEPTO'),
            ('bbdd_clasificado', 'BBDD CLASIFICADO'),
            ('netsuite_procesado', 'NETSUITE PROCESADO')
        ]
        
        for key, titulo in componentes:
            df = self.resumen.get(key, pd.DataFrame())
            resumen_data.append([f'=== {titulo} ===', ''])
            
            if isinstance(df, pd.DataFrame):
                if df.empty:
                    resumen_data.append(['Estado', 'Sin datos disponibles'])
                    resumen_data.append(['Registros', '0'])
                    resumen_data.append(['Observación', 'Posible falta de datos coincidentes'])
                else:
                    resumen_data.append(['Estado', 'Datos disponibles'])
                    resumen_data.append(['Total registros', len(df)])
                    resumen_data.append(['Total columnas', len(df.columns)])
                    
                    # Estadísticas específicas según el tipo
                    if 'Diferencia' in df.columns:
                        con_diferencias = len(df[df['Diferencia'] != 0])
                        sin_diferencias = len(df[df['Diferencia'] == 0])
                        total_diferencias = df['Diferencia'].sum()
                        resumen_data.append(['Registros con diferencias', con_diferencias])
                        resumen_data.append(['Registros sin diferencias', sin_diferencias])
                        resumen_data.append(['Total diferencias', f"${total_diferencias:,.2f}"])
            else:
                resumen_data.append(['Estado', f'Tipo no válido: {type(df)}'])
                resumen_data.append(['Registros', 'N/A'])
            
            resumen_data.append(['', ''])
        
        # Clasificación por Cuentas Contables (si existe)
        if 'bbdd_clasificado' in self.resumen:
            bbdd_class = self.resumen['bbdd_clasificado']
            if isinstance(bbdd_class, pd.DataFrame) and not bbdd_class.empty:
                resumen_data.append(['=== CLASIFICACIÓN CUENTAS CONTABLES ===', ''])
                
                cuentas_contables = [
                    '42001_Comision_Transaccion',
                    '42002_Comision_Financiacion', 
                    '42003_Comision_Transferencias',
                    '42039_Gross_Settlement',
                    '43008_Costo_Administrativo',
                    '43009_Fee_3DS',
                    '44007_Otros_Ingresos',
                    '44004_Otros_Ingresos_por_Ventas'
                ]
                
                for cuenta in cuentas_contables:
                    if cuenta in bbdd_class.columns:
                        total_cuenta = bbdd_class[cuenta].sum()
                        registros_cuenta = (bbdd_class[cuenta] != 0).sum()
                        if total_cuenta != 0 or registros_cuenta != 0:
                            resumen_data.append([cuenta, f"${total_cuenta:,.2f} ({registros_cuenta} reg)"])
                
                resumen_data.append(['', ''])
        
        # Información del sistema
        resumen_data.append(['=== INFORMACIÓN DEL SISTEMA ===', ''])
        resumen_data.append(['Módulo utilizado', f"conciliador{getattr(self, 'pais', 'XX')}.py"])
        resumen_data.append(['Versión interfaz', 'rev.py v1.1'])
        resumen_data.append(['Soporte archivos', 'CSV, Excel .xlsx/.xls universal'])
        
        # Convertir a DataFrame y exportar
        df_resumen = pd.DataFrame(resumen_data, columns=['Concepto', 'Valor'])
        df_resumen.to_excel(writer, sheet_name='Resumen', index=False)
        print("✅ Exportada hoja de resumen mejorada")
        
    except Exception as e:
        print(f"⚠️ Error creando hoja de resumen: {str(e)}")
        # En caso de error, crear resumen básico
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
        
        tk.Label(self.window, text="Ventana de resultados - En desarrollo", 
                font=("Helvetica", 12, "bold")).pack(pady=50)
        
        ttk.Button(self.window, text="Cerrar", 
                  command=self.window.destroy).pack(pady=20)

# ================================================
# ENTRADA PRINCIPAL
# ================================================
def start_application():
    """Función que inicia la aplicación principal después del login"""
    root = tk.Tk()
    app = ConciliadorApp(root)
    root.mainloop()

if __name__ == "__main__":
    AuthManager.initialize_users()
    root = tk.Tk()
    LoginWindow(root, start_application)
    root.mainloop()