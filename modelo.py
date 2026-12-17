# modelo del dominio: entidades, asociaciones y reglas de negocio del uml.
import math
from datetime import date, time
from enum import Enum


# ======================================================================
# enumeraciones
# ======================================================================
class EstadoSocio(Enum):
    # estados posibles en los que puede encontrarse un socio.
    ACTIVO = "ACTIVO"
    ATRASADO = "ATRASADO"
    SUSPENDIDO = "SUSPENDIDO"
    RETIRADO = "RETIRADO"


class Cargo(Enum):
    # cargos disponibles dentro de la directiva de la junta de vecinos.
    PRESIDENTE = "PRESIDENTE"
    VICEPRESIDENTE = "VICEPRESIDENTE"
    SECRETARIO = "SECRETARIO"
    TESORERO = "TESORERO"
    SECRETARIO_SUSTITUTO = "SECRETARIO_SUSTITUTO"
    TESORERO_SUSTITUTO = "TESORERO_SUSTITUTO"
    DIRECTOR = "DIRECTOR"


class RolProyecto(Enum):
    # roles que puede desempeñar un socio dentro de un proyecto.
    ENCARGADO = "ENCARGADO"
    PARTICIPANTE = "PARTICIPANTE"


class EstadoProyecto(Enum):
    # estados del ciclo de vida de un proyecto comunitario.
    PROPUESTO = "PROPUESTO"
    EN_EJECUCION = "EN_EJECUCION"
    FINALIZADO = "FINALIZADO"
    CANCELADO = "CANCELADO"


# quién reemplaza a quién al relegar un cargo (nota del diagrama 1)
REEMPLAZOS = {
    Cargo.PRESIDENTE: Cargo.VICEPRESIDENTE,
    Cargo.SECRETARIO: Cargo.SECRETARIO_SUSTITUTO,
    Cargo.TESORERO: Cargo.TESORERO_SUSTITUTO,
}


# ======================================================================
# utilidades internas
# ======================================================================
def con_getters(*nombres):
    # crea una propiedad de solo lectura por cada atributo privado (-nombre).
    # genera los getters sin repetir una propiedad por cada atributo.
    def aplicar(clase):
        # asigna las propiedades de solo lectura a la clase indicada.
        for n in nombres:
            setattr(clase, n, property(lambda self, _n="_" + n: getattr(self, _n)))
        return clase
    return aplicar


class Entidad:
    # base de las clases con atributo id: evita que el id se repita dentro de una clase.

    # cada subclase mantiene su propio conjunto de identificadores usados.
    def __init_subclass__(cls, **kwargs):
        # inicializa un conjunto de ids independiente para cada subclase que herede de entidad.
        super().__init_subclass__(**kwargs)
        cls._ids = set()

    @classmethod
    def siguiente_id(cls):
        # calcula y devuelve el siguiente id entero disponible para la clase.
        return max(cls._ids, default=0) + 1

    @classmethod
    def _reservar_id(cls, id):
        # valida y reserva un id entero positivo y único dentro de la clase.
        # reserva un entero único para esta clase; no incluye la letra visual.
        if id is None:
            id = cls.siguiente_id()
        if not isinstance(id, int) or id <= 0:
            raise ValueError("El ID debe ser un número entero positivo.")
        if id in cls._ids:
            raise ValueError(f"Ya existe un registro de {cls.__name__} con ID {id}.")
        cls._ids.add(id)
        return id


# validaciones comunes para evitar repetir comprobaciones en los constructores.
def _texto(valor, nombre, obligatorio=False):
    # limpia espacios de un texto y valida que no esté vacío si es obligatorio.
    valor = (valor or "").strip()
    if obligatorio and not valor:
        raise ValueError(f"Debe ingresar {nombre}.")
    return valor


def _fecha(valor, nombre, obligatoria=True):
    # valida que el valor sea una fecha (date) y comprueba si es obligatoria.
    if valor is None:
        if obligatoria:
            raise ValueError(f"Debe ingresar {nombre}.")
        return None
    if not isinstance(valor, date):
        raise ValueError(f"{nombre} no es una fecha válida.")
    return valor


def _hora(valor, nombre):
    # valida que el valor, si existe, sea un objeto de tipo hora (time).
    if valor is not None and not isinstance(valor, time):
        raise ValueError(f"{nombre} no es una hora válida.")
    return valor


def _validar_rut(rut):
    # valida un rut chileno con el algoritmo módulo 11 y lo devuelve como 12345678-5.
    # acepta puntos y guion (12.345.678-5) o sin ellos (123456785).
    limpio = rut.replace(".", "").replace(" ", "").upper()
    if "-" in limpio:
        cuerpo, _, dv = limpio.rpartition("-")
    else:
        cuerpo, dv = limpio[:-1], limpio[-1:]
    if not cuerpo.isdigit() or not 7 <= len(cuerpo) <= 8 or len(dv) != 1 or dv not in "0123456789K":
        raise ValueError("El RUT no es válido. Use el formato 12.345.678-5 o 12345678-5.")
    # se multiplica cada dígito, de derecha a izquierda, por 2, 3, 4, 5, 6, 7, 2, 3...
    suma = sum(int(d) * (2 + i % 6) for i, d in enumerate(reversed(cuerpo)))
    resto = 11 - suma % 11
    esperado = "0" if resto == 11 else "K" if resto == 10 else str(resto)
    if dv != esperado:
        raise ValueError("El RUT no es válido: el dígito verificador no corresponde.")
    return f"{cuerpo}-{dv}"


# rechaza negativos y valores especiales (nan e infinito).
def _no_negativo(valor, nombre):
    # verifica que el valor numérico sea finito y mayor o igual a cero.
    if not math.isfinite(valor):
        raise ValueError(f"{nombre} debe ser un número válido.")
    if valor < 0:
        raise ValueError(f"{nombre} no puede ser negativo.")
    return valor


# ======================================================================
# diagrama 1: socio, cuota, directiva y cargoasignado
# ======================================================================
@con_getters("id", "rut", "nombre", "email", "telefono", "direccion",
             "fechaIngreso", "fechaRetiro", "motivoRetiro", "estado")
class Socio(Entidad):
    # miembro de la organización. un socio nunca se elimina: al retirarse queda retirado.
    _ruts = set()

    def __init__(self, id, rut, nombre, email, telefono, direccion, fechaIngreso,
                 fechaRetiro=None, motivoRetiro="", estado=EstadoSocio.ACTIVO):
        # inicializa un socio validando su rut único, datos obligatorios, fechas y estado.
        rut = _validar_rut(_texto(rut, "el RUT", True))
        nombre = _texto(nombre, "el nombre", True)
        if rut in Socio._ruts:
            raise ValueError("Ya existe un socio con ese RUT.")
        if not isinstance(estado, EstadoSocio):
            raise ValueError("El estado del socio no es válido.")
        fechaIngreso = _fecha(fechaIngreso, "la fecha de ingreso")
        fechaRetiro = _fecha(fechaRetiro, "la fecha de retiro", False)
        motivoRetiro = _texto(motivoRetiro, "el motivo de retiro")
        if estado == EstadoSocio.RETIRADO and not motivoRetiro:
            raise ValueError("Un socio RETIRADO necesita un motivo de retiro.")
        self._id = self._reservar_id(id)
        # se registra el rut normalizado para impedir duplicados.
        Socio._ruts.add(rut)
        self._rut = rut
        self._nombre = nombre
        self._email = _texto(email, "el correo")
        self._telefono = _texto(telefono, "el teléfono")
        self._direccion = _texto(direccion, "la dirección")
        self._fechaIngreso = fechaIngreso
        self._fechaRetiro = fechaRetiro
        self._motivoRetiro = motivoRetiro
        self._estado = estado
        self._cuotas = []          # extremo de la asociación "paga" (socio 1 - 0..* cuota)

    @property
    def cuotas(self):
        # devuelve una tupla de solo lectura con las cuotas asociadas al socio.
        return tuple(self._cuotas)

    def actualizarEstado(self, estado):
        # actualiza el estado del socio validando que pertenezca a estadosocio.
        if not isinstance(estado, EstadoSocio):
            raise ValueError("El estado del socio no es válido.")
        self._estado = estado

    def actualizarContacto(self, email, telefono):
        # actualiza el correo y/o teléfono exigiendo al menos un medio de contacto.
        email, telefono = _texto(email, "el correo"), _texto(telefono, "el teléfono")
        if not email and not telefono:
            raise ValueError("Debe ingresar al menos un medio de contacto (correo o teléfono).")
        self._email, self._telefono = email, telefono

    def estaHabilitado(self):
        # solo un socio activo puede votar, ocupar cargos, ser encargado y contar para el quórum.
        return self._estado == EstadoSocio.ACTIVO

    def retirar(self, motivo):
        # marca al socio como retirado guardando la fecha actual y el motivo obligatorio.
        motivo = _texto(motivo, "el motivo del retiro", True)
        if self._estado == EstadoSocio.RETIRADO:
            raise ValueError("El socio ya está RETIRADO.")
        self._estado = EstadoSocio.RETIRADO
        self._fechaRetiro = date.today()
        self._motivoRetiro = motivo

    def __str__(self):
        # devuelve una representación en texto del socio con su rut y nombre.
        return f"{self._rut} - {self._nombre}"


@con_getters("id", "periodo", "monto", "recargo", "fechaEmision", "vencimiento",
             "fechaPago", "medioPago", "nroComprobante", "pagada")
class Cuota(Entidad):
    # representa una cuota económica asociada a un socio.

    def __init__(self, id, periodo, monto, recargo, fechaEmision, vencimiento,
                 fechaPago, medioPago, nroComprobante, pagada, socio):
        # inicializa una cuota validando montos, fechas y vinculándola con su socio.
        if not isinstance(socio, Socio):
            raise ValueError("Debe seleccionar el socio de la cuota.")
        periodo = _texto(periodo, "el período", True)
        monto = _no_negativo(float(monto), "El monto")
        recargo = _no_negativo(float(recargo), "El recargo")
        fechaEmision = _fecha(fechaEmision, "la fecha de emisión")
        vencimiento = _fecha(vencimiento, "la fecha de vencimiento")
        if vencimiento < fechaEmision:
            raise ValueError("El vencimiento no puede ser anterior a la emisión.")
        fechaPago = _fecha(fechaPago, "la fecha de pago", False)
        if pagada and fechaPago is None:
            raise ValueError("Una cuota pagada necesita fecha de pago.")
        self._id = self._reservar_id(id)
        self._periodo = periodo
        self._monto = monto
        self._recargo = recargo
        self._fechaEmision = fechaEmision
        self._vencimiento = vencimiento
        self._fechaPago = fechaPago
        self._medioPago = _texto(medioPago, "el medio de pago")
        self._nroComprobante = _texto(nroComprobante, "el comprobante")
        self._pagada = bool(pagada)
        self._socio = socio
        # enlaza la cuota con su socio en ambos sentidos.
        socio._cuotas.append(self)

    @property
    def socio(self):
        # devuelve el socio al que pertenece la cuota.
        return self._socio

    # estos dos métodos aparecen en la clase cuota del diagrama 1
    def agregarCuota(self, cuota):
        # deja la cuota indicada asociada al mismo socio de esta cuota.
        if cuota is self or cuota in self._socio._cuotas:
            return
        cuota._socio._cuotas.remove(cuota)
        cuota._socio = self._socio
        self._socio._cuotas.append(cuota)

    def calcularDeuda(self):
        # calcula lo que falta pagar de esta cuota (monto + recargo si está vencida).
        if self._pagada:
            return 0.0
        return self._monto + self.calcularRecargo()

    def registrarPago(self, fecha, medio):
        # marca la cuota como pagada guardando la fecha y el medio de pago.
        if self._pagada:
            raise ValueError("La cuota ya está pagada.")
        self._fechaPago = _fecha(fecha, "la fecha de pago")
        self._medioPago = _texto(medio, "el medio de pago", True)
        self._pagada = True

    def estaVencida(self):
        # indica si la cuota no está pagada y ya superó su fecha de vencimiento.
        return (not self._pagada) and date.today() > self._vencimiento

    # calcula el atraso hasta el pago o hasta la fecha actual.
    def diasAtraso(self):
        # calcula los días de atraso respecto a la fecha de vencimiento.
        if self._pagada and self._fechaPago:
            return max(0, (self._fechaPago - self._vencimiento).days)
        if self.estaVencida():
            return (date.today() - self._vencimiento).days
        return 0

    def calcularRecargo(self):
        # devuelve el recargo aplicable; solo se cobra si la cuota está vencida.
        return self._recargo if self.estaVencida() else 0.0


@con_getters("id", "nombre", "periodo", "fechaEleccion", "lugarEleccion", "fechaInicio",
             "fechaTermino", "vigente", "observaciones", "fechaCreacion")
class Directiva(Entidad):
    # representa una directiva de la organización y sus cargos asignados.

    def __init__(self, id, nombre, periodo, fechaEleccion, lugarEleccion, fechaInicio,
                 fechaTermino, vigente, observaciones, fechaCreacion):
        # inicializa una directiva comprobando la coherencia entre fecha de inicio y término.
        nombre = _texto(nombre, "el nombre de la directiva", True)
        fechaInicio = _fecha(fechaInicio, "la fecha de inicio")
        fechaTermino = _fecha(fechaTermino, "la fecha de término")
        if fechaTermino < fechaInicio:
            raise ValueError("La fecha de término no puede ser anterior a la de inicio.")
        self._id = self._reservar_id(id)
        self._nombre = nombre
        self._periodo = _texto(periodo, "el período")
        self._fechaEleccion = _fecha(fechaEleccion, "la fecha de elección")
        self._lugarEleccion = _texto(lugarEleccion, "el lugar de elección")
        self._fechaInicio = fechaInicio
        self._fechaTermino = fechaTermino
        self._vigente = bool(vigente)
        self._observaciones = _texto(observaciones, "las observaciones")
        self._fechaCreacion = _fecha(fechaCreacion, "la fecha de creación")
        self._cargos = []          # composición: directiva 1 - 0..* cargoasignado

    @property
    def cargos(self):
        # devuelve una tupla de solo lectura con los cargos asignados a la directiva.
        return tuple(self._cargos)

    def sustitutoDe(self, cargo):
        # devuelve el socio que reemplaza al titular del cargo indicado si está vigente.
        reemplazo = REEMPLAZOS.get(cargo)
        for ca in self._cargos:
            if reemplazo is not None and ca.cargo == reemplazo and ca.estaVigente():
                return ca.socio
        return None

    # busca el cargo vigente de un socio dentro de esta directiva.
    def cargoDe(self, socio):
        # devuelve el cargo vigente que ocupa un socio en esta directiva, o none.
        for ca in self._cargos:
            if ca.socio is socio and ca.estaVigente():
                return ca.cargo
        return None

    def convocarReunion(self, fecha):
        # crea una nueva reunión ordinaria convocada para la fecha indicada.
        return Reunion(id=None, fecha=fecha, horaInicio=None, horaTermino=None, lugar="",
                       tipo="ORDINARIA", tabla="", quorumMinimo=0,
                       quorumAlcanzado=False, realizada=False)


@con_getters("id", "cargo", "esSustituto", "reemplazaA", "desde", "hasta", "vigente",
             "motivoAsignacion", "motivoRelevo", "observaciones")
class CargoAsignado(Entidad):
    # vincula un cargo de una directiva con el socio que lo ocupa.

    def __init__(self, id, cargo, esSustituto, reemplazaA, desde, hasta, vigente,
                 motivoAsignacion, motivoRelevo, observaciones, directiva, socio):
        # crea una asignación de cargo validando que el socio esté activo y sin duplicados.
        if not isinstance(directiva, Directiva):
            raise ValueError("Debe seleccionar la directiva.")
        if not isinstance(socio, Socio):
            raise ValueError("Debe seleccionar el socio que ocupa el cargo.")
        if not isinstance(cargo, Cargo):
            raise ValueError("El cargo no es válido.")
        if reemplazaA is not None and not isinstance(reemplazaA, Cargo):
            raise ValueError("El cargo reemplazado no es válido.")
        desde = _fecha(desde, "la fecha de inicio del cargo")
        hasta = _fecha(hasta, "la fecha de término del cargo", False)
        if hasta is not None and hasta < desde:
            raise ValueError("La fecha 'hasta' no puede ser anterior a 'desde'.")
        motivoRelevo = _texto(motivoRelevo, "el motivo del relevo")
        # un cargo vigente exige un socio habilitado y evita asignaciones duplicadas.
        if vigente:
            if not socio.estaHabilitado():
                raise ValueError("Solo un socio ACTIVO puede ocupar un cargo.")
            if any(c.socio is socio and c.estaVigente() for c in directiva.cargos):
                raise ValueError("Ese socio ya ocupa otro cargo vigente en esta directiva "
                                 "(un socio solo puede tener un cargo).")
            if cargo != Cargo.DIRECTOR and any(
                    c.cargo == cargo and c.estaVigente() for c in directiva.cargos):
                raise ValueError(f"El cargo {cargo.value} ya está ocupado en esta directiva.")
        elif not motivoRelevo:
            raise ValueError("Un cargo que no está vigente necesita el motivo del relevo.")
        self._id = self._reservar_id(id)
        self._cargo = cargo
        self._esSustituto = bool(esSustituto)
        self._reemplazaA = reemplazaA
        self._desde = desde
        self._hasta = hasta
        self._vigente = bool(vigente)
        self._motivoAsignacion = _texto(motivoAsignacion, "el motivo de asignación")
        self._motivoRelevo = motivoRelevo
        self._observaciones = _texto(observaciones, "las observaciones")
        self._directiva = directiva
        self._socio = socio
        # la directiva conserva la referencia a este cargo asignado.
        directiva._cargos.append(self)

    @property
    def directiva(self):
        # devuelve la directiva a la que pertenece este cargo asignado.
        return self._directiva

    @property
    def socio(self):
        # devuelve el socio que ocupa o ocupó el cargo.
        return self._socio

    # asignarcargo y relegarcargo aparecen en esta clase en el diagrama 1
    def asignarCargo(self, socio, cargo):
        # asigna este registro al socio con el cargo indicado validando disponibilidad.
        if not isinstance(socio, Socio) or not isinstance(cargo, Cargo):
            raise ValueError("Socio o cargo no válidos.")
        if not socio.estaHabilitado():
            raise ValueError("Solo un socio ACTIVO puede ocupar un cargo.")
        if any(c is not self and c.socio is socio and c.estaVigente()
               for c in self._directiva.cargos):
            raise ValueError("Ese socio ya ocupa otro cargo vigente en esta directiva "
                             "(un socio solo puede tener un cargo).")
        # la misma restricción de unicidad que se aplica al crear un cargo.
        if cargo != Cargo.DIRECTOR and any(
                c is not self and c.cargo == cargo and c.estaVigente()
                for c in self._directiva.cargos):
            raise ValueError(f"El cargo {cargo.value} ya está ocupado en esta directiva.")
        # reactiva la asignación tras comprobar que el nuevo cargo está disponible.
        self._socio, self._cargo = socio, cargo
        self._vigente, self._hasta, self._motivoRelevo = True, None, ""

    def relegarCargo(self, socio, cargo, motivo):
        # releva el cargo verificando que coincida con el socio y cargo actuales.
        if self._socio is not socio or self._cargo != cargo:
            raise ValueError("Este registro no corresponde a ese socio y cargo.")
        self.relegar(motivo, date.today())

    def relegar(self, motivo, fecha):
        # finaliza la vigencia del cargo registrando la fecha y el motivo del relevo.
        motivo = _texto(motivo, "el motivo del relevo", True)
        if not self.estaVigente():
            raise ValueError("El cargo ya no está vigente.")
        self._vigente = False
        self._hasta = _fecha(fecha, "la fecha del relevo")
        self._motivoRelevo = motivo

    # considera tanto el estado como la fecha de término del cargo.
    def estaVigente(self):
        # indica si el cargo sigue vigente considerando su estado y fecha de término.
        return self._vigente and (self._hasta is None or self._hasta >= date.today())


# ======================================================================
# diagrama 2: reunión, asistencia, acta, acuerdo, proyecto y participacion
# ======================================================================
@con_getters("id", "fecha", "horaInicio", "horaTermino", "lugar", "tipo", "tabla",
             "quorumMinimo", "realizada")
class Reunion(Entidad):
    # reunión de la junta de vecinos (en el código se escribe sin tilde).

    def __init__(self, id, fecha, horaInicio, horaTermino, lugar, tipo, tabla,
                 quorumMinimo, quorumAlcanzado, realizada):
        # inicializa una reunión validando sus horarios y el quórum mínimo.
        fecha = _fecha(fecha, "la fecha de la reunión")
        horaInicio = _hora(horaInicio, "La hora de inicio")
        horaTermino = _hora(horaTermino, "La hora de término")
        if horaInicio and horaTermino and horaTermino <= horaInicio:
            raise ValueError("La hora de término debe ser posterior a la de inicio.")
        quorumMinimo = int(quorumMinimo)
        _no_negativo(quorumMinimo, "El quórum mínimo")
        self._id = self._reservar_id(id)
        self._fecha = fecha
        self._horaInicio = horaInicio
        self._horaTermino = horaTermino
        self._lugar = _texto(lugar, "el lugar")
        self._tipo = _texto(tipo, "el tipo de reunión")
        self._tabla = _texto(tabla, "la tabla")
        self._quorumMinimo = quorumMinimo
        self._quorumAlcanzado = False   # no se marca a mano: lo calcula hayquorum()
        self._realizada = bool(realizada)
        self._asistencias = []     # composición: reunión 1 - 0..* asistencia
        self._acta = None          # composición: reunión 1 - 0..1 acta

    @property
    def asistencias(self):
        # devuelve una tupla de solo lectura con las asistencias de la reunión.
        # la tupla evita modificar directamente la colección desde el exterior.
        return tuple(self._asistencias)

    @property
    def acta(self):
        # devuelve el acta generada para la reunión, o none si aún no existe.
        return self._acta

    @property
    def quorumAlcanzado(self):
        # consulta dinámicamente si la reunión alcanza el quórum mínimo.
        # se consulta el estado actual, no un valor fijado al crear la reunión.
        return self.hayQuorum()

    # crea una asistencia vinculada a esta reunión.
    def registrarAsistencia(self, socio, hora):
        # registra como presente al socio indicado en esta reunión.
        return Asistencia(id=None, presente=True, horaLlegada=hora, horaSalida=None,
                          justificada=False, justificacion="",
                          conDerechoAVoto=socio.estaHabilitado(), representadoPor="",
                          observaciones="", fechaRegistro=date.today(),
                          reunion=self, socio=socio)

    def hayQuorum(self):
        # calcula si los asistentes que cuentan para quórum alcanzan el mínimo requerido.
        # solo se cuentan las asistencias que cumplen las reglas del quórum.
        presentes = sum(1 for a in self._asistencias if a.cuentaParaQuorum())
        # sin ningún asistente que cuente nunca hay quórum, aunque el mínimo sea 0
        self._quorumAlcanzado = presentes >= max(self._quorumMinimo, 1)
        return self._quorumAlcanzado

    # crea un acta con los datos básicos de la reunión y sus presentes.
    def generarActa(self):
        # genera un acta asociada a esta reunión con el total de socios presentes.
        presentes = sum(1 for a in self._asistencias if a.presente)
        return Acta(id=None, numero=Acta.siguiente_id(), fecha=self._fecha, resumen="",
                    totalAsistentes=presentes, redactadaPor="", aprobada=False,
                    fechaAprobacion=None, observaciones="", fechaCreacion=date.today(),
                    reunion=self)


@con_getters("id", "presente", "horaLlegada", "horaSalida", "justificada", "justificacion",
             "conDerechoAVoto", "representadoPor", "observaciones", "fechaRegistro")
class Asistencia(Entidad):
    # registro de asistencia o inasistencia de un socio a una reunión.

    def __init__(self, id, presente, horaLlegada, horaSalida, justificada, justificacion,
                 conDerechoAVoto, representadoPor, observaciones, fechaRegistro,
                 reunion, socio):
        # crea una asistencia evitando duplicados por socio en la misma reunión.
        if not isinstance(reunion, Reunion):
            raise ValueError("Debe seleccionar la reunión.")
        if not isinstance(socio, Socio):
            raise ValueError("Debe seleccionar el socio.")
        # un socio solo puede tener una asistencia por reunión.
        if any(a.socio is socio for a in reunion.asistencias):
            raise ValueError("Ese socio ya tiene asistencia registrada en esta reunión.")
        horaLlegada = _hora(horaLlegada, "La hora de llegada")
        horaSalida = _hora(horaSalida, "La hora de salida")
        if horaLlegada and horaSalida and horaSalida < horaLlegada:
            raise ValueError("La hora de salida no puede ser anterior a la de llegada.")
        justificacion = _texto(justificacion, "la justificación")
        if presente and justificada:
            raise ValueError("Un socio presente no puede tener inasistencia justificada.")
        if justificada and not justificacion:
            raise ValueError("Una inasistencia justificada necesita la justificación.")
        self._id = self._reservar_id(id)
        self._presente = bool(presente)
        self._horaLlegada = horaLlegada
        self._horaSalida = horaSalida
        self._justificada = bool(justificada)
        self._justificacion = justificacion
        self._conDerechoAVoto = bool(conDerechoAVoto)
        self._representadoPor = _texto(representadoPor, "el representante")
        self._observaciones = _texto(observaciones, "las observaciones")
        self._fechaRegistro = _fecha(fechaRegistro, "la fecha de registro")
        self._reunion = reunion
        self._socio = socio
        # la reunión conserva el registro para calcular su quórum.
        reunion._asistencias.append(self)

    @property
    def reunion(self):
        # devuelve la reunión a la que pertenece este registro de asistencia.
        return self._reunion

    @property
    def socio(self):
        # devuelve el socio asociado a este registro de asistencia.
        return self._socio

    def marcarPresente(self, hora):
        # marca al socio como presente registrando su hora de llegada y limpiando justificaciones.
        self._presente = True
        self._horaLlegada = _hora(hora, "La hora de llegada")
        self._justificada, self._justificacion = False, ""

    def justificar(self, motivo):
        # justifica la inasistencia de un socio ausente con el motivo indicado.
        motivo = _texto(motivo, "la justificación", True)
        if self._presente:
            raise ValueError("Un socio presente no puede justificar su inasistencia.")
        self._justificada, self._justificacion = True, motivo

    def cuentaParaQuorum(self):
        # cuenta solo si está presente, con derecho a voto y su socio está activo.
        return self._presente and self._conDerechoAVoto and self._socio.estaHabilitado()


@con_getters("id", "numero", "fecha", "resumen", "totalAsistentes", "redactadaPor",
             "aprobada", "fechaAprobacion", "observaciones", "fechaCreacion")
class Acta(Entidad):
    # documento oficial que resume lo tratado en una reunión y almacena sus acuerdos.

    def __init__(self, id, numero, fecha, resumen, totalAsistentes, redactadaPor, aprobada,
                 fechaAprobacion, observaciones, fechaCreacion, reunion):
        # crea un acta verificando que la reunión no tenga ya una registrada.
        if not isinstance(reunion, Reunion):
            raise ValueError("Debe seleccionar la reunión del acta.")
        # la relación del uml admite como máximo un acta por reunión.
        if reunion.acta is not None:
            raise ValueError("Esa reunión ya tiene un acta (una reunión tiene como máximo una).")
        if int(numero) <= 0:
            raise ValueError("El número de acta debe ser positivo.")
        totalAsistentes = int(totalAsistentes)
        _no_negativo(totalAsistentes, "El total de asistentes")
        fechaAprobacion = _fecha(fechaAprobacion, "la fecha de aprobación", False)
        if aprobada and fechaAprobacion is None:
            raise ValueError("Un acta aprobada necesita fecha de aprobación.")
        self._id = self._reservar_id(id)
        self._numero = int(numero)
        self._fecha = _fecha(fecha, "la fecha del acta")
        self._resumen = _texto(resumen, "el resumen")
        self._totalAsistentes = totalAsistentes
        self._redactadaPor = _texto(redactadaPor, "quién redactó el acta")
        self._aprobada = bool(aprobada)
        self._fechaAprobacion = fechaAprobacion
        self._observaciones = _texto(observaciones, "las observaciones")
        self._fechaCreacion = _fecha(fechaCreacion, "la fecha de creación")
        self._reunion = reunion
        self._acuerdos = []        # composición: acta 1 - 0..* acuerdo
        # completa la asociación entre la reunión y su acta.
        reunion._acta = self

    @property
    def reunion(self):
        # devuelve la reunión asociada a esta acta.
        return self._reunion

    @property
    def acuerdos(self):
        # devuelve una tupla de solo lectura con los acuerdos contenidos en el acta.
        return tuple(self._acuerdos)

    # localiza un acuerdo por su número dentro del acta.
    def _buscar(self, n):
        # busca y devuelve un acuerdo según su número dentro de esta acta.
        for a in self._acuerdos:
            if a.numero == n:
                return a
        raise ValueError(f"El acta no tiene un acuerdo número {n}.")

    # en el diagrama 2 estos tres métodos se llaman ...acta (devuelven/usan acuerdo)
    def agregarActa(self, texto):
        # agrega un nuevo acuerdo al acta si esta aún no ha sido aprobada.
        if self._aprobada:
            raise ValueError("Un acta aprobada no se puede editar.")
        return Acuerdo(id=None, numero=len(self._acuerdos) + 1, texto=texto, responsable="",
                       plazo=None, votosAFavor=0, votosEnContra=0, vigente=True,
                       fechaRetiro=None, motivoRetiro="", acta=self)

    def editarActa(self, n, texto):
        # edita el texto del acuerdo número n perteneciente a esta acta.
        self._buscar(n).editar(texto)

    def retirarActa(self, n, motivo):
        # retira el acuerdo número n indicando el motivo y usando la fecha actual.
        self._buscar(n).retirar(motivo, date.today())

    def aprobar(self, fecha):
        # aprueba el acta registrando su fecha de aprobación.
        if self._aprobada:
            raise ValueError("El acta ya está aprobada.")
        self._aprobada = True
        self._fechaAprobacion = _fecha(fecha, "la fecha de aprobación")

    # construye un resumen textual del acta y sus acuerdos vigentes.
    def leer(self):
        # devuelve un resumen en texto con los datos del acta y sus acuerdos vigentes.
        lineas = [f"ACTA N° {self._numero} - {self._fecha.strftime('%d-%m-%Y')}",
                  f"Asistentes: {self._totalAsistentes}",
                  f"Estado: {'APROBADA' if self._aprobada else 'SIN APROBAR'}",
                  f"Resumen: {self._resumen or '(sin resumen)'}", "Acuerdos vigentes:"]
        vigentes = [a for a in self._acuerdos if a.vigente]
        lineas += [f"  {a.numero}. {a.texto}" for a in vigentes] or ["  (ninguno)"]
        return "\n".join(lineas)


@con_getters("id", "numero", "texto", "responsable", "plazo", "votosAFavor",
             "votosEnContra", "vigente", "fechaRetiro", "motivoRetiro")
class Acuerdo(Entidad):
    # representa un acuerdo votado y registrado dentro de un acta.

    def __init__(self, id, numero, texto, responsable, plazo, votosAFavor, votosEnContra,
                 vigente, fechaRetiro, motivoRetiro, acta):
        # crea un acuerdo verificando que el acta no esté aprobada y el número sea único.
        if not isinstance(acta, Acta):
            raise ValueError("Debe seleccionar el acta del acuerdo.")
        if acta.aprobada:
            raise ValueError("Un acta aprobada no se puede editar.")
        numero = int(numero)
        if numero <= 0:
            raise ValueError("El número de acuerdo debe ser positivo.")
        # el número de acuerdo debe ser único dentro de su acta.
        if any(a.numero == numero for a in acta.acuerdos):
            raise ValueError(f"El acta ya tiene un acuerdo número {numero}.")
        texto = _texto(texto, "el texto del acuerdo", True)
        votosAFavor, votosEnContra = int(votosAFavor), int(votosEnContra)
        _no_negativo(votosAFavor, "Los votos a favor")
        _no_negativo(votosEnContra, "Los votos en contra")
        motivoRetiro = _texto(motivoRetiro, "el motivo de retiro")
        fechaRetiro = _fecha(fechaRetiro, "la fecha de retiro", False)
        if not vigente and (not motivoRetiro or fechaRetiro is None):
            raise ValueError("Un acuerdo retirado necesita fecha y motivo de retiro.")
        self._id = self._reservar_id(id)
        self._numero = numero
        self._texto = texto
        self._responsable = _texto(responsable, "el responsable")
        self._plazo = _fecha(plazo, "el plazo", False)
        self._votosAFavor = votosAFavor
        self._votosEnContra = votosEnContra
        self._vigente = bool(vigente)
        self._fechaRetiro = fechaRetiro
        self._motivoRetiro = motivoRetiro
        self._acta = acta
        # el acta conserva el acuerdo para su consulta y gestión.
        acta._acuerdos.append(self)

    @property
    def acta(self):
        # devuelve el acta a la que pertenece este acuerdo.
        return self._acta

    # solo se editan acuerdos vigentes de actas no aprobadas.
    def editar(self, texto):
        # modifica el texto del acuerdo si sigue vigente y su acta no está aprobada.
        if self._acta.aprobada:
            raise ValueError("Un acta aprobada no se puede editar.")
        if not self._vigente:
            raise ValueError("No se puede editar un acuerdo retirado.")
        self._texto = _texto(texto, "el texto del acuerdo", True)

    def retirar(self, motivo, fecha):
        # retira el acuerdo registrando el motivo y la fecha de retiro.
        if self._acta.aprobada:
            raise ValueError("Un acta aprobada no se puede editar.")
        if not self._vigente:
            raise ValueError("El acuerdo ya está retirado.")
        self._motivoRetiro = _texto(motivo, "el motivo de retiro", True)
        self._fechaRetiro = _fecha(fecha, "la fecha de retiro")
        self._vigente = False


@con_getters("id", "nombre", "descripcion", "objetivo", "presupuesto", "fechaInicio",
             "fechaTerminoEstimada", "estado", "fechaCancelacion", "motivoCancelacion")
class Proyecto(Entidad):
    # representa un proyecto comunitario y las participaciones de sus integrantes.

    def __init__(self, id, nombre, descripcion, objetivo, presupuesto, fechaInicio,
                 fechaTerminoEstimada, estado, fechaCancelacion, motivoCancelacion):
        # inicializa un proyecto validando presupuesto, fechas y estado.
        nombre = _texto(nombre, "el nombre del proyecto", True)
        presupuesto = _no_negativo(float(presupuesto), "El presupuesto")
        fechaInicio = _fecha(fechaInicio, "la fecha de inicio")
        fechaTerminoEstimada = _fecha(fechaTerminoEstimada, "la fecha de término estimada")
        if fechaTerminoEstimada < fechaInicio:
            raise ValueError("El término estimado no puede ser anterior al inicio.")
        if not isinstance(estado, EstadoProyecto):
            raise ValueError("El estado del proyecto no es válido.")
        motivoCancelacion = _texto(motivoCancelacion, "el motivo de cancelación")
        fechaCancelacion = _fecha(fechaCancelacion, "la fecha de cancelación", False)
        if estado == EstadoProyecto.CANCELADO and (not motivoCancelacion or fechaCancelacion is None):
            raise ValueError("Un proyecto CANCELADO necesita fecha y motivo de cancelación.")
        self._id = self._reservar_id(id)
        self._nombre = nombre
        self._descripcion = _texto(descripcion, "la descripción")
        self._objetivo = _texto(objetivo, "el objetivo")
        self._presupuesto = presupuesto
        self._fechaInicio = fechaInicio
        self._fechaTerminoEstimada = fechaTerminoEstimada
        self._estado = estado
        self._fechaCancelacion = fechaCancelacion
        self._motivoCancelacion = motivoCancelacion
        self._participaciones = []  # composición: proyecto 1 - 0..* participacion

    @property
    def participaciones(self):
        # devuelve una tupla de solo lectura con las participaciones del proyecto.
        return tuple(self._participaciones)

    # obtiene los encargados activos para comprobar que el proyecto no quede sin ellos.
    def _encargados_vigentes(self):
        # retorna la lista de participaciones vigentes con rol de encargado.
        return [p for p in self._participaciones
                if p.vigente and p.rol == RolProyecto.ENCARGADO]

    def cambiarRol(self, socio, rol):
        # cambia el rol de un socio que tenga participación vigente en el proyecto.
        for p in self._participaciones:
            if p.vigente and p.socio is socio:
                p.cambiarRol(rol)
                return
        raise ValueError("Ese socio no participa actualmente en el proyecto.")

    def cambiarEstado(self, estado):
        # actualiza el estado del proyecto si no está cancelado.
        if self._estado == EstadoProyecto.CANCELADO:
            raise ValueError("Un proyecto CANCELADO no se modifica.")
        if not isinstance(estado, EstadoProyecto):
            raise ValueError("El estado del proyecto no es válido.")
        if estado == EstadoProyecto.CANCELADO:
            raise ValueError("Para cancelar un proyecto use cancelar(motivo).")
        self._estado = estado

    def cancelar(self, motivo):
        # cancela el proyecto y cierra todas sus participaciones vigentes conservando el historial.
        motivo = _texto(motivo, "el motivo de cancelación", True)
        if self._estado == EstadoProyecto.CANCELADO:
            raise ValueError("El proyecto ya está CANCELADO.")
        if self._estado == EstadoProyecto.FINALIZADO:
            raise ValueError("No se puede cancelar un proyecto FINALIZADO.")
        hoy = date.today()
        for p in self._participaciones:          # cierra las participaciones vigentes
            if p.vigente:
                p._cerrar(hoy, "RETIRADO", "", validar=False)
        self._estado = EstadoProyecto.CANCELADO
        self._fechaCancelacion = hoy
        self._motivoCancelacion = motivo


@con_getters("id", "rol", "desde", "hasta", "vigente", "tipoSalida", "motivoRelevo",
             "funciones", "horasSemanales", "observaciones")
class Participacion(Entidad):
    # vincula un socio con un proyecto indicando su rol, dedicación y estado de permanencia.

    def __init__(self, id, rol, desde, hasta, vigente, tipoSalida, motivoRelevo, funciones,
                 horasSemanales, observaciones, proyecto, socio):
        # crea una participación validando que el proyecto no esté cancelado y el socio esté activo.
        if not isinstance(proyecto, Proyecto):
            raise ValueError("Debe seleccionar el proyecto.")
        if not isinstance(socio, Socio):
            raise ValueError("Debe seleccionar el socio.")
        if not isinstance(rol, RolProyecto):
            raise ValueError("El rol no es válido.")
        if proyecto.estado == EstadoProyecto.CANCELADO:
            raise ValueError("Un proyecto CANCELADO no se modifica.")
        desde = _fecha(desde, "la fecha de inicio de la participación")
        hasta = _fecha(hasta, "la fecha de término", False)
        if hasta is not None and hasta < desde:
            raise ValueError("La fecha 'hasta' no puede ser anterior a 'desde'.")
        horasSemanales = int(horasSemanales)
        _no_negativo(horasSemanales, "Las horas semanales")
        # las participaciones vigentes requieren un socio habilitado y sin duplicados.
        if vigente:
            Participacion._validar_ingreso(proyecto, socio)
        self._id = self._reservar_id(id)
        self._rol = rol
        self._desde = desde
        self._hasta = hasta
        self._vigente = bool(vigente)
        self._tipoSalida = _texto(tipoSalida, "el tipo de salida")
        self._motivoRelevo = _texto(motivoRelevo, "el motivo del relevo")
        self._funciones = _texto(funciones, "las funciones")
        self._horasSemanales = horasSemanales
        self._observaciones = _texto(observaciones, "las observaciones")
        self._proyecto = proyecto
        self._socio = socio
        # vincula la participación con el proyecto que la contiene.
        proyecto._participaciones.append(self)

    @staticmethod
    def _validar_ingreso(proyecto, socio):
        # verifica que el socio esté activo y no tenga otra participación vigente en el proyecto.
        if not socio.estaHabilitado():
            raise ValueError("Solo un socio ACTIVO puede participar en un proyecto.")
        if any(p.vigente and p.socio is socio for p in proyecto.participaciones):
            raise ValueError("Ese socio ya participa en el proyecto.")

    @property
    def proyecto(self):
        # devuelve el proyecto al que pertenece esta participación.
        return self._proyecto

    @property
    def socio(self):
        # devuelve el socio asociado a esta participación.
        return self._socio

    # agregarintegrante, relegarintegrante y retirarintegrante aparecen en esta clase en el diagrama 2
    def agregarIntegrante(self, socio, rol):
        # asigna el socio con el rol indicado a esta participación.
        if not isinstance(rol, RolProyecto):
            raise ValueError("El rol no es válido.")
        Participacion._validar_ingreso(self._proyecto, socio)
        self._socio, self._rol = socio, rol
        self._vigente, self._hasta, self._tipoSalida, self._motivoRelevo = True, None, "", ""

    def relegarIntegrante(self, socio, motivo):
        # relega al socio verificando que coincida con esta participación.
        if self._socio is not socio:
            raise ValueError("Esta participación no corresponde a ese socio.")
        self.relegar(motivo, date.today())

    def retirarIntegrante(self, socio):
        # retira voluntariamente al socio verificando que coincida con esta participación.
        if self._socio is not socio:
            raise ValueError("Esta participación no corresponde a ese socio.")
        self.retirar(date.today())

    def relegar(self, motivo, fecha):
        # salida decidida por la directiva (exige motivo).
        self._cerrar(fecha, "RELEGADO", _texto(motivo, "el motivo del relevo", True))

    def retirar(self, fecha):
        # salida voluntaria (sin sanción).
        self._cerrar(fecha, "RETIRADO", "")

    def cambiarRol(self, rol):
        # cambia el rol del integrante impidiendo que el proyecto quede sin encargados.
        if not isinstance(rol, RolProyecto):
            raise ValueError("El rol no es válido.")
        if not self._vigente:
            raise ValueError("La participación ya no está vigente.")
        if (self._rol == RolProyecto.ENCARGADO and rol != RolProyecto.ENCARGADO
                and len(self._proyecto._encargados_vigentes()) == 1):
            raise ValueError("El proyecto no puede quedar sin encargados.")
        self._rol = rol

    # centraliza el cierre de participaciones sin eliminar su historial.
    def _cerrar(self, fecha, tipo, motivo, validar=True):
        # cierra la participación registrando fecha, tipo de salida y motivo.
        if not self._vigente:
            raise ValueError("La participación ya no está vigente.")
        if self._proyecto.estado == EstadoProyecto.CANCELADO and validar:
            raise ValueError("Un proyecto CANCELADO no se modifica.")
        if (validar and self._rol == RolProyecto.ENCARGADO
                and len(self._proyecto._encargados_vigentes()) == 1):
            raise ValueError("El proyecto no puede quedar sin encargados.")
        self._vigente = False
        self._hasta = _fecha(fecha, "la fecha de término")
        self._tipoSalida = tipo
        self._motivoRelevo = motivo