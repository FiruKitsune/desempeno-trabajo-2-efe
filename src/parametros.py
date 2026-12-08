"""Parámetros del modelo: Estación Alameda, servicios Tren Nos y Alameda–Rancagua.

Todos los parámetros viven aquí, cada uno con su etiqueta de origen (ver PLAN.md, sección 2):

    [P] fuente pública (prensa, comunicados)   [A] app oficial de EFE
    [O] observación directa del integrante     [S] supuesto declarado del grupo
    [C] calculado o calibrado a partir de los anteriores

Unidades: tiempo en MINUTOS, dinero en pesos chilenos (CLP).
Reloj de la simulación: t = 0 corresponde a las 17:00 de un día hábil.
"""
import copy


def hora(hh, mm):
    """Convierte una hora del día (hh:mm) a minutos del reloj de simulación (t = 0 a las 17:00)."""
    return (hh - 17) * 60 + mm


def a_hhmm(t):
    """Convierte minutos del reloj de simulación a texto hh:mm (para tablas)."""
    total = int(round(17 * 60 + t))
    return f"{total // 60:02d}:{total % 60:02d}"


# ---------------------------------------------------------------------------
# 1. Ventana de simulación
# ---------------------------------------------------------------------------
CALENTAMIENTO = 30.0       # [S] 17:00–17:30: se descarta (el plan lo fija; los andenes parten vacíos)
FIN_LLEGADAS = 210.0       # 20:30: después de esta hora no llegan pasajeros (fin de la punta)
FIN_SIMULACION = 300.0     # 22:00: deja salir el tren de 21:20, que lleva a los últimos rezagados
VENTANA_MEDICION = (CALENTAMIENTO, FIN_LLEGADAS)   # 17:30–20:30
HORA_PEAK = (hora(18, 30), hora(19, 30))           # [O] la fila más larga se ve entre 18:30 y 19:30
N_REPLICAS = 30            # [S] 30 réplicas: IC 95 % con t de Student (rúbrica: resultados con intervalo)
SEMILLA_BASE = 1           # réplica r usa la semilla SEMILLA_BASE + r (números aleatorios comunes)

# ---------------------------------------------------------------------------
# 2. Demanda (PLAN.md, sección 4.2): la cuenta queda explícita
# ---------------------------------------------------------------------------
# Rancagua
PAX_DIA_RANCAGUA = 30_000  # [P] récord 30.670 pax/día (6-abr-2026, 24horas.cl); se redondea a la baja
SHARE_SUR = 0.50           # [S] viajes de ida y vuelta: la mitad va hacia el sur
SHARE_SUBE_ALAMEDA_R = 0.75  # [S] Alameda es el origen principal; el resto sube en estaciones intermedias
SHARE_PUNTA_R = 0.40       # [S] el regreso por trabajo/estudio se concentra en 17:30–20:30
PAX_PUNTA_RANCAGUA = PAX_DIA_RANCAGUA * SHARE_SUR * SHARE_SUBE_ALAMEDA_R * SHARE_PUNTA_R  # [C] = 4.500

# Nos
PAX_EFE_CENTRAL_SEM1_2025 = 14_470_000  # [P] CNN Chile: EFE Central, 1er semestre 2025
DIAS_HABILES_SEM = 125     # [S] días hábiles en un semestre
DIAS_FDS_SEM = 56          # [S] días de fin de semana en un semestre
FACTOR_FDS = 0.5           # [S] un día de fin de semana mueve la mitad que un día hábil
PAX_OTROS_SERVICIOS = 2_000  # [S] otros servicios de EFE Central por día hábil
PAX_DIA_EFE_CENTRAL = PAX_EFE_CENTRAL_SEM1_2025 / (DIAS_HABILES_SEM + DIAS_FDS_SEM * FACTOR_FDS)  # [C] ≈ 94.600
PAX_DIA_NOS = PAX_DIA_EFE_CENTRAL - PAX_DIA_RANCAGUA - PAX_OTROS_SERVICIOS                      # [C] ≈ 62.600
SHARE_SUBE_ALAMEDA_N = 0.60  # [S] Nos tiene más estaciones intermedias con combinación a Metro
SHARE_PUNTA_N = 0.35       # [S]
PAX_PUNTA_NOS = PAX_DIA_NOS * SHARE_SUR * SHARE_SUBE_ALAMEDA_N * SHARE_PUNTA_N  # [C] ≈ 6.600

# Perfil por bloques de 30 min (PoissonIntervals). Pesos [S]; peak 18:30–19:30 [O].
BLOQUES_FIN = [30.0, 60.0, 90.0, 120.0, 150.0, 180.0, 210.0]   # 17:30, 18:00, ..., 20:30
PESOS_BLOQUES = [0.7, 0.9, 1.1, 1.4, 1.4, 1.0, 0.7]            # 17:00 (calentamiento) ... 20:00


def tasas_por_bloque(pax_punta):
    """λ de cada bloque (pax/min) = pax de la punta × peso / Σ pesos medidos / 30 min.

    Σ pesos medidos = pesos de 17:30 a 20:30 (sin el bloque de calentamiento) = 6,5.
    El bloque de calentamiento usa el mismo factor, así que su tasa también queda definida.
    """
    suma_medida = sum(PESOS_BLOQUES[1:])
    return [pax_punta * w / suma_medida / 30.0 for w in PESOS_BLOQUES]


LAMBDA_RANCAGUA = tasas_por_bloque(PAX_PUNTA_RANCAGUA)  # [C] 16,2 · 20,8 · 25,4 · 32,3 · 32,3 · 23,1 · 16,2
LAMBDA_NOS = tasas_por_bloque(PAX_PUNTA_NOS)            # [C] 23,6 · 30,3 · 37,1 · 47,2 · 47,2 · 33,7 · 23,6

# ---------------------------------------------------------------------------
# 3. Medios de pago en Rancagua: quién pasa por boletería
# ---------------------------------------------------------------------------
# [C] Fracción de pasajeros de Rancagua que recarga en boletería. NO es observable directamente:
# se calibró (src/calibrar.py) para que la fila promedio de la boletería en la hora peak quede
# cerca de 10 personas, el centro de lo observado (5–20). Ver resultados/calibracion_fraccion_boleteria.csv.
#
# Cómo se obtuvo (src/calibrar.py, 30 réplicas por punto, mismas semillas):
#   f      3,0 %  3,25 %  3,5 %  3,75 %  4,0 %  4,25 %  4,5 %
#   Lq     2,4    3,6     4,8    7,6     9,6    13,3    16,1    (personas, hora peak, media de réplicas)
#   Interpolando Lq = 10 entre 4,0 % y 4,25 % da 4,03 % → se redondea a 4,0 %.
#   Verificación con f = 4,0 %: Lq peak = 9,6 ± 1,8 (IC 95 %); 87 % de las réplicas quedan en 5–20.
# El valor inicial del plan (~3 %, M/G/2 estacionario) subestimaba: el peak dura 1 h y la fila no
# alcanza a llegar a régimen, así que hace falta más carga para ver la fila observada.
# Interpretación: ~1 de cada 25 pasajeros recarga (≈ 180 recargas entre 17:30 y 20:30). Es coherente
# con viajeros diarios que recargan por semana o por mes, y con quienes pagan con tarjeta bancaria.
# Con 2 boleteros, en el peak la boletería trabaja al 99 % (ρ ≈ 0,99): la fila crece y se vacía.
FRACCION_BOLETERIA = 0.040
FRACCION_BANCARIA = 0.10   # [S] paga con tarjeta bancaria en el torniquete (medio nuevo desde may-2026 [O])

# ---------------------------------------------------------------------------
# 4. Estaciones de servicio (PLAN.md, secciones 3 y 4.5–4.6)
# ---------------------------------------------------------------------------
SERVIDORES_BOLETERIA = 2             # [O] hay 4 boleterías, pero en la práctica atienden 2
SERVICIO_BOLETERIA = (0.5, 1.0, 4.0)  # [O] Triangular(mín, moda, máx) min: recarga < 5 min; efectivo rápido, tarjeta lenta

TORNIQUETES_RANCAGUA = 10            # [O] ~10 torniquetes de acceso al tren a Rancagua (aproximado)
VALIDACION_TARJETA_EFE = (1 / 60, 2 / 60, 5 / 60)  # [S] Triangular 1–5 s, moda 2 s (tarjeta propia/especial)
VALIDACION_BANCARIA = (2 / 60, 3 / 60, 7 / 60)     # [S] Triangular 2–7 s, moda 3 s (lectura sin contacto más lenta)

TORNIQUETES_NOS = 6                  # [S] no se encontró cifra pública; supuesto declarado (sensibilizar 4–8)
VALIDACION_BIP = (1 / 60, 2 / 60, 5 / 60)          # [S] Triangular 1–5 s, moda 2 s (bip! / pase escolar)

SUBIDA_POR_PUERTA = (1.2 / 60, 2.4 / 60)  # [S] Uniforme 1,2–2,4 s por pasajero y puerta

# ---------------------------------------------------------------------------
# 5. Trenes a Rancagua (PLAN.md, sección 4.7)
# ---------------------------------------------------------------------------
# [A] Salidas desde Alameda, lunes a viernes. 17:05 y 17:30 son horario bajo; 18:00–20:35 alto.
# 21:20 (horario bajo) se incluye solo para que los rezagados tengan tren: nadie llega después de 20:30.
SALIDAS_RANCAGUA = [hora(17, 5), hora(17, 30), hora(18, 0), hora(18, 20), hora(18, 30), hora(18, 45),
                    hora(19, 0), hora(19, 40), hora(20, 15), hora(20, 35), hora(21, 20)]
CAPACIDAD_RANCAGUA = 717             # [P] Radio Agricultura: tren nuevo de 3 coches, 717 pax. [O] corre simple
PUERTAS_RANCAGUA = 6                 # [S] 3 coches × 2 puertas por lado hacia el andén
VIAS_RANCAGUA = 2                    # [O] el servicio usa 2 vías en Alameda (a veces 3): hasta 2 trenes a la vez
TREN_EN_ANDEN = (2.0, 15.0, 25.0)    # [O] Triangular: min antes de la salida en que el tren queda en el andén
DESCENSO_VENTILACION = (2.0, 4.0)    # [O] Uniforme: bajan los que vienen de Rancagua y se ventila antes de subir
VENTANA_MINIMA = 1.0                 # [S] si el tren llega muy atrasado, igual abre al menos 1 min antes de salir

# ---------------------------------------------------------------------------
# 6. Tren Nos (PLAN.md, sección 4.8)
# ---------------------------------------------------------------------------
HEADWAY_NOS = 6.0                    # [P] cada 6 min en punta (EFE)
PRIMERA_SALIDA_NOS = 3.0             # [S] fase del itinerario: 17:03, 17:09, ... (no cambia los promedios)
PUERTAS_ABIERTAS_NOS = 2.0           # [O] abre ~2 min antes de salir
CAPACIDAD_NOS = 2 * 512              # [P] Alstom 2025: 512 pax por unidad; [O] corre en doble unidad → 1.024
PUERTAS_NOS = 8                      # [S] 2 unidades × 2 coches × 2 puertas por lado

# ---------------------------------------------------------------------------
# 7. Tarifas (se usan en la evaluación económica del siguiente paso)
# ---------------------------------------------------------------------------
# [A] Tarifas generales desde Estación Central (app EFE), horario alto / bajo, por tramo de precio:
#     tramo 1: San Bernardo · tramo 2: Buin Zoo, Buin, Linderos, Paine, Hospital ·
#     tramo 3: San Francisco de Mostazal, Graneros, Rancagua
TARIFA_GENERAL = {"tramo1": (1360, 1230), "tramo2": (2040, 1900), "tramo3": (3300, 2920)}
TARIFA_ESTUDIANTE = {"tramo1": 710, "tramo2": 1060, "tramo3": 1750}  # [A] fija, no cambia por horario
# [A] adulto mayor a Rancagua $1.590. Tramos 1 y 2 sin dato: [C] proporcional a la general alta.
TARIFA_ADULTO_MAYOR = {"tramo1": round(1590 * 1360 / 3300), "tramo2": round(1590 * 2040 / 3300), "tramo3": 1590}
# Discapacidad paga tarifa general [A].
MEZCLA_DESTINO = {"tramo1": 0.15, "tramo2": 0.30, "tramo3": 0.55}  # [S] Rancagua solo pesa 40 % del 55 %
MEZCLA_TIPO = {"general": 0.67, "estudiante": 0.20, "adulto_mayor": 0.08, "discapacidad": 0.05}  # [S]
SHARE_HORARIO_ALTO = 0.65            # [S] viajes por trabajo en las salidas de horario alto
TARIFA_NOS_PUNTA = {"general": 895, "estudiante": 260}  # [A] bip! en punta
MEZCLA_TIPO_NOS = {"general": 0.80, "estudiante": 0.20}  # [S]


def tarifa_efectiva_rancagua():
    """[C] Tarifa promedio por pasajero = Σ tipo Σ tramo Σ horario (participación × tarifa)."""
    total = 0.0
    for horario, peso_h in ((0, SHARE_HORARIO_ALTO), (1, 1 - SHARE_HORARIO_ALTO)):
        for tramo, peso_d in MEZCLA_DESTINO.items():
            general = TARIFA_GENERAL[tramo][horario]
            por_tipo = {"general": general, "discapacidad": general,
                        "estudiante": TARIFA_ESTUDIANTE[tramo],
                        "adulto_mayor": TARIFA_ADULTO_MAYOR[tramo]}
            for tipo, peso_t in MEZCLA_TIPO.items():
                total += peso_h * peso_d * peso_t * por_tipo[tipo]
    return total


def tarifa_efectiva_nos():
    """[C] Tarifa promedio en punta del Tren Nos (no hay tarifa de adulto mayor en la fuente: paga general)."""
    return sum(MEZCLA_TIPO_NOS[t] * TARIFA_NOS_PUNTA[t] for t in MEZCLA_TIPO_NOS)


# ---------------------------------------------------------------------------
# 8. Configuración de un escenario
# ---------------------------------------------------------------------------
def config_base():
    """Diccionario con todo lo que necesita modelo.py. Los escenarios de mejora copian y modifican esto."""
    return copy.deepcopy({
        "lambda_rancagua": LAMBDA_RANCAGUA,
        "lambda_nos": LAMBDA_NOS,
        "multiplicador_demanda": 1.0,
        "fraccion_boleteria": FRACCION_BOLETERIA,
        "fraccion_bancaria": FRACCION_BANCARIA,
        "servidores_boleteria": SERVIDORES_BOLETERIA,
        "torniquetes_rancagua": TORNIQUETES_RANCAGUA,
        "torniquetes_nos": TORNIQUETES_NOS,
        "salidas_rancagua": SALIDAS_RANCAGUA,
        "incluir_nos": True,
    })


if __name__ == "__main__":
    # Imprime las cuentas derivadas para revisarlas contra PLAN.md.
    print(f"Pax punta Rancagua: {PAX_PUNTA_RANCAGUA:,.0f} · Nos: {PAX_PUNTA_NOS:,.0f}")
    print("λ Rancagua por bloque:", [round(x, 1) for x in LAMBDA_RANCAGUA])
    print("λ Nos por bloque:     ", [round(x, 1) for x in LAMBDA_NOS])
    print(f"Tarifa efectiva Rancagua: ${tarifa_efectiva_rancagua():,.0f} · Nos: ${tarifa_efectiva_nos():,.0f}")
