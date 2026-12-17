from comunes import (
    Asistencia,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_date_entry,
    crear_selector,
    crear_selector_hora,
    crear_text_area,
    date,
    elegir,
    formatear_id,
    guardar_registro,
    leer_hora,
    leer_id,
    leer_texto,
    opciones_reuniones,
    opciones_socios,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 6: control de asistencia -> clase asistencia
# (pertenece a una reunión y la registra un socio)
#-----------------------------------------------------------------------
def abrir_ventana_asistencia(root):
    # crea y configura la ventana secundaria para registrar la asistencia de un socio a una reunión.
    win = tk.Toplevel(root)
    win.title("6. Control de Asistencia - Asistencia")
    win.geometry("950x350")

    frame = ttk.LabelFrame(win, text="Registro de Asistencia", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "asistencias")

    ttk.Label(frame, text="Hora Llegada (HH:MM):").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    ent_llegada = crear_selector_hora(frame)
    ent_llegada.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Hora Salida (HH:MM):").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_salida = crear_selector_hora(frame)
    ent_salida.grid(row=0, column=5, padx=5, pady=5)

    # selector de calendario para fecha de registro
    ttk.Label(frame, text="Fecha Registro:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    cal_reg = crear_date_entry(frame)
    cal_reg.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Representado Por:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    ent_rep = ttk.Entry(frame, width=22)
    ent_rep.grid(row=1, column=3, padx=5, pady=5)

    var_presente = tk.BooleanVar(value=False)
    var_justificada = tk.BooleanVar()
    var_voto = tk.BooleanVar(value=False)
    ttk.Checkbutton(frame, text="Presente", variable=var_presente).grid(row=1, column=4, sticky="e", padx=5, pady=5)
    ttk.Checkbutton(frame, text="Con Derecho a Voto", variable=var_voto).grid(row=1, column=5, sticky="w", padx=5, pady=5)

    # áreas de texto multilínea (text) para justificación y observaciones
    ttk.Label(frame, text="Justificación:").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
    txt_just = crear_text_area(frame, width=65, height=2)
    txt_just.grid(row=2, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Observaciones:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_obs = crear_text_area(frame, width=65, height=2)
    txt_obs.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Checkbutton(frame, text="Inasistencia Justificada", variable=var_justificada).grid(row=4, column=1, sticky="w", padx=5, pady=4)

    # reunión a la que pertenece la asistencia y socio que asistió (relaciones del diagrama)
    cmb_reunion = crear_selector(frame, "Reunión:", 4, 2, opciones_reuniones)
    cmb_socio = crear_selector(frame, "Socio:", 4, 4, opciones_socios)

    def guardar():
        # vincula la asistencia con el socio y la reunión seleccionados, la guarda e informa el quórum.
        try:
            # un ausente no guarda horarios ni derecho a voto en este registro.
            presente = var_presente.get()
            asistencia = Asistencia(
                id=leer_id(ent_id, "asistencias"),
                presente=presente,
                horaLlegada=leer_hora(ent_llegada.get(), "la hora de llegada", obligatorio=True) if presente else None,
                horaSalida=leer_hora(ent_salida.get(), "la hora de salida", obligatorio=True) if presente else None,
                justificada=var_justificada.get(),
                justificacion=leer_texto(txt_just),
                conDerechoAVoto=var_voto.get() if presente else False,
                representadoPor=ent_rep.get(),
                observaciones=leer_texto(txt_obs),
                fechaRegistro=cal_reg.get_date(),
                reunion=elegir(cmb_reunion, opciones_reuniones, "la reunión"),
                socio=elegir(cmb_socio, opciones_socios, "el socio"))
        except ValueError as error:
            avisar_error(win, error)
            return
        # informa el quórum actualizado tras registrar la asistencia.
        reunion = asistencia.reunion
        cuentan = sum(1 for a in reunion.asistencias if a.cuentaParaQuorum())
        estado_quorum = "alcanzado" if reunion.hayQuorum() else "no alcanzado"
        guardar_registro("asistencias", asistencia, win, limpiar,
                         f"Asistencia registrada.\nQuórum {estado_quorum}: cuentan {cuentan} y se requieren {reunion.quorumMinimo}")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "asistencias")
        cal_reg.set_date(date.today())
        ent_llegada.limpiar()
        ent_salida.limpiar()
        ent_rep.delete(0, "end")
        txt_just.delete("1.0", "end")
        txt_obs.delete("1.0", "end")
        var_presente.set(False)
        var_justificada.set(False)
        var_voto.set(False)

    crear_barra_botones(win, guardar, limpiar, win, "asistencias", base_datos_temporal, formatear_id)