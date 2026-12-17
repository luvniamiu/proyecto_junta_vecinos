from comunes import (
    CARGOS,
    Cargo,
    CargoAsignado,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_date_entry,
    crear_selector,
    crear_text_area,
    date,
    elegir,
    formatear_id,
    guardar_registro,
    leer_id,
    leer_texto,
    opciones_directivas,
    opciones_socios,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 4: asignación y relevo de cargo -> clase cargoasignado
# (pertenece a una directiva y lo ocupa un socio)
#-----------------------------------------------------------------------
def abrir_ventana_cargos(root):
    # crea y configura la ventana secundaria para asignar o relevar cargos en una directiva.
    win = tk.Toplevel(root)
    win.title("4. Cargos Asignados - CargoAsignado")
    win.geometry("950x470")

    frame = ttk.LabelFrame(win, text="Asignación y Relevo de Cargo", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "cargos")

    # listas desplegables (combobox) para cargo asignado y cargo reemplazado
    ttk.Label(frame, text="Cargo:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    cmb_cargo = ttk.Combobox(frame, values=CARGOS, state="readonly", width=19)
    cmb_cargo.current(0)
    cmb_cargo.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Reemplaza A:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    cmb_reemplaza = ttk.Combobox(frame, values=["NINGUNO"] + CARGOS, state="readonly", width=19)
    cmb_reemplaza.current(0)
    cmb_reemplaza.grid(row=0, column=5, padx=5, pady=5)

    # selectores de calendario para rango de fechas (desde / hasta)
    ttk.Label(frame, text="Desde:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    cal_desde = crear_date_entry(frame)
    cal_desde.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Hasta:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    cal_hasta = crear_date_entry(frame)
    cal_hasta.grid(row=1, column=3, padx=5, pady=5)

    var_sustituto = tk.BooleanVar()
    var_vigente = tk.BooleanVar(value=True)
    ttk.Checkbutton(frame, text="Es Sustituto", variable=var_sustituto).grid(row=1, column=4, sticky="e", padx=5, pady=5)
    ttk.Checkbutton(frame, text="Vigente", variable=var_vigente).grid(row=1, column=5, sticky="w", padx=5, pady=5)

    # áreas de texto multilínea (text) para motivos y observaciones
    ttk.Label(frame, text="Motivo Asignación:").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
    txt_mot_asig = crear_text_area(frame, width=65, height=2)
    txt_mot_asig.grid(row=2, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Motivo Relevo:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_mot_relevo = crear_text_area(frame, width=65, height=2)
    txt_mot_relevo.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Observaciones:").grid(row=4, column=0, sticky="ne", padx=5, pady=5)
    txt_obs = crear_text_area(frame, width=65, height=2)
    txt_obs.grid(row=4, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    # directiva a la que pertenece el cargo y socio que lo ocupa (relaciones del diagrama)
    cmb_directiva = crear_selector(frame, "Directiva:", 5, 0, opciones_directivas)
    cmb_socio = crear_selector(frame, "Socio:", 5, 2, opciones_socios)

    def guardar():
        # asocia el cargo a una directiva y a un socio habilitado, si está vigente, y lo guarda en memoria.
        try:
            vigente = var_vigente.get()
            cargo_asignado = CargoAsignado(
                id=leer_id(ent_id, "cargos"),
                cargo=Cargo(cmb_cargo.get()),
                esSustituto=var_sustituto.get(),
                reemplazaA=None if cmb_reemplaza.get() == "NINGUNO" else Cargo(cmb_reemplaza.get()),
                desde=cal_desde.get_date(),
                # "hasta" solo cuenta si el cargo ya no está vigente
                hasta=None if vigente else cal_hasta.get_date(),
                vigente=vigente,
                motivoAsignacion=leer_texto(txt_mot_asig),
                motivoRelevo=leer_texto(txt_mot_relevo),
                observaciones=leer_texto(txt_obs),
                directiva=elegir(cmb_directiva, opciones_directivas, "la directiva"),
                socio=elegir(cmb_socio, opciones_socios, "el socio que ocupa el cargo"))
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("cargos", cargo_asignado, win, limpiar, "Asignación de cargo guardada.")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "cargos")
        cal_desde.set_date(date.today())
        cal_hasta.set_date(date.today())
        cmb_cargo.current(0)
        cmb_reemplaza.current(0)
        txt_mot_asig.delete("1.0", "end")
        txt_mot_relevo.delete("1.0", "end")
        txt_obs.delete("1.0", "end")
        var_sustituto.set(False)
        var_vigente.set(True)

    crear_barra_botones(win, guardar, limpiar, win, "cargos", base_datos_temporal, formatear_id)