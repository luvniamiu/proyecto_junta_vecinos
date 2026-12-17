from comunes import tk, ttk
from ventanas.socios import abrir_ventana_socios
from ventanas.cuotas import abrir_ventana_cuotas
from ventanas.directiva import abrir_ventana_directiva
from ventanas.cargos import abrir_ventana_cargos
from ventanas.reuniones import abrir_ventana_reuniones
from ventanas.asistencia import abrir_ventana_asistencia
from ventanas.actas import abrir_ventana_actas
from ventanas.acuerdos import abrir_ventana_acuerdos
from ventanas.proyectos import abrir_ventana_proyectos
from ventanas.participacion import abrir_ventana_participacion


#-----------------------------------------------------------------------
# ventana principal: menú de acceso a los diez módulos
#-----------------------------------------------------------------------
def iniciar_sistema():
    """
    inicializa la ventana raíz principal del sistema y construye el menú
    de botones que permite abrir las diez ventanas secundarias (módulos)
    y salir de la aplicación.
    """
    # creación y configuración básica de la ventana principal
    root = tk.Tk()
    root.title("Sistema de Gestión - Junta de Vecinos")
    root.geometry("460x520")
    root.resizable(False, False)

    # encabezado con el título e instrucción principal
    header = ttk.Frame(root, padding=15)
    header.pack(fill="x")
    ttk.Label(header, text="Sistema Junta de Vecinos", font=("Segoe UI", 14, "bold")).pack()
    ttk.Label(header, text="Seleccione un módulo para gestionar:", font=("Segoe UI", 10)).pack(pady=(4, 0))

    # contenedor central para los botones del menú
    menu_frame = ttk.Frame(root, padding=(30, 5))
    menu_frame.pack(fill="both", expand=True)

    # lista de botones que abren cada ventana secundaria (toplevel)
    modulos = [
        ("1. Gestión de Socios", lambda: abrir_ventana_socios(root)),
        ("2. Gestión de Cuotas", lambda: abrir_ventana_cuotas(root)),
        ("3. Gestión de Directiva", lambda: abrir_ventana_directiva(root)),
        ("4. Asignación y Relevo de Cargos", lambda: abrir_ventana_cargos(root)),
        ("5. Gestión de Reuniones", lambda: abrir_ventana_reuniones(root)),
        ("6. Control de Asistencia", lambda: abrir_ventana_asistencia(root)),
        ("7. Gestión de Actas", lambda: abrir_ventana_actas(root)),
        ("8. Gestión de Acuerdos", lambda: abrir_ventana_acuerdos(root)),
        ("9. Gestión de Proyectos", lambda: abrir_ventana_proyectos(root)),
        ("10. Integrantes de Proyectos", lambda: abrir_ventana_participacion(root)),
    ]

    # crea y empaqueta un botón por cada módulo definido en la lista
    for texto, comando in modulos:
        ttk.Button(menu_frame, text=texto, command=comando).pack(fill="x", pady=4)

    # pie de ventana con el botón para cerrar completamente la aplicación
    footer = ttk.Frame(root, padding=10)
    footer.pack(fill="x", side="bottom")
    ttk.Button(footer, text="Salir del Sistema", command=root.destroy).pack(side="right", padx=20)

    # mantiene activa la interfaz hasta que se cierre la ventana principal.
    root.mainloop()


# evita abrir la interfaz cuando este archivo se importa como módulo.
if __name__ == "__main__":
    iniciar_sistema()