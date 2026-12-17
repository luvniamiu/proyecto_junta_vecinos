# barra de botones y visor de registros del modelo.
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, time
from enum import Enum
import re

# atributos públicos y relaciones del modelo; no se exponen variables privadas.
CAMPOS = {'socios': ['id',
            'rut',
            'nombre',
            'email',
            'telefono',
            'direccion',
            'fechaIngreso',
            'fechaRetiro',
            'motivoRetiro',
            'estado',
            'cuotas'],
 'cuotas': ['id',
            'periodo',
            'monto',
            'recargo',
            'fechaEmision',
            'vencimiento',
            'fechaPago',
            'medioPago',
            'nroComprobante',
            'pagada',
            'socio'],
 'directivas': ['id',
                'nombre',
                'periodo',
                'fechaEleccion',
                'lugarEleccion',
                'fechaInicio',
                'fechaTermino',
                'vigente',
                'observaciones',
                'fechaCreacion',
                'cargos'],
 'cargos': ['id',
            'cargo',
            'esSustituto',
            'reemplazaA',
            'desde',
            'hasta',
            'vigente',
            'motivoAsignacion',
            'motivoRelevo',
            'observaciones',
            'directiva',
            'socio'],
 'reuniones': ['id',
               'fecha',
               'horaInicio',
               'horaTermino',
               'lugar',
               'tipo',
               'tabla',
               'quorumMinimo',
               'realizada',
               'quorumAlcanzado',
               'asistencias',
               'acta'],
 'asistencias': ['id',
                 'presente',
                 'horaLlegada',
                 'horaSalida',
                 'justificada',
                 'justificacion',
                 'conDerechoAVoto',
                 'representadoPor',
                 'observaciones',
                 'fechaRegistro',
                 'reunion',
                 'socio'],
 'actas': ['id',
           'numero',
           'fecha',
           'resumen',
           'totalAsistentes',
           'redactadaPor',
           'aprobada',
           'fechaAprobacion',
           'observaciones',
           'fechaCreacion',
           'reunion',
           'acuerdos'],
 'acuerdos': ['id',
              'numero',
              'texto',
              'responsable',
              'plazo',
              'votosAFavor',
              'votosEnContra',
              'vigente',
              'fechaRetiro',
              'motivoRetiro',
              'acta'],
 'proyectos': ['id',
               'nombre',
               'descripcion',
               'objetivo',
               'presupuesto',
               'fechaInicio',
               'fechaTerminoEstimada',
               'estado',
               'fechaCancelacion',
               'motivoCancelacion',
               'participaciones'],
 'participaciones': ['id',
                     'rol',
                     'desde',
                     'hasta',
                     'vigente',
                     'tipoSalida',
                     'motivoRelevo',
                     'funciones',
                     'horasSemanales',
                     'observaciones',
                     'proyecto',
                     'socio']}

# relaciona el nombre de cada clase con su clave de módulo correspondiente.
MODULOS_CLASE = {'Socio': 'socios', 'Cuota': 'cuotas', 'Directiva': 'directivas', 'CargoAsignado': 'cargos', 'Reunion': 'reuniones', 'Asistencia': 'asistencias', 'Acta': 'actas', 'Acuerdo': 'acuerdos', 'Proyecto': 'proyectos', 'Participacion': 'participaciones'}


def valor_visible(valor, formatear_id):
    # convierte tipos de datos y relaciones del modelo en texto legible sin alterar el objeto original.
    if valor is None:
        return ""
    if isinstance(valor, Enum):
        return valor.value
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    if isinstance(valor, date):
        return valor.strftime("%d-%m-%Y")
    if isinstance(valor, time):
        return valor.strftime("%H:%M")
    if isinstance(valor, (tuple, list)):
        return ", ".join(valor_visible(v, formatear_id) for v in valor)
    # las relaciones se muestran por id y nombre, sin recorrer objetos anidados.
    modulo = MODULOS_CLASE.get(type(valor).__name__)
    if modulo:
        identificador = formatear_id(valor.id, modulo)
        nombre = getattr(valor, "nombre", "")
        return f"{identificador} - {nombre}" if nombre else identificador
    return valor


def preparar_registro(objeto, modulo, formatear_id):
    # crea una copia en diccionario para el visor; no modifica el registro original.
    # getattr consulta las propiedades públicas definidas en campos.
    fila = {campo: valor_visible(getattr(objeto, campo), formatear_id)
            for campo in CAMPOS[modulo]}
    fila["id"] = formatear_id(objeto.id, modulo)
    return fila


def nombre_columna(campo):
    # formatea el nombre interno de un atributo para mostrarlo como encabezado legible de columna.
    if campo == "id":
        return "ID"
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", campo).replace("_", " ").capitalize()


def ver_registros(padre, titulo, registros, modulo, formatear_id):
    # crea una ventana secundaria donde se muestran todos los registros que han sido guardados.
    # comprobamos si la lista de registros está vacía.
    if not registros:
        # si no existen registros, mostramos un mensaje informativo.
        messagebox.showinfo(
            "Registros",
            "Todavía no hay registros guardados.",
            parent=padre
        )
        # return finaliza la función para evitar crear una ventana vacía.
        return

    # convierte los objetos a filas únicamente para mostrarlos.
    registros = [preparar_registro(objeto, modulo, formatear_id) for objeto in registros]
    # la vista es una instantánea: al reabrirla se leen los datos actuales.

    # creamos una nueva ventana secundaria.
    v = tk.Toplevel(padre)

    # establecemos el título de la nueva ventana.
    v.title("Registros - " + titulo)

    # establecemos el ancho y alto de la ventana.
    v.geometry("900x420")

    # creamos un contenedor para organizar los elementos de la ventana.
    caja = ttk.Frame(v, padding=8)

    # ubicamos el contenedor y hacemos que ocupe todo el espacio disponible.
    caja.pack(fill="both", expand=True)

    # obtenemos los nombres de las columnas utilizando las claves
    # de todos los registros, sin repetir claves.
    columnas = list(dict.fromkeys(k for r in registros for k in r))

    # creamos una tabla treeview para mostrar los registros.
    # columns define las columnas y show="headings" muestra sus encabezados.
    tabla = ttk.Treeview(
        caja,
        columns=columnas,
        show="headings",
        height=8
    )

    # recorremos todas las columnas de la tabla.
    for c in columnas:
        # establecemos el nombre que aparecerá en el encabezado.
        tabla.heading(c, text=nombre_columna(c))

        # establecemos el ancho de cada columna.
        # stretch=False evita que se modifique automáticamente su tamaño.
        tabla.column(c, width=120, stretch=False)

    # creamos una barra de desplazamiento vertical.
    sy = ttk.Scrollbar(
        caja,
        orient="vertical",
        command=tabla.yview
    )

    # creamos una barra de desplazamiento horizontal.
    sx = ttk.Scrollbar(
        caja,
        orient="horizontal",
        command=tabla.xview
    )

    # conectamos las barras de desplazamiento con la tabla.
    tabla.configure(
        yscrollcommand=sy.set,
        xscrollcommand=sx.set
    )

    # ubicamos la tabla en la primera fila y primera columna.
    tabla.grid(row=0, column=0, sticky="nsew")

    # ubicamos la barra vertical a la derecha de la tabla.
    sy.grid(row=0, column=1, sticky="ns")

    # ubicamos la barra horizontal debajo de la tabla.
    sx.grid(row=1, column=0, sticky="ew")

    # permitimos que la primera fila del contenedor se expanda.
    caja.rowconfigure(0, weight=1)

    # permitimos que la primera columna del contenedor se expanda.
    caja.columnconfigure(0, weight=1)

    # recorremos todos los registros guardados.
    for i, r in enumerate(registros):
        # insertamos cada registro como una nueva fila de la tabla.
        # iid identifica cada fila mediante un número.
        # replace() reemplaza los saltos de línea por espacios.
        tabla.insert(
            "",
            "end",
            iid=str(i),
            values=[str(r.get(c, "")).replace("\n", " ") for c in columnas]
        )

    # creamos un cuadro de texto para mostrar los detalles del registro seleccionado.
    # height=8 establece su altura y state="disabled" impide modificarlo.
    detalle = tk.Text(
        v,
        height=8,
        wrap="word",
        state="disabled"
    )

    # ubicamos el cuadro de detalles debajo de la tabla.
    detalle.pack(fill="x", padx=8, pady=(0, 8))

    def mostrar(_):
        # muestra los detalles del registro cuando el usuario selecciona una fila de la tabla.
        # comprobamos si existe alguna fila seleccionada.
        if not tabla.selection():
            return

        # obtenemos el registro correspondiente a la fila seleccionada.
        # selection()[0] devuelve el identificador de la fila.
        r = registros[int(tabla.selection()[0])]

        # habilitamos temporalmente el cuadro de texto para modificarlo.
        detalle.config(state="normal")

        # eliminamos el contenido anterior del cuadro de detalles.
        detalle.delete("1.0", "end")

        # insertamos todos los datos del registro.
        # items() permite recorrer las claves y valores del diccionario.
        detalle.insert(
            "1.0",
            "\n".join(f"{nombre_columna(k)}: {val}" for k, val in r.items())
        )

        # volvemos a bloquear el cuadro de texto para evitar modificaciones.
        detalle.config(state="disabled")

    # asociamos el evento de selección de una fila con la función mostrar().
    # cuando el usuario selecciona un registro, se muestran sus detalles.
    tabla.bind("<<TreeviewSelect>>", mostrar)


def crear_barra_botones(parent, cmd_guardar, cmd_limpiar, ventana, modulo, base, formatear_id):
    # crea los cuatro botones con los callbacks originales de cada formulario.
    # recibe los widgets contenedores, dos funciones, la clave del módulo y el diccionario compartido.
    f = ttk.Frame(parent, padding=(10, 8))
    # empaquetar primero la barra evita que el formulario oculte los botones.
    f.pack(fill="x", side="bottom", before=parent.pack_slaves()[0])
    ttk.Button(f, text="Guardar", command=cmd_guardar).pack(side="right", padx=5)
    ttk.Button(f, text="Limpiar", command=cmd_limpiar).pack(side="right", padx=5)
    # lambda consulta la lista actual al pulsar el botón, no al crear la ventana.
    ttk.Button(f, text="Ver registros", command=lambda: ver_registros(
        ventana, ventana.title(), base[modulo], modulo, formatear_id)).pack(side="right", padx=5)
    ttk.Button(f, text="Cerrar", command=ventana.destroy).pack(side="left", padx=5)