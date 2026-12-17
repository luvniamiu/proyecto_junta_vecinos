from comunes import (
    Acta,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_campo_numerico,
    crear_date_entry,
    crear_selector,
    crear_text_area,
    date,
    elegir,
    formatear_id,
    guardar_registro,
    leer_entero,
    leer_id,
    leer_texto,
    opciones_reuniones,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 7: gestión de actas -> clase acta (la genera una reunión)
#-----------------------------------------------------------------------
def abrir_ventana_actas(root):
    # crea y configura la ventana secundaria para registrar actas asociadas a una reunión.
    win = tk.Toplevel(root)
    win.title("7. Gestión de Actas - Acta")
    win.geometry("950x410")

    frame = ttk.LabelFrame(win, text="Datos del Acta", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "actas")

    ttk.Label(frame, text="Número Acta:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    ent_num = crear_campo_numerico(frame)
    ent_num.grid(row=0, column=3, padx=5, pady=5)

    # selectores de calendario para fechas del acta, aprobación y creación
    ttk.Label(frame, text="Fecha Acta:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    cal_fecha = crear_date_entry(frame)
    cal_fecha.grid(row=0, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Total Asistentes:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    ent_asist = crear_campo_numerico(frame)
    ent_asist.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Redactada Por:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    ent_redactada = ttk.Entry(frame, width=22)
    ent_redactada.grid(row=1, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Aprobación:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    cal_aprob = crear_date_entry(frame)
    cal_aprob.grid(row=1, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Creación:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    cal_creac = crear_date_entry(frame)
    cal_creac.grid(row=2, column=1, padx=5, pady=5)

    var_aprobada = tk.BooleanVar()
    ttk.Checkbutton(frame, text="Acta Aprobada", variable=var_aprobada).grid(row=2, column=3, sticky="w", padx=5, pady=5)

    # reunión que genera el acta (relación reunión 1 - 0..1 acta)
    cmb_reunion = crear_selector(frame, "Reunión:", 2, 4, opciones_reuniones)

    # áreas de texto multilínea (text) para resumen del acta y observaciones
    ttk.Label(frame, text="Resumen del Acta:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_resumen = crear_text_area(frame, width=65, height=4)
    txt_resumen.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Observaciones:").grid(row=4, column=0, sticky="ne", padx=5, pady=5)
    txt_obs = crear_text_area(frame, width=65, height=2)
    txt_obs.grid(row=4, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # valida los datos, crea el acta asociada a una reunión sin acta previa y la guarda en memoria.
        try:
            aprobada = var_aprobada.get()
            if aprobada and cal_aprob.get_date() < cal_fecha.get_date():
                raise ValueError("La aprobación no puede ser anterior al acta.")
            acta = Acta(
                id=leer_id(ent_id, "actas"),
                numero=leer_entero(ent_num.get(), "el número de acta", obligatorio=True),
                fecha=cal_fecha.get_date(),
                resumen=leer_texto(txt_resumen),
                totalAsistentes=leer_entero(ent_asist.get(), "el total de asistentes", obligatorio=True),
                redactadaPor=ent_redactada.get(),
                aprobada=aprobada,
                # la fecha de aprobación solo cuenta si el acta está aprobada
                fechaAprobacion=cal_aprob.get_date() if aprobada else None,
                observaciones=leer_texto(txt_obs),
                fechaCreacion=cal_creac.get_date(),
                reunion=elegir(cmb_reunion, opciones_reuniones, "la reunión del acta"))
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("actas", acta, win, limpiar, "Acta guardada.")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "actas")
        cal_fecha.set_date(date.today())
        cal_aprob.set_date(date.today())
        cal_creac.set_date(date.today())
        for e in (ent_num, ent_asist, ent_redactada):
            e.delete(0, "end")
        txt_resumen.delete("1.0", "end")
        txt_obs.delete("1.0", "end")
        var_aprobada.set(False)

    crear_barra_botones(win, guardar, limpiar, win, "actas", base_datos_temporal, formatear_id)