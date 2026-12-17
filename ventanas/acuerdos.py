from comunes import (
    Acuerdo,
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
    opciones_actas,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 8: gestión de acuerdos -> clase acuerdo (pertenece a un acta)
#-----------------------------------------------------------------------
def abrir_ventana_acuerdos(root):
    # crea y configura la ventana secundaria para registrar acuerdos asociados a un acta.
    win = tk.Toplevel(root)
    win.title("8. Gestión de Acuerdos - Acuerdo")
    win.geometry("950x390")

    frame = ttk.LabelFrame(win, text="Datos del Acuerdo", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "acuerdos")

    ttk.Label(frame, text="Número Acuerdo:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    ent_num = crear_campo_numerico(frame)
    ent_num.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Responsable:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_resp = ttk.Entry(frame, width=22)
    ent_resp.grid(row=0, column=5, padx=5, pady=5)

    # selector de calendario para plazo del acuerdo
    ttk.Label(frame, text="Plazo:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    cal_plazo = crear_date_entry(frame)
    cal_plazo.grid(row=1, column=1, padx=5, pady=5)

    ttk.Label(frame, text="Votos A Favor:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    ent_favor = crear_campo_numerico(frame)
    ent_favor.grid(row=1, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Votos En Contra:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    ent_contra = crear_campo_numerico(frame)
    ent_contra.grid(row=1, column=5, padx=5, pady=5)

    # selector de calendario para fecha de retiro
    ttk.Label(frame, text="Fecha Retiro:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    cal_retiro = crear_date_entry(frame)
    cal_retiro.grid(row=2, column=1, padx=5, pady=5)

    var_vigente = tk.BooleanVar(value=True)
    ttk.Checkbutton(frame, text="Acuerdo Vigente", variable=var_vigente).grid(row=2, column=3, sticky="w", padx=5, pady=5)

    # acta a la que pertenece el acuerdo (relación acta 1 - 0..* acuerdo)
    cmb_acta = crear_selector(frame, "Acta:", 2, 4, opciones_actas)

    # áreas de texto multilínea (text) para texto del acuerdo y motivo de retiro
    ttk.Label(frame, text="Texto del Acuerdo:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_acuerdo = crear_text_area(frame, width=65, height=4)
    txt_acuerdo.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Motivo Retiro:").grid(row=4, column=0, sticky="ne", padx=5, pady=5)
    txt_motivo = crear_text_area(frame, width=65, height=2)
    txt_motivo.grid(row=4, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # valida los datos, registra el acuerdo dentro del acta seleccionada y lo guarda en memoria.
        try:
            vigente = var_vigente.get()
            acuerdo = Acuerdo(
                id=leer_id(ent_id, "acuerdos"),
                numero=leer_entero(ent_num.get(), "el número de acuerdo", obligatorio=True),
                texto=leer_texto(txt_acuerdo),
                responsable=ent_resp.get(),
                plazo=cal_plazo.get_date(),
                votosAFavor=leer_entero(ent_favor.get(), "los votos a favor", obligatorio=True),
                votosEnContra=leer_entero(ent_contra.get(), "los votos en contra", obligatorio=True),
                vigente=vigente,
                # fecha y motivo de retiro solo cuentan si el acuerdo ya no está vigente
                fechaRetiro=None if vigente else cal_retiro.get_date(),
                motivoRetiro="" if vigente else leer_texto(txt_motivo),
                acta=elegir(cmb_acta, opciones_actas, "el acta"))
        except ValueError as error:
            avisar_error(win, error)
            return
        # guardado temporal de acuerdos (objetivo 5), después de validar.
        guardar_registro("acuerdos", acuerdo, win, limpiar, "Acuerdo guardado.")

    def limpiar():
        # actualiza el id correlativo y restablece todos los campos del formulario a su estado inicial.
        actualizar_id(ent_id, "acuerdos")
        cal_plazo.set_date(date.today())
        cal_retiro.set_date(date.today())
        for e in (ent_num, ent_resp, ent_favor, ent_contra):
            e.delete(0, "end")
        txt_acuerdo.delete("1.0", "end")
        txt_motivo.delete("1.0", "end")
        var_vigente.set(True)

    crear_barra_botones(win, guardar, limpiar, win, "acuerdos", base_datos_temporal, formatear_id)