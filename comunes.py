# Funciones, clases importadas y almacenamiento compartidos por todas las ventanas.
# Interfaz gráfica: captura los datos y los entrega a las clases de modelo.py.
import math
import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from tkcalendar import DateEntry  # pip install tkcalendar
from registros import crear_barra_botones

# Las clases del diagrama están en modelo.py (debe estar en la misma carpeta)
from modelo import (EstadoSocio, Cargo, EstadoProyecto, RolProyecto,
                    Socio, Cuota, Directiva, CargoAsignado,
                    Reunion, Asistencia, Acta, Acuerdo, Proyecto, Participacion)

# Almacenamiento temporal: nueve listas del código original y participaciones.
# Los registros son objetos del modelo; se pierden al cerrar el programa.
base_datos_temporal = {
    "socios": [],
    "cuotas": [],
    "directivas": [],
    "cargos": [],
    "reuniones": [],
    "asistencias": [],
    "actas": [],
    "acuerdos": [],
    "proyectos": [],
    "participaciones": []
}

# Opciones fijas utilizadas por los formularios.
MESES = [
    "ENERO", "FEBRERO", "MARZO", "ABRIL", "MAYO", "JUNIO",
    "JULIO", "AGOSTO", "SEPTIEMBRE", "OCTUBRE", "NOVIEMBRE", "DICIEMBRE"
]

CARGOS = [c.value for c in Cargo]


# --- selector de fecha tipo calendario (DateEntry) ---
def crear_date_entry(parent):
    return DateEntry(parent, width=19, date_pattern="dd-mm-yyyy", state="readonly")


# --- cuadro de texto multilínea (Text) ---
def crear_text_area(parent, width=32, height=3):
    txt = tk.Text(parent, width=width, height=height, font=("Segoe UI", 9), wrap="word")
    return txt


# Identificadores visibles A–J; el modelo conserva los enteros y su unicidad.
CLASES_MODULO = {
    "socios": Socio,
    "cuotas": Cuota,
    "directivas": Directiva,
    "cargos": CargoAsignado,
    "reuniones": Reunion,
    "asistencias": Asistencia,
    "actas": Acta,
    "acuerdos": Acuerdo,
    "proyectos": Proyecto,
    "participaciones": Participacion,
}
# Cada módulo tiene una letra propia; el ID interno sigue siendo un entero.
LETRAS_ID = dict(zip(CLASES_MODULO, "ABCDEFGHIJ"))


def formatear_id(numero, modulo):
    if type(numero) is not int or not 1 <= numero <= 9999:
        raise ValueError("ID fuera del rango 1 a 9999.")
    return f"{numero:04d}-{LETRAS_ID[modulo]}"


def siguiente_id(modulo):
    # Un único contador por clase, incluso si se crean objetos fuera del formulario.
    numero = CLASES_MODULO[modulo].siguiente_id()
    return numero if numero <= 9999 else None


def actualizar_id(campo, modulo):
    numero = siguiente_id(modulo)
    # Se habilita la edición solo para escribir el ID generado por el sistema.
    campo.configure(state="normal")
    try:
        campo.delete(0, "end")
        campo.insert(0, formatear_id(numero, modulo) if numero is not None else "")
    finally:
        campo.configure(state="readonly")


def leer_id(campo, modulo):
    # Recalcula antes de crear el objeto si hay dos formularios abiertos.
    actualizar_id(campo, modulo)
    if siguiente_id(modulo) is None:
        raise ValueError("Se agotaron los ID de este módulo.")
    return int(campo.get()[:4])


def guardar_registro(modulo, objeto, ventana, limpiar, mensaje):
    # Se llama únicamente después de que el constructor valide el objeto.
    base_datos_temporal[modulo].append(objeto)
    # Limpiar actualiza el ID para el próximo ingreso sin borrar la lista.
    limpiar()
    messagebox.showinfo("Guardado", f"{mensaje}\nID: {formatear_id(objeto.id, modulo)}", parent=ventana)


# Campos numéricos: permiten borrar, pero no escribir letras ni signos.
def solo_numeros(texto):
    return texto == "" or (texto.isascii() and texto.isdigit())


def crear_campo_numerico(parent, width=22):
    # %P contiene el texto completo que quedaría después de editar el campo.
    return ttk.Entry(parent, width=width, validate="key",
                     validatecommand=(parent.register(solo_numeros), "%P"))


def normalizar_rut_formulario(rut):
    # El modelo valida el dígito verificador y la unicidad del RUT.
    limpio = rut.replace(".", "").replace(" ", "").upper()
    cuerpo, separador, dv = limpio.partition("-")
    if not separador:
        cuerpo, dv = limpio[:-1], limpio[-1:]
    if not cuerpo.isascii() or not cuerpo.isdigit() or int(cuerpo) == 0:
        raise ValueError("Ingrese un RUT válido.")
    if not 7 <= len(cuerpo) <= 8:
        raise ValueError("El cuerpo del RUT debe tener 7 u 8 dígitos.")
    return f"{int(cuerpo)}-{dv}"


def validar_contacto(email, telefono):
    if email.strip() and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email.strip()):
        raise ValueError("Ingrese un correo válido.")
    telefono = telefono.strip()
    if telefono:
        numero = telefono.replace(" ", "")
        if not re.fullmatch(r"\+?[0-9]{7,15}", numero):
            raise ValueError("Ingrese un teléfono válido (7 a 15 dígitos).")


class SelectorHora(ttk.Frame):
    """Selector de horas y minutos, sin escritura libre."""

    def __init__(self, parent):
        super().__init__(parent)
        self._hora = ttk.Combobox(self, values=[f"{h:02d}" for h in range(24)], width=3, state="readonly")
        self._minuto = ttk.Combobox(self, values=[f"{m:02d}" for m in range(60)], width=3, state="readonly")
        self._hora.pack(side="left")
        ttk.Label(self, text=":").pack(side="left", padx=2)
        self._minuto.pack(side="left")
        self.limpiar()

    def get(self):
        # Si falta una selección, la validación posterior decide si es obligatoria.
        hora, minuto = self._hora.get(), self._minuto.get()
        return f"{hora}:{minuto}" if hora and minuto else ""

    def limpiar(self):
        self._hora.set("")
        self._minuto.set("")


def crear_selector_hora(parent):
    return SelectorHora(parent)


# ----------------------------------------------------------------------
# Lectura de datos del formulario (convierte el texto a int, float o hora)
# Si algo está mal escrito lanzan ValueError y la ventana muestra el aviso
# ----------------------------------------------------------------------
def leer_entero(texto, nombre, obligatorio=False, minimo=0):
    texto = texto.strip()
    if not texto:
        if obligatorio or minimo > 0:
            raise ValueError(f"Debe ingresar {nombre}.")
        return 0
    if not solo_numeros(texto):
        raise ValueError(f"{nombre.capitalize()} debe ser un número entero.")
    valor = int(texto)
    if valor < minimo:
        raise ValueError(f"{nombre.capitalize()} debe ser mayor o igual a {minimo}.")
    return valor


def leer_decimal(texto, nombre, obligatorio=False):
    texto = texto.strip().replace(",", ".")
    if not texto:
        if obligatorio:
            raise ValueError(f"Debe ingresar {nombre}.")
        return 0.0
    try:
        valor = float(texto)
    except ValueError:
        raise ValueError(f"{nombre.capitalize()} debe ser un número.")
    if not math.isfinite(valor):      # float() acepta "nan" e "inf": no son montos válidos
        raise ValueError(f"{nombre.capitalize()} debe ser un número.")
    return valor


def leer_hora(texto, nombre, obligatorio=False):
    """Hora en formato HH:MM (ejemplo 18:30). Vacío = sin hora."""
    texto = texto.strip()
    if not texto:
        if obligatorio:
            raise ValueError(f"Debe seleccionar {nombre}.")
        return None
    try:
        return datetime.strptime(texto, "%H:%M").time()
    except ValueError:
        raise ValueError(f"{nombre.capitalize()} debe tener el formato HH:MM (ejemplo 18:30).")


# Lee el campo multilínea sin el salto de línea final de Tkinter.
def leer_texto(area):
    return area.get("1.0", "end-1c")


def avisar_error(win, error):
    messagebox.showwarning("Validación", str(error), parent=win)


# ----------------------------------------------------------------------
# Listas desplegables con objetos ya guardados (para las relaciones del diagrama)
# ----------------------------------------------------------------------
def opciones_socios():
    return {f"{formatear_id(s.id, 'socios')} - {s.rut} - {s.nombre}": s for s in base_datos_temporal["socios"]}


def opciones_directivas():
    return {f"{formatear_id(d.id, 'directivas')} - {d.nombre}": d for d in base_datos_temporal["directivas"]}


def opciones_reuniones():
    return {f"{formatear_id(r.id, 'reuniones')} - {r.fecha.strftime('%d-%m-%Y')}": r for r in base_datos_temporal["reuniones"]}


def opciones_actas():
    return {f"Acta {a.numero} ({formatear_id(a.id, 'actas')})": a for a in base_datos_temporal["actas"]}


def opciones_proyectos():
    return {f"{formatear_id(p.id, 'proyectos')} - {p.nombre}": p for p in base_datos_temporal["proyectos"]}


def opciones_integrantes():
    """Solo las participaciones vigentes (los que ya salieron no se pueden modificar)."""
    return {f"{formatear_id(p.id, 'participaciones')} - {p.proyecto.nombre} / {p.socio.nombre} ({p.rol.value})": p
            for p in base_datos_temporal["participaciones"] if p.vigente}


def crear_selector(parent, texto, fila, columna, obtener_opciones):
    """Combobox con los objetos guardados. Se actualiza cada vez que se abre la lista."""
    ttk.Label(parent, text=texto).grid(row=fila, column=columna, sticky="e", padx=5, pady=5)
    cmb = ttk.Combobox(parent, state="readonly", width=19)

    def actualizar():
        cmb["values"] = list(obtener_opciones().keys())

    # Actualiza las opciones al desplegar la lista, sin reabrir la ventana.
    cmb.configure(postcommand=actualizar)
    actualizar()
    if cmb["values"]:
        cmb.current(0)
    cmb.grid(row=fila, column=columna + 1, padx=5, pady=5)
    return cmb


def elegir(cmb, obtener_opciones, nombre):
    """Devuelve el objeto elegido en el selector (o avisa si no hay ninguno)."""
    # La etiqueta visible permite recuperar el objeto real, no una copia.
    obj = obtener_opciones().get(cmb.get())
    if obj is None:
        raise ValueError(f"Debe seleccionar {nombre}. Si no hay ninguno, regístrelo primero en su módulo.")
    return obj
