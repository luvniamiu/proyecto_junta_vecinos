from comunes import (
    EstadoProyecto,
    Proyecto,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_date_entry,
    crear_text_area,
    date,
    formatear_id,
    guardar_registro,
    leer_decimal,
    leer_id,
    leer_texto,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 9: gestión de proyectos -> clase proyecto
#-----------------------------------------------------------------------
def abrir_ventana_proyectos(root):
    # crea y configura la ventana secundaria para registrar y gestionar proyectos comunitarios.
    win = tk.Toplevel(root)
    win.title("9. Gestión de Proyectos - Proyecto")
    win.geometry("950x420")

    frame = ttk.LabelFrame(win, text="Datos del Proyecto", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "proyectos")

    ttk.Label(frame, text="Nombre:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    ent_nombre = ttk.Entry(frame, width=22)
    ent_nombre.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Presupuesto ($):").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_presup = ttk.Entry(frame, width=22)
    ent_presup.grid(row=0, column=5, padx=5, pady=5)

    # selectores de calendario para inicio, término estimado y cancelación
    ttk.Label(frame, text="Fecha Inicio:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    cal_inicio = crear_date_entry(frame)
    cal_inicio.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Término Est.:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    cal_term = crear_date_entry(frame)
    cal_term.grid(row=1, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Cancelación:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    cal_canc = crear_date_entry(frame)
    cal_canc.grid(row=1, column=5, padx=5, pady=5)

    # lista desplegable para estado del proyecto
    ttk.Label(frame, text="Estado Proyecto:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    cmb_estado = ttk.Combobox(frame, values=[e.value for e in EstadoProyecto], state="readonly", width=19)
    cmb_estado.current(0)
    cmb_estado.grid(row=2, column=1, padx=5, pady=5)

    # áreas de texto multilínea (text) para descripción, objetivo y motivo de cancelación
    ttk.Label(frame, text="Descripción:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_desc = crear_text_area(frame, width=65, height=2)
    txt_desc.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Objetivo:").grid(row=4, column=0, sticky="ne", padx=5, pady=5)
    txt_obj = crear_text_area(frame, width=65, height=2)
    txt_obj.grid(row=4, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Motivo Cancelación:").grid(row=5, column=0, sticky="ne", padx=5, pady=5)
    txt_canc = crear_text_area(frame, width=65, height=2)
    txt_canc.grid(row=5, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # valida los datos del formulario, crea el objeto proyecto y lo guarda en memoria.
        try:
            estado = EstadoProyecto(cmb_estado.get())
            cancelado = (estado == EstadoProyecto.CANCELADO)
            if cancelado and cal_canc.get_date() < cal_inicio.get_date():
                raise ValueError("La cancelación no puede ser anterior al inicio.")
            proyecto = Proyecto(
                id=leer_id(ent_id, "proyectos"),
                nombre=ent_nombre.get(),
                descripcion=leer_texto(txt_desc),
                objetivo=leer_texto(txt_obj),
                presupuesto=leer_decimal(ent_presup.get(), "el presupuesto", obligatorio=True),
                fechaInicio=cal_inicio.get_date(),
                fechaTerminoEstimada=cal_term.get_date(),
                estado=estado,
                # fecha y motivo de cancelación solo cuentan si el proyecto está cancelado
                fechaCancelacion=cal_canc.get_date() if cancelado else None,
                motivoCancelacion=leer_texto(txt_canc) if cancelado else "")
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("proyectos", proyecto, win, limpiar, "Proyecto guardado.")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "proyectos")
        cal_inicio.set_date(date.today())
        cal_term.set_date(date.today())
        cal_canc.set_date(date.today())
        for e in (ent_nombre, ent_presup):
            e.delete(0, "end")
        cmb_estado.current(0)
        txt_desc.delete("1.0", "end")
        txt_obj.delete("1.0", "end")
        txt_canc.delete("1.0", "end")

    crear_barra_botones(win, guardar, limpiar, win, "proyectos", base_datos_temporal, formatear_id)