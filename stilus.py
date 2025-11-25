import json
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from datetime import datetime


# =========================
#  GESTOR DE CONFIGURACIÓN
# =========================

class ConfigManager:
    """
    Maneja el archivo config.json con el usuario/contraseña.
    Si no existe, crea uno con usuario=admin, password=1234.
    """
    CONFIG_FILE = Path("config.json")

    @classmethod
    def load_config(cls):
        if not cls.CONFIG_FILE.exists():
            default_config = {
                "username": "admin",
                "password": "1234"
            }
            cls.CONFIG_FILE.write_text(
                json.dumps(default_config, indent=4),
                encoding="utf-8"
            )
            return default_config

        try:
            data = json.loads(cls.CONFIG_FILE.read_text(encoding="utf-8"))
            # Asegurarse de que tenga al menos username/password
            if "username" not in data or "password" not in data:
                raise ValueError("Archivo de config incompleto.")
            return data
        except Exception as e:
            messagebox.showerror(
                "Error de configuración",
                f"Hubo un problema leyendo config.json:\n{e}\n\n"
                "Se restaurará la configuración por defecto."
            )
            default_config = {
                "username": "admin",
                "password": "1234"
            }
            cls.CONFIG_FILE.write_text(
                json.dumps(default_config, indent=4),
                encoding="utf-8"
            )
            return default_config


# =========================
#  VENTANA DE LOGIN
# =========================

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Stilus - Login")
        self.resizable(False, False)

        # Cargar configuración (crea config.json si no existe)
        self.config_data = ConfigManager.load_config()

        # Widgets
        tk.Label(self, text="Usuario:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        tk.Label(self, text="Contraseña:").grid(row=1, column=0, padx=10, pady=10, sticky="e")

        self.entry_user = tk.Entry(self)
        self.entry_pass = tk.Entry(self, show="*")

        self.entry_user.grid(row=0, column=1, padx=10, pady=10)
        self.entry_pass.grid(row=1, column=1, padx=10, pady=10)

        btn_login = tk.Button(self, text="Entrar", command=self.on_login)
        btn_login.grid(row=2, column=0, columnspan=2, pady=10)

        # Centrar ventana
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

        # Enter para login
        self.bind("<Return>", lambda event: self.on_login())

    def on_login(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get().strip()

        if not user or not pwd:
            messagebox.showwarning("Campos vacíos", "Debe ingresar usuario y contraseña.")
            return

        if (user == self.config_data["username"] and
                pwd == self.config_data["password"]):
            # Login correcto: abrir ventana principal
            self.destroy()
            app = MainWindow(usuario_activo=user)
            app.mainloop()
        else:
            messagebox.showerror("Credenciales inválidas", "Usuario o contraseña incorrectos.")


# =========================
#  VENTANA PRINCIPAL (MDI LIGERO)
# =========================

class MainWindow(tk.Tk):
    def __init__(self, usuario_activo: str):
        super().__init__()
        self.title("Stilus - Sistema de Gestión")
        self.state("zoomed")  # Maximiza la ventana
        self.usuario_activo = usuario_activo

        # Menú
        self._create_menu()

        # Área central (futuro: paneles / formularios hijos simulados)
        self.main_frame = tk.Frame(self, bg="#3a3a3a")
        self.main_frame.pack(fill="both", expand=True)

        # Barra de estado
        self.status_label = tk.Label(
            self,
            bd=1,
            relief=tk.SUNKEN,
            anchor="w"
        )
        self.status_label.pack(side="bottom", fill="x")

        # Iniciar reloj de la barra de estado
        self._update_status_bar()

        # Cerrar ventana con confirmación
        self.protocol("WM_DELETE_WINDOW", self.on_exit)

    def _create_menu(self):
        menubar = tk.Menu(self)

        # Archivo
        menu_archivo = tk.Menu(menubar, tearoff=0)
        menu_archivo.add_command(label="Cerrar sesión", command=self.on_logout)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.on_exit)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)

        # Configuración
        menu_config = tk.Menu(menubar, tearoff=0)
        menu_config.add_command(
            label="Preferencias del sistema",
            command=lambda: self._not_implemented("Preferencias del sistema")
        )
        menubar.add_cascade(label="Configuración", menu=menu_config)

        # Usuarios
        menu_usuarios = tk.Menu(menubar, tearoff=0)
        menu_usuarios.add_command(
            label="Gestión de usuarios",
            command=lambda: self._not_implemented("Gestión de usuarios")
        )
        menubar.add_cascade(label="Usuarios", menu=menu_usuarios)

        # Vehículos
        menu_vehiculos = tk.Menu(menubar, tearoff=0)
        menu_vehiculos.add_command(
            label="Catálogo de vehículos",
            command=lambda: self._not_implemented("Catálogo de vehículos")
        )
        menu_vehiculos.add_command(
            label="Registrar mantenimiento",
            command=lambda: self._not_implemented("Registrar mantenimiento")
        )
        menubar.add_cascade(label="Vehículos", menu=menu_vehiculos)

        # Reportes
        menu_reportes = tk.Menu(menubar, tearoff=0)
        menu_reportes.add_command(
            label="Exportar a Excel",
            command=lambda: self._not_implemented("Exportar a Excel")
        )
        menu_reportes.add_command(
            label="Generar informe PDF",
            command=lambda: self._not_implemented("Generar informe PDF")
        )
        menubar.add_cascade(label="Reportes", menu=menu_reportes)

        # Ayuda
        menu_ayuda = tk.Menu(menubar, tearoff=0)
        menu_ayuda.add_command(label="Acerca de Stilus", command=self.on_about)
        menubar.add_cascade(label="Ayuda", menu=menu_ayuda)

        self.config(menu=menubar)

    def _update_status_bar(self):
        ahora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        texto = f"Usuario: {self.usuario_activo}    |    Fecha y hora: {ahora}    |    Versión: 1.0.0"
        self.status_label.config(text=texto)
        # Actualizar cada 1000 ms
        self.after(1000, self._update_status_bar)

    def _not_implemented(self, nombre_funcion: str):
        messagebox.showinfo("Módulo no implementado",
                            f"La función '{nombre_funcion}' aún no está implementada en Stilus.")

    def on_logout(self):
        if messagebox.askyesno("Cerrar sesión", "¿Desea cerrar sesión y volver al login?"):
            self.destroy()
            login = LoginWindow()
            login.mainloop()

    def on_exit(self):
        if messagebox.askokcancel("Salir", "¿Desea salir de Stilus?"):
            self.destroy()

    def on_about(self):
        messagebox.showinfo(
            "Acerca de Stilus",
            "Stilus - Sistema de Gestión\n"
            "Versión 1.0.0\n"
            "© 2025 Rogelio Trujillo"
        )


# =========================
#  PUNTO DE ENTRADA
# =========================

if __name__ == "__main__":
    login = LoginWindow()
    login.mainloop()
