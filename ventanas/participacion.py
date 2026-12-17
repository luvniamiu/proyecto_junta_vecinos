from comunes import (
    Participacion,
    RolProyecto,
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
    messagebox,
    opciones_integrantes,
    opciones_proyectos,
    opciones_socios,
    tk,
    ttk,
)

#-----------------------------------------------------------------------
# ventana 10: integrantes de proyectos -> clase participacion
# (agregar, relegar, retirar, cambiar rol y cancelar proyecto)
#-----------------------------------------------------------------------
def abrir_ventana_participacion(root):
    # crea y configura la ventana secundaria para gestionar integrantes y cancelación de proyectos.
    win = tk.Toplevel(root)
    win.title("10. Integrantes de Proyectos - Participacion")
    win.geometry("950x640")

    # ---------------- parte 1: agregar un integrante ----------------
    frame = ttk.LabelFrame(win, text="Agregar integrante a un proyecto", padding=12)
    frame.pack(fill="x", padx=10, pady=(8, 4))

    ttk.Label(frame, text="ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    ent_id = ttk.Entry(frame, width=22)
    ent_id.grid(row=0, column=1, padx=5, pady=5)
    actualizar_id(ent_id, "participaciones")

    ttk.Label(frame, text="Rol:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    cmb_rol = ttk.Combobox(frame, values=[r.value for r in RolProyecto], state="readonly", width=19)
    cmb_rol.current(0)
    cmb_rol.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(frame, text="Horas Semanales:").grid(row=0, column=4, sticky="e", padx=5, pady=5)
    ent_horas = crear_campo_numerico(frame)
    ent_horas.grid(row=0, column=5, padx=5, pady=5)

    ttk.Label(frame, text="Desde:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    cal_desde = crear_date_entry(frame)
    cal_desde.grid(row=1, column=1, padx=5, pady=5)

    cmb_proyecto = crear_selector(frame, "Proyecto:", 1, 2, opciones_proyectos)
    cmb_socio = crear_selector(frame, "Socio:", 1, 4, opciones_socios)

    ttk.Label(frame, text="Funciones:").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
    txt_fun = crear_text_area(frame, width=65, height=2)
    txt_fun.grid(row=2, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    ttk.Label(frame, text="Observaciones:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
    txt_obs = crear_text_area(frame, width=65, height=2)
    txt_obs.grid(row=3, column=1, columnspan=5, sticky="w", padx=5, pady=5)

    def guardar():
        # registra al integrante mediante una participación asociada al proyecto y lo guarda en memoria.
        try:
            # el integrante nace vigente (hasta = vacío). las reglas las aplica la clase:
            # solo un socio activo y sin duplicados vigentes en el mismo proyecto.
            participacion = Participacion(
                id=leer_id(ent_id, "participaciones"),
                rol=RolProyecto(cmb_rol.get()),
                desde=cal_desde.get_date(),
                hasta=None,
                vigente=True,
                tipoSalida="",
                motivoRelevo="",
                funciones=leer_texto(txt_fun),
                horasSemanales=leer_entero(ent_horas.get(), "las horas semanales"),
                observaciones=leer_texto(txt_obs),
                proyecto=elegir(cmb_proyecto, opciones_proyectos, "el proyecto"),
                socio=elegir(cmb_socio, opciones_socios, "el socio"))
        except ValueError as error:
            avisar_error(win, error)
            return
        guardar_registro("participaciones", participacion, win, limpiar, "Integrante agregado al proyecto.")

    def limpiar():
        # actualiza el id correlativo y restablece los campos de ingreso de integrantes.
        actualizar_id(ent_id, "participaciones")
        cal_desde.set_date(date.today())
        for e in (ent_horas,):
            e.delete(0, "end")
        cmb_rol.current(0)
        txt_fun.delete("1.0", "end")
        txt_obs.delete("1.0", "end")

    # ---------------- parte 2: acciones sobre lo ya guardado ----------------
    acciones = ttk.LabelFrame(win, text="Acciones sobre integrantes y proyectos", padding=12)
    acciones.pack(fill="x", padx=10, pady=4)

    cmb_integrante = crear_selector(acciones, "Integrante vigente:", 0, 0, opciones_integrantes)
    cmb_integrante.configure(width=40)
    cmb_integrante.set("")

    ttk.Label(acciones, text="Nuevo rol:").grid(row=0, column=2, sticky="e", padx=5, pady=5)
    cmb_nuevo_rol = ttk.Combobox(acciones, values=[r.value for r in RolProyecto], state="readonly", width=19)
    cmb_nuevo_rol.current(0)
    cmb_nuevo_rol.grid(row=0, column=3, padx=5, pady=5)

    ttk.Label(acciones, text="Motivo:").grid(row=1, column=0, sticky="ne", padx=5, pady=5)
    txt_motivo = crear_text_area(acciones, width=65, height=2)
    txt_motivo.grid(row=1, column=1, columnspan=3, sticky="w", padx=5, pady=5)
    ttk.Label(acciones, text="(el motivo se exige al relegar un integrante o al cancelar un proyecto)").grid(
        row=2, column=1, columnspan=3, sticky="w", padx=5)

    def ejecutar(accion, mensaje):
        # aplica una operación sobre la participación seleccionada y muestra confirmación.
        try:
            participacion = elegir(cmb_integrante, opciones_integrantes, "el integrante")
            accion(participacion)
        except ValueError as error:
            avisar_error(win, error)
            return
        cmb_integrante.set("")
        messagebox.showinfo("Listo", mensaje, parent=win)

    def relegar():
        # relega al integrante seleccionado registrando el motivo indicado y la fecha actual.
        ejecutar(lambda p: p.relegar(leer_texto(txt_motivo), date.today()),
                 "Integrante relegado. Quedó registrado el motivo.")

    def retirar():
        # retira voluntariamente al integrante seleccionado sin sanción.
        ejecutar(lambda p: p.retirar(date.today()),
                 "Integrante retirado (salida voluntaria, sin sanción).")

    def cambiar_rol():
        # actualiza el rol del integrante seleccionado por el elegido en la lista.
        ejecutar(lambda p: p.cambiarRol(RolProyecto(cmb_nuevo_rol.get())),
                 "Rol actualizado.")

    botones = ttk.Frame(acciones)
    botones.grid(row=3, column=0, columnspan=4, sticky="w", pady=(6, 0))
    ttk.Button(botones, text="Relegar", command=relegar).pack(side="left", padx=5)
    ttk.Button(botones, text="Retirar", command=retirar).pack(side="left", padx=5)
    ttk.Button(botones, text="Cambiar rol", command=cambiar_rol).pack(side="left", padx=5)

    # ---------------- parte 3: cancelar un proyecto ----------------
    cancelacion = ttk.LabelFrame(win, text="Cancelar un proyecto (cierra todas sus participaciones vigentes)", padding=12)
    cancelacion.pack(fill="x", padx=10, pady=4)

    cmb_proy_canc = crear_selector(cancelacion, "Proyecto:", 0, 0, opciones_proyectos)
    cmb_proy_canc.configure(width=40)

    def cancelar_proyecto():
        # solicita confirmación antes de cancelar el proyecto y cerrar sus participaciones vigentes.
        try:
            proyecto = elegir(cmb_proy_canc, opciones_proyectos, "el proyecto")
            if not messagebox.askyesno("Confirmar", f"¿Cancelar el proyecto '{proyecto.nombre}'?\nSe cerrarán todas sus participaciones vigentes.", parent=win):
                return
            proyecto.cancelar(leer_texto(txt_motivo))
        except ValueError as error:
            avisar_error(win, error)
            return
        cmb_integrante.set("")
        messagebox.showinfo("Listo", "Proyecto cancelado. Se conserva el historial.", parent=win)

    ttk.Button(cancelacion, text="Cancelar proyecto", command=cancelar_proyecto).grid(row=0, column=2, padx=10, pady=5)

    crear_barra_botones(win, guardar, limpiar, win, "participaciones", base_datos_temporal, formatear_id)