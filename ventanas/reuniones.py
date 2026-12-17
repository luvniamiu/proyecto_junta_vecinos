from comunes import (
    Reunion,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_campo_numerico,
    crear_date_entry,
    crear_selector_hora,
    crear_text_area,
    date,
    formatear_id,
    guardar_registro,
    leer_entero,
    leer_hora,
    leer_id,
    leer_texto,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 5: gestión de reuniones -> clase reunion
#-----------------------------------------------------------------------
def abrir_ventana_reuniones(root):
    # crea y configura la ventana secundaria para registrar reuniones y sus datos.
    win = tk.Toplevel(root)
    win.title("5. Gestión de Reuniones - Reunion")
    win.geometry("950x360")

    frame = ttk.LabelFrame(win, text="Datos de la Reunión", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "reuniones")

    # selector de calendario para la fecha de reunión
    ttk.Label(frame, text="Fecha:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    cal_fecha = crear_date_entry(frame)
    cal_fecha.grid(row=0, column=3, padx=5, pady=5)

    # lista desplegable (combobox) para tipo de reunión
    ttk.Label(frame, text="Tipo:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    cmb_tipo = ttk.Combobox(frame, values=["ORDINARIA", "EXTRAORDINARIA", "DIRECTIVA", "INFORMATIVA"], state="readonly", width=19)
    cmb_tipo.current(0)
    cmb_tipo.grid(row=0, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Hora Inicio (HH:MM):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    ent_inicio = crear_selector_hora(frame)
    ent_inicio.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Hora Término (HH:MM):").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    ent_termino = crear_selector_hora(frame)
    ent_termino.grid(row=1, column=3, padx=5, pady=5)

    # lista desplegable (combobox) para lugar de reunión
    ttk.Label(frame, text="Lugar:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    cmb_lugar = ttk.Combobox(frame, values=["SEDE JUNTA DE VECINOS", "PLAZA / ESPACIO ABIERTO", "ONLINE", "OTRO"], state="readonly", width=19)
    cmb_lugar.current(0)
    cmb_lugar.grid(row=1, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Quórum Mínimo:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    ent_quorum = crear_campo_numerico(frame)
    ent_quorum.grid(row=2, column=1, padx=5, pady=5)

    var_realizada = tk.BooleanVar()
    # el quórum no se marca a mano: se calcula con reunion.hayquorum() según las asistencias
    ttk.Label(frame, text="Quórum: se calcula con las asistencias").grid(row=2, column=2, columnspan=2, sticky="w", padx=5, pady=5)
    ttk.Checkbutton(frame, text="Realizada", variable=var_realizada).grid(row=2, column=5, sticky="w", padx=5, pady=5)

    # área de texto multilínea (text) para temas a tratar
    ttk.Label(frame, text="Temas a tratar:\n(Tabla)").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_temas = crear_text_area(frame, width=65, height=4)
    txt_temas.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # valida los datos del formulario, crea el objeto reunion y lo guarda en memoria.
        try:
            reunion = Reunion(
                id=leer_id(ent_id, "reuniones"),
                fecha=cal_fecha.get_date(),
                horaInicio=leer_hora(ent_inicio.get(), "la hora de inicio", obligatorio=True),
                horaTermino=leer_hora(ent_termino.get(), "la hora de término", obligatorio=True),
                lugar=cmb_lugar.get(),
                tipo=cmb_tipo.get(),
                tabla=leer_texto(txt_temas),
                quorumMinimo=leer_entero(ent_quorum.get(), "el quórum mínimo", obligatorio=True, minimo=1),
                quorumAlcanzado=False,
                realizada=var_realizada.get())
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("reuniones", reunion, win, limpiar, "Reunión registrada.")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "reuniones")
        cal_fecha.set_date(date.today())
        ent_inicio.limpiar()
        ent_termino.limpiar()
        ent_quorum.delete(0, "end")
        cmb_tipo.current(0)
        cmb_lugar.current(0)
        txt_temas.delete("1.0", "end")
        var_realizada.set(False)

    crear_barra_botones(win, guardar, limpiar, win, "reuniones", base_datos_temporal, formatear_id)