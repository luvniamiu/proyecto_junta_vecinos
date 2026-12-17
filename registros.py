"""Barra de botones y visor de registros del modelo."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, time
from enum import Enum
import re

# Atributos públicos y relaciones del modelo; no se exponen variables privadas.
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

MODULOS_CLASE = {'Socio': 'socios', 'Cuota': 'cuotas', 'Directiva': 'directivas', 'CargoAsignado': 'cargos', 'Reunion': 'reuniones', 'Asistencia': 'asistencias', 'Acta': 'actas', 'Acuerdo': 'acuerdos', 'Proyecto': 'proyectos', 'Participacion': 'participaciones'}


def valor_visible(valor, formatear_id):
    # Convierte tipos del modelo en valores legibles sin alterar los originales.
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
    # Las relaciones se muestran por ID y nombre, sin recorrer objetos anidados.
    modulo = MODULOS_CLASE.get(type(valor).__name__)
    if modulo:
        identificador = formatear_id(valor.id, modulo)
        nombre = getattr(valor, "nombre", "")
        return f"{identificador} - {nombre}" if nombre else identificador
    return valor


def preparar_registro(objeto, modulo, formatear_id):
    """Crea una copia para el visor; no modifica el registro original."""
    # getattr consulta las propiedades públicas definidas en CAMPOS.
    fila = {campo: valor_visible(getattr(objeto, campo), formatear_id)
            for campo in CAMPOS[modulo]}
    fila["id"] = formatear_id(objeto.id, modulo)
    return fila


def nombre_columna(campo):
    if campo == "id":
        return "ID"
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", campo).replace("_", " ").capitalize()



def ver_registros(padre, titulo, registros, modulo, formatear_id):
    """
    Crea una ventana secundaria donde se muestran
    todos los registros que han sido guardados.
    """

    # Comprobamos si la lista de registros está vacía.
    if not registros:

        # Si no existen registros, mostramos un mensaje informativo.
        messagebox.showinfo(
            "Registros",
            "Todavía no hay registros guardados.",
            parent=padre
        )

        # return finaliza la función para evitar crear una ventana vacía.
        return

    # Convierte los objetos a filas únicamente para mostrarlos.
    registros = [preparar_registro(objeto, modulo, formatear_id) for objeto in registros]
    # La vista es una instantánea: al reabrirla se leen los datos actuales.

    # Creamos una nueva ventana secundaria.
    v = tk.Toplevel(padre)

    # Establecemos el título de la nueva ventana.
    v.title("Registros - " + titulo)

    # Establecemos el ancho y alto de la ventana.
    v.geometry("900x420")

    # Creamos un contenedor para organizar los elementos de la ventana.
    caja = ttk.Frame(v, padding=8)

    # Ubicamos el contenedor y hacemos que ocupe todo el espacio disponible.
    caja.pack(fill="both", expand=True)

    # Obtenemos los nombres de las columnas utilizando las claves
    # de todos los registros, sin repetir claves.
    columnas = list(dict.fromkeys(k for r in registros for k in r))

    # Creamos una tabla Treeview para mostrar los registros.
    # columns define las columnas y show="headings" muestra sus encabezados.
    tabla = ttk.Treeview(
        caja,
        columns=columnas,
        show="headings",
        height=8
    )

    # Recorremos todas las columnas de la tabla.
    for c in columnas:

        # Establecemos el nombre que aparecerá en el encabezado.
        tabla.heading(c, text=nombre_columna(c))

        # Establecemos el ancho de cada columna.
        # stretch=False evita que se modifique automáticamente su tamaño.
        tabla.column(c, width=120, stretch=False)

    # Creamos una barra de desplazamiento vertical.
    sy = ttk.Scrollbar(
        caja,
        orient="vertical",
        command=tabla.yview
    )

    # Creamos una barra de desplazamiento horizontal.
    sx = ttk.Scrollbar(
        caja,
        orient="horizontal",
        command=tabla.xview
    )

    # Conectamos las barras de desplazamiento con la tabla.
    tabla.configure(
        yscrollcommand=sy.set,
        xscrollcommand=sx.set
    )

    # Ubicamos la tabla en la primera fila y primera columna.
    tabla.grid(row=0, column=0, sticky="nsew")

    # Ubicamos la barra vertical a la derecha de la tabla.
    sy.grid(row=0, column=1, sticky="ns")

    # Ubicamos la barra horizontal debajo de la tabla.
    sx.grid(row=1, column=0, sticky="ew")

    # Permitimos que la primera fila del contenedor se expanda.
    caja.rowconfigure(0, weight=1)

    # Permitimos que la primera columna del contenedor se expanda.
    caja.columnconfigure(0, weight=1)

    # Recorremos todos los registros guardados.
    for i, r in enumerate(registros):

        # Insertamos cada registro como una nueva fila de la tabla.
        # iid identifica cada fila mediante un número.
        # replace() reemplaza los saltos de línea por espacios.
        tabla.insert(
            "",
            "end",
            iid=str(i),
            values=[str(r.get(c, "")).replace("\n", " ") for c in columnas]
        )

    # Creamos un cuadro de texto para mostrar los detalles del registro seleccionado.
    # height=8 establece su altura y state="disabled" impide modificarlo.
    detalle = tk.Text(
        v,
        height=8,
        wrap="word",
        state="disabled"
    )

    # Ubicamos el cuadro de detalles debajo de la tabla.
    detalle.pack(fill="x", padx=8, pady=(0, 8))

    def mostrar(_):
        """
        Muestra los detalles del registro cuando el usuario
        selecciona una fila de la tabla.
        """

        # Comprobamos si existe alguna fila seleccionada.
        if not tabla.selection():
            return

        # Obtenemos el registro correspondiente a la fila seleccionada.
        # selection()[0] devuelve el identificador de la fila.
        r = registros[int(tabla.selection()[0])]

        # Habilitamos temporalmente el cuadro de texto para modificarlo.
        detalle.config(state="normal")

        # Eliminamos el contenido anterior del cuadro de detalles.
        detalle.delete("1.0", "end")

        # Insertamos todos los datos del registro.
        # items() permite recorrer las claves y valores del diccionario.
        detalle.insert(
            "1.0",
            "\n".join(f"{nombre_columna(k)}: {val}" for k, val in r.items())
        )

        # Volvemos a bloquear el cuadro de texto para evitar modificaciones.
        detalle.config(state="disabled")

    # Asociamos el evento de selección de una fila con la función mostrar().
    # Cuando el usuario selecciona un registro, se muestran sus detalles.
    tabla.bind("<<TreeviewSelect>>", mostrar)


def crear_barra_botones(parent, cmd_guardar, cmd_limpiar, ventana, modulo, base, formatear_id):
    """Crea los cuatro botones con los callbacks originales de cada formulario.

    Recibe los widgets contenedores, dos funciones, la clave del módulo y
    el diccionario compartido. No devuelve un valor ni modifica los registros.
    """
    f = ttk.Frame(parent, padding=(10, 8))
    # Empaquetar primero la barra evita que el formulario oculte los botones.
    f.pack(fill="x", side="bottom", before=parent.pack_slaves()[0])
    ttk.Button(f, text="Guardar", command=cmd_guardar).pack(side="right", padx=5)
    ttk.Button(f, text="Limpiar", command=cmd_limpiar).pack(side="right", padx=5)
    # lambda consulta la lista actual al pulsar el botón, no al crear la ventana.
    ttk.Button(f, text="Ver registros", command=lambda: ver_registros(
        ventana, ventana.title(), base[modulo], modulo, formatear_id)).pack(side="right", padx=5)
    ttk.Button(f, text="Cerrar", command=ventana.destroy).pack(side="left", padx=5)
