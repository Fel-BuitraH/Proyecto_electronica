import os
import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress

# ----------------------------------------------------------------------
# 1. RUTAS
# ----------------------------------------------------------------------
dir_script = os.path.dirname(os.path.abspath(__file__))
carpeta_entrada = os.path.join(dir_script, "Resultados_exp")
carpeta_salida = os.path.join(dir_script, "Resultados")
os.makedirs(carpeta_salida, exist_ok=True)

# Pares de experimentos que se comparan entre sí (números de experimento)
PARES = [(1, 2), (3, 4)]

# Colores para distinguir los experimentos en las gráficas comparativas
COLORES = plt.cm.tab10.colors


# ----------------------------------------------------------------------
# 2. FUNCIONES DE CÁLCULO
# ----------------------------------------------------------------------
def cargar_datos(ruta_csv):
    """Lee el csv y devuelve t (min), T_agua y T_amb como arreglos numpy."""
    df = pd.read_csv(ruta_csv, comment="#")
    # Columnas por posición: 1 = t_min, 3 = T_agua, 4 = T_amb
    datos = pd.DataFrame({
        "t": pd.to_numeric(df.iloc[:, 1], errors="coerce"),
        "T_agua": pd.to_numeric(df.iloc[:, 3], errors="coerce"),
        "T_amb": pd.to_numeric(df.iloc[:, 4], errors="coerce"),
    }).dropna()
    return datos["t"].to_numpy(), datos["T_agua"].to_numpy(), datos["T_amb"].to_numpy()


def ajustar_recta(x, y):
    """
    Ajuste y = m*x + b con linregress.
    Devuelve m, b, y_pred, R^2 y el error estándar de m.
    """
    resultado = linregress(x, y)
    y_pred = resultado.slope * x + resultado.intercept
    r2 = resultado.rvalue ** 2
    return resultado.slope, resultado.intercept, y_pred, r2, resultado.stderr


def calcular_k(dt, razon, mascara):
    """
    Linealiza con ln(razon) = -k * dt + b y ajusta una recta.
    'mascara' dice qué puntos son válidos (por ejemplo, razon > 0).

    Devuelve:
      - dt_ok, ln_ok, pred: datos usados y la recta ajustada (para graficar)
      - resultados: diccionario con k, su error, tau, su error, b, R^2 y n
    """
    dt_ok = dt[mascara]
    ln_ok = np.log(razon[mascara])

    m, b, pred, r2, error_m = ajustar_recta(dt_ok, ln_ok)

    k = -m                      # la pendiente es -k
    error_k = error_m           # k = -m, así que tiene el mismo error que m
    tau = 1 / k
    error_tau = error_k / k**2  # propagación: tau = 1/k  ->  error_tau = error_k / k^2

    resultados = {
        "k": k,
        "error_k": error_k,
        "tau": tau,
        "error_tau": error_tau,
        "b": b,                 # ordenada: si es cercana a 0, el modelo es coherente
        "r2": r2,
        "n": len(dt_ok),
    }
    return dt_ok, ln_ok, pred, resultados


# ----------------------------------------------------------------------
# 3. FUNCIONES DE GRÁFICAS (un experimento)
# ----------------------------------------------------------------------
def graficar_curvas(t, curvas, titulo, ylabel, ruta):
    """
    Grafica una o varias curvas contra el tiempo.
    'curvas' es una lista de (valores_y, etiqueta, color).
    """
    plt.figure(figsize=(8.5, 5))
    for y, etiqueta, color in curvas:
        plt.plot(t, y, color=color, label=etiqueta)
    plt.title(titulo)
    plt.xlabel("Tiempo, t (min)")
    plt.ylabel(ylabel)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta, dpi=300)
    plt.close()


def graficar_linealizacion(dt, ln_y, pred, res, titulo, ylabel, ruta):
    """Grafica los puntos linealizados y la recta ajustada (res = diccionario de calcular_k)."""
    plt.figure(figsize=(8.5, 5))
    plt.scatter(dt, ln_y, s=8, alpha=0.5, label="Datos")
    plt.plot(dt, pred, color="orange", linewidth=2,
             label=f"Ajuste: k = {res['k']:.5f} ± {res['error_k']:.5f} min⁻¹  (R² = {res['r2']:.4f})")
    plt.title(titulo)
    plt.xlabel("Tiempo transcurrido, t - t0 (min)")
    plt.ylabel(ylabel)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta, dpi=300)
    plt.close()


# ----------------------------------------------------------------------
# 4. FUNCIONES DE GRÁFICAS (comparativas, todos los experimentos juntos)
# ----------------------------------------------------------------------
def graficar_comparativa_curvas(lista_datos, clave_y, titulo, ylabel, ruta):
    """
    Superpone en una sola gráfica la curva 'clave_y' de todos los experimentos.
    clave_y puede ser "T_agua" o "delta_T".
    """
    plt.figure(figsize=(8.5, 5))
    for i, datos in enumerate(lista_datos):
        plt.plot(datos["t"], datos[clave_y], color=COLORES[i % 10], label=datos["etiqueta"])
    plt.title(titulo)
    plt.xlabel("Tiempo, t (min)")
    plt.ylabel(ylabel)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta, dpi=300)
    plt.close()


def graficar_comparativa_linealizacion(lista_datos, clave_lin, titulo, ylabel, ruta):
    """
    Superpone en una sola gráfica la linealización de todos los experimentos
    (puntos + recta ajustada). clave_lin puede ser "lin3" o "lin4".
    """
    plt.figure(figsize=(8.5, 5))
    for i, datos in enumerate(lista_datos):
        dt, ln_y, pred, res = datos[clave_lin]
        color = COLORES[i % 10]
        plt.scatter(dt, ln_y, s=6, alpha=0.3, color=color)
        plt.plot(dt, pred, color=color, linewidth=2,
                 label=f"{datos['etiqueta']}: k = {res['k']:.5f} ± {res['error_k']:.5f} min⁻¹")
    plt.title(titulo)
    plt.xlabel("Tiempo transcurrido, t - t0 (min)")
    plt.ylabel(ylabel)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(ruta, dpi=300)
    plt.close()


def crear_comparativa(lista_datos, nombre_par, carpeta):
    """
    Crea las 4 gráficas comparativas de un par de experimentos dentro de 'carpeta'.
    nombre_par es el texto que aparece en los títulos (por ejemplo "Exp 1 vs Exp 2").
    """
    os.makedirs(carpeta, exist_ok=True)

    graficar_comparativa_curvas(
        lista_datos, "T_agua",
        f"{nombre_par} - Gráfica 1: T agua vs. Tiempo",
        "Temperatura del agua (°C)",
        os.path.join(carpeta, "1_Comparativa_T_agua_vs_t.png"),
    )
    graficar_comparativa_curvas(
        lista_datos, "delta_T",
        f"{nombre_par} - Gráfica 2: ΔT vs. Tiempo",
        "ΔT = T agua - T amb (°C)",
        os.path.join(carpeta, "2_Comparativa_DeltaT_vs_t.png"),
    )
    graficar_comparativa_linealizacion(
        lista_datos, "lin3",
        f"{nombre_par} - Gráfica 3: ln(T agua / T0)",
        "ln(T agua / T0)",
        os.path.join(carpeta, "3_Comparativa_Linealizacion_ln_T_agua.png"),
    )
    graficar_comparativa_linealizacion(
        lista_datos, "lin4",
        f"{nombre_par} - Gráfica 4 (Newton): ln(ΔT / ΔT0)",
        "ln(ΔT / ΔT0)",
        os.path.join(carpeta, "4_Comparativa_Linealizacion_ln_DeltaT.png"),
    )


# ----------------------------------------------------------------------
# 5. PROCESAR UN EXPERIMENTO
# ----------------------------------------------------------------------
def procesar_experimento(ruta_csv, idx):
    """
    Hace las 4 gráficas de un experimento.
    Devuelve: (fila de resultados para la tabla, datos para la comparativa).
    """
    nombre = os.path.splitext(os.path.basename(ruta_csv))[0]
    carpeta = os.path.join(carpeta_salida, f"Exp_{idx}_{nombre}")
    os.makedirs(carpeta, exist_ok=True)

    # Datos y condiciones iniciales
    t, T_agua, T_amb = cargar_datos(ruta_csv)
    dt = t - t[0]
    T0 = T_agua[0]
    delta_T = T_agua - T_amb
    delta_T0 = delta_T[0]

    # Gráfica 1: T_agua vs t
    graficar_curvas(
        t,
        [(T_agua, "T agua", "tab:blue")],
        f"Exp {idx} ({nombre}) - Gráfica 1: T agua vs. Tiempo",
        "Temperatura del agua (°C)",
        os.path.join(carpeta, "1_T_agua_vs_t.png"),
    )

    # Gráfica 2: ΔT vs t
    graficar_curvas(
        t,
        [(delta_T, "ΔT = T agua - T amb", "tab:red")],
        f"Exp {idx} ({nombre}) - Gráfica 2: ΔT vs. Tiempo",
        "ΔT (°C)",
        os.path.join(carpeta, "2_DeltaT_vs_t.png"),
    )

    # Gráfica 3: ln(T_agua / T0) vs t
    razon3 = T_agua / T0
    dt3, ln3, pred3, res3 = calcular_k(dt, razon3, razon3 > 0)
    graficar_linealizacion(
        dt3, ln3, pred3, res3,
        f"Exp {idx} ({nombre}) - Gráfica 3: ln(T agua / T0)",
        "ln(T agua / T0)",
        os.path.join(carpeta, "3_Linealizacion_ln_T_agua.png"),
    )

    # Gráfica 4 (Ley de Newton): ln(ΔT / ΔT0) vs t
    razon4 = delta_T / delta_T0
    mascara4 = (razon4 > 0) & (np.abs(delta_T) > 0.2)
    dt4, ln4, pred4, res4 = calcular_k(dt, razon4, mascara4)
    graficar_linealizacion(
        dt4, ln4, pred4, res4,
        f"Exp {idx} ({nombre}) - Gráfica 4: ln(ΔT / ΔT0)",
        "ln(ΔT / ΔT0)",
        os.path.join(carpeta, "4_Linealizacion_ln_DeltaT.png"),
    )

    print(f"Exp {idx} ({nombre}):")
    print(f"  Gráfica 3: k = {res3['k']:.5f} ± {res3['error_k']:.5f} min^-1 | b = {res3['b']:.4f} | R² = {res3['r2']:.4f}")
    print(f"  Gráfica 4: k = {res4['k']:.5f} ± {res4['error_k']:.5f} min^-1 | b = {res4['b']:.4f} | R² = {res4['r2']:.4f}")

    fila = {
        "Experimento": idx,
        "Archivo": nombre,
        "T0_C": round(T0, 3),
        "T_amb0_C": round(T_amb[0], 3),
        "DeltaT0_C": round(delta_T0, 3),
        # Gráfica 3
        "k_G3": round(res3["k"], 6),
        "error_k_G3": round(res3["error_k"], 6),
        "tau_G3_min": round(res3["tau"], 3),
        "error_tau_G3": round(res3["error_tau"], 3),
        "b_G3": round(res3["b"], 4),
        "R2_G3": round(res3["r2"], 5),
        "n_G3": res3["n"],
        # Gráfica 4 (Newton)
        "k_G4": round(res4["k"], 6),
        "error_k_G4": round(res4["error_k"], 6),
        "tau_G4_min": round(res4["tau"], 3),
        "error_tau_G4": round(res4["error_tau"], 3),
        "b_G4": round(res4["b"], 4),
        "R2_G4": round(res4["r2"], 5),
        "n_G4": res4["n"],
    }

    # Lo que necesita la comparativa
    datos_comparativa = {
        "etiqueta": f"Exp {idx} ({nombre})",
        "t": t,
        "T_agua": T_agua,
        "delta_T": delta_T,
        "lin3": (dt3, ln3, pred3, res3),
        "lin4": (dt4, ln4, pred4, res4),
    }
    return fila, datos_comparativa


def guardar_resumen(resultados):
    """Guarda la tabla de constantes k (con errores) en .csv y .txt."""
    tabla = pd.DataFrame(resultados)
    tabla.to_csv(os.path.join(carpeta_salida, "resumen_constantes_k.csv"), index=False)
    with open(os.path.join(carpeta_salida, "resumen_constantes_k.txt"), "w", encoding="utf-8") as f:
        f.write("Gráfica 3: ln(T_agua/T0) = -k*(t - t0) + b\n")
        f.write("Gráfica 4 (Newton): ln(ΔT/ΔT0) = -k*(t - t0) + b\n")
        f.write("error_k = error estándar de la pendiente (linregress)\n")
        f.write("error_tau = error_k / k^2\n\n")
        f.write(tabla.T.to_string(header=[f"Exp {i}" for i in tabla["Experimento"]]))


# ----------------------------------------------------------------------
# 6. PROGRAMA PRINCIPAL
# ----------------------------------------------------------------------
archivos = sorted(glob.glob(os.path.join(carpeta_entrada, "*.csv")))
if not archivos:
    raise FileNotFoundError(f"No hay archivos .csv en: {carpeta_entrada}")

resultados = []
lista_datos = []
for idx, ruta in enumerate(archivos, start=1):
    fila, datos = procesar_experimento(ruta, idx)
    resultados.append(fila)
    lista_datos.append(datos)

guardar_resumen(resultados)

# Una comparativa por cada par (1 vs 2, 3 vs 4)
for num_a, num_b in PARES:
    if num_b > len(lista_datos):
        print(f"Aviso: no hay datos para comparar Exp {num_a} vs Exp {num_b}, se omite.")
        continue
    nombre_par = f"Exp {num_a} vs Exp {num_b}"
    carpeta = os.path.join(carpeta_salida, f"Comparativa_Exp{num_a}_vs_Exp{num_b}")
    # Los experimentos están numerados desde 1, la lista empieza en 0
    crear_comparativa([lista_datos[num_a - 1], lista_datos[num_b - 1]], nombre_par, carpeta)

print(f"\nListo: {len(resultados)} experimentos. Resultados en: {carpeta_salida}")