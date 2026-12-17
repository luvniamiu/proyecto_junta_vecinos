from comunes import (
    EstadoSocio,
    Socio,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_date_entry,
    crear_text_area,
    date,
    formatear_id,
    guardar_registro,
    leer_id,
    leer_texto,
    normalizar_rut_formulario,
    tk,
    ttk,
    validar_contacto,
)

#-----------------------------------------------------------------------
# ventana 1: gestión de socios -> clase socio
#-----------------------------------------------------------------------
def abrir_ventana_socios(root):
    # crea y configura la ventana secundaria para registrar y gestionar los datos de un socio.
    win = tk.Toplevel(root)
    win.title("1. Gestión de Socios - Socio")
    win.geometry("950x340")

    frame = ttk.LabelFrame(win, text="Datos del Socio", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "socios")

    ttk.Label(frame, text="RUT:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    ent_rut = ttk.Entry(frame, width=22)
    ent_rut.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Nombre:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_nombre = ttk.Entry(frame, width=22)
    ent_nombre.grid(row=0, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Email:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    ent_email = ttk.Entry(frame, width=22)
    ent_email.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Teléfono:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    ent_tel = ttk.Entry(frame, width=22)
    ent_tel.grid(row=1, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Dirección:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    ent_dir = ttk.Entry(frame, width=22)
    ent_dir.grid(row=1, column=5, padx=5, pady=5)

    # selectores de calendario para fechas de ingreso y retiro
    ttk.Label(frame, text="Fecha Ingreso:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    cal_ingreso = crear_date_entry(frame)
    cal_ingreso.grid(row=2, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Retiro:").grid(row=2, column=2, sticky="e", padx=5, pady=5)
    cal_retiro = crear_date_entry(frame)
    cal_retiro.grid(row=2, column=3, padx=5, pady=5)

    # lista desplegable (combobox) para estado del socio
    ttk.Label(frame, text="Estado Socio:").grid(row=2, column=4, sticky="e", padx=5, pady=5)
    cmb_estado = ttk.Combobox(frame, values=[e.value for e in EstadoSocio], state="readonly", width=19)
    cmb_estado.current(0)
    cmb_estado.grid(row=2, column=5, padx=5, pady=5)

    # área de texto multilínea (text) para motivo de retiro
    ttk.Label(frame, text="Motivo Retiro:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_motivo = crear_text_area(frame, width=65, height=3)
    txt_motivo.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # captura los datos, valida contacto y fechas, crea el objeto socio y lo guarda en memoria.
        try:
            validar_contacto(ent_email.get(), ent_tel.get())
            estado = EstadoSocio(cmb_estado.get())
            retirado = (estado == EstadoSocio.RETIRADO)
            if retirado and cal_retiro.get_date() < cal_ingreso.get_date():
                raise ValueError("El retiro no puede ser anterior al ingreso.")
            socio = Socio(
                id=leer_id(ent_id, "socios"),
                rut=normalizar_rut_formulario(ent_rut.get()),
                nombre=ent_nombre.get(),
                email=ent_email.get(),
                telefono=ent_tel.get(),
                direccion=ent_dir.get(),
                fechaIngreso=cal_ingreso.get_date(),
                # la fecha y el motivo de retiro solo cuentan si el socio está retirado
                fechaRetiro=cal_retiro.get_date() if retirado else None,
                motivoRetiro=leer_texto(txt_motivo) if retirado else "",
                estado=estado)
        except ValueError as error:
            avisar_error(win, error)
            return
        # solo se añade a la lista si la creación del objeto no lanzó un error.
        guardar_registro("socios", socio, win, limpiar, "Socio guardado correctamente.")

    def limpiar():
        # actualiza el id correlativo y limpia los controles del formulario sin borrar registros.
        actualizar_id(ent_id, "socios")
        cal_ingreso.set_date(date.today())
        cal_retiro.set_date(date.today())
        for e in (ent_rut, ent_nombre, ent_email, ent_tel, ent_dir):
            e.delete(0, "end")
        cmb_estado.current(0)
        txt_motivo.delete("1.0", "end")

    crear_barra_botones(win, guardar, limpiar, win, "socios", base_datos_temporal, formatear_id)