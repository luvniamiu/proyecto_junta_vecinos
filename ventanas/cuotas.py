from comunes import (
    Cuota,
    MESES,
    actualizar_id,
    avisar_error,
    base_datos_temporal,
    crear_barra_botones,
    crear_date_entry,
    crear_selector,
    date,
    elegir,
    formatear_id,
    guardar_registro,
    leer_decimal,
    leer_id,
    opciones_socios,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 2: gestión de cuotas -> clase cuota (cada cuota pertenece a un socio)
#-----------------------------------------------------------------------
def abrir_ventana_cuotas(root):
    # crea y configura la ventana secundaria para registrar cuotas asociadas a un socio.
    win = tk.Toplevel(root)
    win.title("2. Gestión de Cuotas - Cuota")
    win.geometry("950x290")

    frame = ttk.LabelFrame(win, text="Datos de la Cuota", padding=12)
    frame.pack(fill="both", expand=True, padx=10, pady=8)

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "cuotas")

    # lista desplegable (combobox) de meses para el período
    ttk.Label(frame, text="Período:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    cmb_periodo = ttk.Combobox(frame, values=MESES, state="readonly", width=19)
    cmb_periodo.current(0)
    cmb_periodo.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Monto ($):").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_monto = ttk.Entry(frame, width=22)
    ent_monto.grid(row=0, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Recargo ($):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    ent_recargo = ttk.Entry(frame, width=22)
    ent_recargo.grid(row=1, column=1, padx=5, pady=5)

    # selectores de calendario para emisión, vencimiento y pago
    ttk.Label(frame, text="Fecha Emisión:").grid(row=1, column=2, sticky="e", padx=5, pady=5)
    cal_emision = crear_date_entry(frame)
    cal_emision.grid(row=1, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Vencimiento:").grid(row=1, column=4, sticky="e", padx=5, pady=5)
    cal_venc = crear_date_entry(frame)
    cal_venc.grid(row=1, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Fecha Pago:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    cal_pago = crear_date_entry(frame)
    cal_pago.grid(row=2, column=1, padx=5, pady=5)

    # lista desplegable (combobox) para medio de pago
    ttk.Label(frame, text="Medio Pago:").grid(row=2, column=2, sticky="e", padx=5, pady=5)
    cmb_medio = ttk.Combobox(frame, values=["EFECTIVO", "TARJETA", "TRANSFERENCIA"], state="readonly", width=19)
    cmb_medio.current(0)
    cmb_medio.grid(row=2, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Nro Comprobante:").grid(row=2, column=4, sticky="e", padx=5, pady=5)
    ent_comp = ttk.Entry(frame, width=22)
    ent_comp.grid(row=2, column=5, padx=5, pady=5)

    # casilla de verificación (checkbutton) para cuota pagada
    var_pagada = tk.BooleanVar()
    ttk.Checkbutton(frame, text="Pagada", variable=var_pagada).grid(row=3, column=1, sticky="w", padx=5, pady=8)

    # socio al que pertenece la cuota (relación socio 1 - 0..* cuota)
    cmb_socio = crear_selector(frame, "Socio:", 3, 2, opciones_socios)

    def guardar():
        # valida los datos, crea la cuota vinculada al socio seleccionado y la guarda en memoria.
        try:
            pagada = var_pagada.get()
            if pagada and cal_pago.get_date() < cal_emision.get_date():
                raise ValueError("El pago no puede ser anterior a la emisión.")
            monto = leer_decimal(ent_monto.get(), "el monto", obligatorio=True)
            if monto <= 0:
                raise ValueError("El monto debe ser positivo.")
            cuota = Cuota(
                id=leer_id(ent_id, "cuotas"),
                periodo=cmb_periodo.get(),
                monto=monto,
                recargo=leer_decimal(ent_recargo.get(), "el recargo"),
                fechaEmision=cal_emision.get_date(),
                vencimiento=cal_venc.get_date(),
                # fecha y medio de pago solo cuentan si la cuota está pagada
                fechaPago=cal_pago.get_date() if pagada else None,
                medioPago=cmb_medio.get() if pagada else "",
                nroComprobante=ent_comp.get() if pagada else "",
                pagada=pagada,
                socio=elegir(cmb_socio, opciones_socios, "el socio de la cuota"))
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("cuotas", cuota, win, limpiar, "Cuota guardada.")

    def limpiar():
        # actualiza el id correlativo y restablece el formulario conservando el socio seleccionado.
        actualizar_id(ent_id, "cuotas")
        cal_emision.set_date(date.today())
        cal_venc.set_date(date.today())
        cal_pago.set_date(date.today())
        for e in (ent_monto, ent_recargo, ent_comp):
            e.delete(0, "end")
        cmb_periodo.current(0)
        cmb_medio.current(0)
        var_pagada.set(False)

    crear_barra_botones(win, guardar, limpiar, win, "cuotas", base_datos_temporal, formatear_id)