from comunes import (
    Directiva,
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
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 3: gestión de directiva -> clase directiva
#-----------------------------------------------------------------------
def abrir_ventana_directiva(root):
    # crea y configura la ventana secundaria para registrar una nueva directiva.
    win = tk.Toplevel(root)
    win.title("3. Gestión de Directiva - Directiva")
    win.geometry("950x370")

    frame = ttk.LabelFrame(win, text="Datos de la Directiva", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "directivas")

    ttk.Label(frame, text="Nombre:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    ent_nombre = ttk.Entry(frame, width=22)
    ent_nombre.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Período:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_periodo = ttk.Entry(frame, width=22)
    ent_periodo.grid(row=0, column=5, padx=5, pady=5)

    # selector de calendario para fecha de elección
    ttk.Label(frame, text="Fecha Elección:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    cal_eleccion = crear_date_entry(frame)
    cal_eleccion.grid(row=1, column=1, padx=5, pady=5)

    # lista desplegable (combobox) para lugar de elección
    ttk.Label(frame, text="Lugar Elección:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    cmb_lugar = ttk.Combobox(
        frame,
        values=["SEDE JUNTA DE VECINOS", "CASA DE LA PRESIDENTA", "CASA DEL TESORERO", "ESPACIO COMUNITARIO", "OTRO"],
        state="readonly",
        width=19
    )
    cmb_lugar.current(0)
    cmb_lugar.grid(row=1, column=3, padx=5, pady=5)

    # selectores de calendario para inicio, término y creación
    ttk.Label(frame, text="Fecha Inicio:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    cal_inicio = crear_date_entry(frame)
    cal_inicio.grid(row=1, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Término:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    cal_termino = crear_date_entry(frame)
    cal_termino.grid(row=2, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Creación:").grid(row=2, column=2, sticky="e", padx=5, pady=5)
    cal_creacion = crear_date_entry(frame)
    cal_creacion.grid(row=2, column=3, padx=5, pady=5)

    var_vigente = tk.BooleanVar(value=True)
    ttk.Checkbutton(frame, text="Directiva Vigente", variable=var_vigente).grid(row=2, column=5, sticky="w", padx=5, pady=5)

    # área de texto multilínea (text) para observaciones
    ttk.Label(frame, text="Observaciones:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_obs = crear_text_area(frame, width=65, height=3)
    txt_obs.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # valida los datos del formulario, crea el objeto directiva y lo guarda en memoria.
        try:
            directiva = Directiva(
                id=leer_id(ent_id, "directivas"),
                nombre=ent_nombre.get(),
                periodo=ent_periodo.get(),
                fechaEleccion=cal_eleccion.get_date(),
                lugarEleccion=cmb_lugar.get(),
                fechaInicio=cal_inicio.get_date(),
                fechaTermino=cal_termino.get_date(),
                vigente=var_vigente.get(),
                observaciones=leer_texto(txt_obs),
                fechaCreacion=cal_creacion.get_date())
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("directivas", directiva, win, limpiar, "Directiva registrada.")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "directivas")
        cal_eleccion.set_date(date.today())
        cal_inicio.set_date(date.today())
        cal_termino.set_date(date.today())
        cal_creacion.set_date(date.today())
        for e in (ent_nombre, ent_periodo):
            e.delete(0, "end")
        cmb_lugar.current(0)
        txt_obs.delete("1.0", "end")
        var_vigente.set(True)

    crear_barra_botones(win, guardar, limpiar, win, "directivas", base_datos_temporal, formatear_id)