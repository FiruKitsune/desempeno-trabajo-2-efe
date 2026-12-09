"""Red de colas CIW de la Estación Alameda (PLAN.md, sección 3).

Nodos (CIW los numera desde 1):
    1  Boletería Rancagua            s = 2 (base)        Triangular(0,5; 1; 4) min
    2  Torniquetes Rancagua          s = 10              Triangular de segundos (según medio de pago)
    3  Andén Rancagua → subir        puertas del tren, solo mientras cada tren tiene sus puertas abiertas
    4  Torniquetes Nos               s = 6               Triangular(1; 2; 5) s
    5  Andén Nos → subir             puertas del tren, 2 min antes de cada salida (cada 6 min)

Clases de pasajero:
    Recarga     Rancagua que recarga en boletería:      1 → 2 → 3
    TarjetaEFE  Rancagua con tarjeta propia cargada:    2 → 3
    Bancaria    Rancagua que paga con tarjeta bancaria: 2 → 3  (validación más lenta)
    Nos         Tren Nos (bip! / pase escolar):         4 → 5

Los andenes usan un ciw.Schedule construido en cada réplica a partir de las ventanas de puertas
de cada tren. CIW repite un Schedule de forma cíclica al llegar a su última fecha; para evitarlo,
el último turno (0 servidores) termina en FECHA_LEJANA, muy después del fin de la simulación.
"""
import ciw
import numpy as np

import parametros as P

CLASES = ["Recarga", "TarjetaEFE", "Bancaria", "Nos"]
NODOS = ["Boletería R", "Torniquetes R", "Andén R", "Torniquetes N", "Andén N"]
FECHA_LEJANA = 1e6   # fin del último turno de los andenes: así el Schedule nunca vuelve a empezar


# ---------------------------------------------------------------------------
# Itinerarios y ventanas de puertas
# ---------------------------------------------------------------------------
def itinerario_rancagua(salidas, semilla, dobles=(), puertas=P.PUERTAS_RANCAGUA):
    """Genera, para una réplica, la ventana de puertas abiertas de cada tren a Rancagua.

    Por tren k (en orden de salida):
      1. El tren queda en el andén D_k ~ Triangular(2; 15; 25) min antes de salir [O]
         (sale de cocheras o llega desde Rancagua; los atrasos son frecuentes).
      2. Hay solo VIAS_RANCAGUA vías: el tren k no puede entrar al andén antes de que salga
         el tren k − vías (el que ocupaba su vía).
      3. Primero baja la gente y se ventila el tren: Uniforme(2; 4) min [O]. Recién ahí se puede subir.
      4. Si llegó tan atrasado que la ventana quedaría vacía, abre igual VENTANA_MINIMA antes de salir [S].

    Con 2 vías puede haber dos trenes abiertos a la vez; el pasajero sube al que sale primero
    (esa regla se aplica en schedule_andenes y al asignar pasajeros a trenes en simulacion.py).

    Cada tren sortea sus tiempos con un generador propio, identificado por la semilla de la réplica
    y su hora de salida. Así, si un escenario agrega una salida (19:20), los demás trenes conservan
    sus mismos sorteos y la comparación entre escenarios no se contamina con ruido.

    `dobles`: salidas que corren con unidad doble (2 × 717 pax y el doble de puertas), escenario E6.
    `puertas`: puertas por unidad hacia el andén (supuesto [S]; se mueve en sensibilidad.py).
    """
    dobles = {round(d, 6) for d in dobles}
    trenes = []
    salidas = sorted(salidas)
    for k, salida in enumerate(salidas):
        rng = np.random.default_rng([semilla, 2026, int(round(salida * 60))])
        en_anden = salida - rng.triangular(*P.TREN_EN_ANDEN)
        if k >= P.VIAS_RANCAGUA:
            en_anden = max(en_anden, salidas[k - P.VIAS_RANCAGUA])
        abre = en_anden + rng.uniform(*P.DESCENSO_VENTILACION)
        abre = min(abre, salida - P.VENTANA_MINIMA)
        unidades = 2 if round(salida, 6) in dobles else 1
        trenes.append({"salida": salida, "en_anden": en_anden, "abre": abre,
                       "capacidad": unidades * P.CAPACIDAD_RANCAGUA,
                       "puertas": unidades * puertas})
    return trenes


def itinerario_nos(fin=P.FIN_SIMULACION):
    """Trenes Nos cada HEADWAY_NOS min; puertas abiertas PUERTAS_ABIERTAS_NOS min antes de salir.

    Es regular (sin aleatoriedad), pero se construye igual que el de Rancagua, como lista de
    trenes, para que el Schedule no sea cíclico y la asignación pasajero → tren funcione igual.
    """
    trenes = []
    salida = P.PRIMERA_SALIDA_NOS
    while salida <= fin:
        trenes.append({"salida": salida, "en_anden": salida - P.PUERTAS_ABIERTAS_NOS,
                       "abre": salida - P.PUERTAS_ABIERTAS_NOS, "capacidad": P.CAPACIDAD_NOS})
        salida += P.HEADWAY_NOS
    return trenes


def schedule_andenes(trenes, puertas):
    """Convierte las ventanas de los trenes en un ciw.Schedule de 'puertas disponibles'.

    Los pasajeros del andén suben al PRÓXIMO tren en salir (regla observada: si hay dos trenes
    abiertos, se sube al que sale primero; y nadie toma uno que sale después si viene otro antes).
    Por eso, en cada tramo de tiempo, servidores = puertas si el próximo tren en salir ya tiene las
    puertas abiertas, y 0 si todavía no abre (aunque haya otro tren abierto en la segunda vía).

    CIW interpreta numbers_of_servers[i] como los servidores vigentes hasta shift_end_dates[i]
    (desde el fin del turno anterior, o desde t = 0 en el primero). Tramos consecutivos con la
    misma cantidad se fusionan, porque las fechas de fin deben ser estrictamente crecientes.
    Si un tren trae su propia cantidad de puertas (unidad doble), se usa esa.
    """
    cortes = sorted({0.0} | {max(0.0, t["abre"]) for t in trenes} | {t["salida"] for t in trenes})
    numeros, fines = [], []
    for inicio, fin in zip(cortes, cortes[1:] + [FECHA_LEJANA]):
        proximos = [t for t in trenes if t["salida"] > inicio]
        proximo = min(proximos, key=lambda t: t["salida"]) if proximos else None
        abierto = proximo is not None and proximo["abre"] <= inicio
        servidores = proximo.get("puertas", puertas) if abierto else 0
        if numeros and numeros[-1] == servidores:
            fines[-1] = fin          # mismo número de servidores: se alarga el turno anterior
        else:
            numeros.append(servidores)
            fines.append(fin)
    return ciw.Schedule(numbers_of_servers=numeros, shift_end_dates=fines)


# ---------------------------------------------------------------------------
# Red CIW
# ---------------------------------------------------------------------------
class PoissonIntervalsCopiable(ciw.dists.PoissonIntervals):
    """PoissonIntervals de CIW, idéntico en el muestreo, pero copiable en Python ≥ 3.14.

    CIW 3.2.7 guarda la secuencia de tiempos entre llegadas en un itertools.cycle, y ciw.Simulation
    hace copy.deepcopy de las distribuciones de llegada. Desde Python 3.14 los objetos de itertools
    ya no se pueden copiar ("cannot pickle 'itertools.cycle' object"). Aquí se reemplaza el cycle por
    un índice: la secuencia sorteada y su orden son exactamente los mismos.
    """

    def __init__(self, rates, endpoints, max_sample_date):
        super().__init__(rates, endpoints, max_sample_date)
        del self.generator       # el itertools.cycle que impide la copia
        self._indice = 0

    def sample(self, t=None, ind=None):
        valor = self.sequence[self._indice % len(self.sequence)]
        self._indice += 1
        return valor


def _llegadas(tasas):
    """Llegadas Poisson no homogéneas por bloques de 30 min (None si la tasa es cero en todo el horizonte).

    Ojo: PoissonIntervals sortea todas las fechas de llegada al construirse. Por eso la red se
    construye DESPUÉS de ciw.seed(), en cada réplica.
    """
    if sum(tasas) <= 0:
        return None
    return PoissonIntervalsCopiable(rates=list(tasas), endpoints=list(P.BLOQUES_FIN),
                                    max_sample_date=P.FIN_LLEGADAS)


def construir_red(config, trenes_rancagua, trenes_nos):
    """Arma la red CIW de una réplica a partir de la configuración del escenario y de los itinerarios."""
    m = config["multiplicador_demanda"]
    f = config["fraccion_boleteria"]
    g = config["fraccion_bancaria"]
    lam_r = [m * x for x in config["lambda_rancagua"]]
    lam_n = [m * x for x in config["lambda_nos"]] if config["incluir_nos"] else [0.0] * len(P.BLOQUES_FIN)

    # Llegadas: cada clase entra por su primer nodo; en los demás nodos no hay llegadas externas.
    llegadas = {
        "Recarga":    [_llegadas([f * x for x in lam_r]), None, None, None, None],
        "TarjetaEFE": [None, _llegadas([(1 - f - g) * x for x in lam_r]), None, None, None],
        "Bancaria":   [None, _llegadas([g * x for x in lam_r]), None, None, None],
        "Nos":        [None, None, None, _llegadas(lam_n), None],
    }

    # Servicio: CIW pide una distribución por clase y nodo, aunque la clase no pase por ese nodo.
    # factor_validacion (sensibilidad.py) escala los tres tiempos de validación en torniquete; con 1,0
    # se usan los valores de parametros.py tal cual.
    factor = config.get("factor_validacion", 1.0)

    def escalar(triangular):
        return triangular if factor == 1.0 else tuple(factor * x for x in triangular)

    validacion_efe = escalar(P.VALIDACION_TARJETA_EFE)
    boleteria = ciw.dists.Triangular(*P.SERVICIO_BOLETERIA)
    subir = ciw.dists.Uniform(*P.SUBIDA_POR_PUERTA)
    bip = ciw.dists.Triangular(*escalar(P.VALIDACION_BIP))

    def servicio(validacion_rancagua):
        return [boleteria, ciw.dists.Triangular(*validacion_rancagua), subir, bip, subir]

    servicios = {
        "Recarga": servicio(validacion_efe),               # recargó su tarjeta: valida como tarjeta EFE
        "TarjetaEFE": servicio(validacion_efe),
        "Bancaria": servicio(escalar(P.VALIDACION_BANCARIA)),
        "Nos": servicio(validacion_efe),                   # no pasa por el nodo 2: valor de relleno
    }

    # Ruteo (matrices de float, no enteros): fila = nodo de origen, columna = nodo de destino.
    ruta_rancagua = [[0.0, 1.0, 0.0, 0.0, 0.0],   # boletería → torniquetes R
                     [0.0, 0.0, 1.0, 0.0, 0.0],   # torniquetes R → andén R
                     [0.0, 0.0, 0.0, 0.0, 0.0],   # andén R → sube al tren (sale de la red)
                     [0.0, 0.0, 0.0, 0.0, 0.0],
                     [0.0, 0.0, 0.0, 0.0, 0.0]]
    ruta_nos = [[0.0] * 5 for _ in range(5)]
    ruta_nos[3][4] = 1.0                           # torniquetes N → andén N
    ruteo = {"Recarga": ruta_rancagua, "TarjetaEFE": ruta_rancagua,
             "Bancaria": ruta_rancagua, "Nos": ruta_nos}

    servidores = [
        config["servidores_boleteria"],
        config["torniquetes_rancagua"],
        schedule_andenes(trenes_rancagua, config.get("puertas_rancagua", P.PUERTAS_RANCAGUA)),
        config["torniquetes_nos"],
        schedule_andenes(trenes_nos, P.PUERTAS_NOS),
    ]

    return ciw.create_network(arrival_distributions=llegadas, service_distributions=servicios,
                              routing=ruteo, number_of_servers=servidores)


def preparar_replica(config, replica):
    """Fija las semillas y genera itinerarios y red de la réplica.

    - CIW (llegadas y servicios) usa la semilla SEMILLA_BASE + réplica.
    - Las ventanas de puertas usan generadores aparte (por tren) con la misma semilla, así el
      itinerario de una réplica es el mismo en todos los escenarios (números aleatorios comunes)
      aunque cambie la demanda o la cantidad de servidores.
    """
    semilla = P.SEMILLA_BASE + replica
    trenes_r = itinerario_rancagua(config["salidas_rancagua"], semilla, config.get("dobles_rancagua", ()),
                                   config.get("puertas_rancagua", P.PUERTAS_RANCAGUA))
    trenes_n = itinerario_nos()
    ciw.seed(semilla)
    red = construir_red(config, trenes_r, trenes_n)
    return red, trenes_r, trenes_n
