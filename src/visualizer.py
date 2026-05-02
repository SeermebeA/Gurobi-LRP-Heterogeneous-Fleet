"""
visualizer.py
Módulo de visualización para los resultados del modelo LRP.

Este módulo provee herramientas gráficas utilizando Matplotlib para representar 
los resultados matemáticos de Gurobi de una forma visual e intuitiva. 
Genera gráficas de la red de distribución (nodos y rutas) y gráficas de barras 
con el desglose financiero del costo operativo total.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os


# Paleta de colores para rutas por centro
DEPOT_COLORS = {1: '#e74c3c', 2: '#2ecc71', 3: '#3498db', 4: '#f39c12'}
VEHICLE_STYLES = {'A': '-', 'B': '--'}


def plot_solution(data, solution, output_dir='results'):
    """
    Controlador principal para generar y guardar gráficas de la solución LRP.

    Orquesta la ejecución de los métodos de trazado de red, trazado de costos 
    e impresión del reporte textual en consola.

    Args:
        data (dict): Diccionario de datos de entrada preprocesados.
        solution (dict): Diccionario con la solución estructurada devuelta por el modelo Gurobi.
        output_dir (str): Directorio relativo o absoluto donde se exportarán las imágenes (archivos .png).
    """
    os.makedirs(output_dir, exist_ok=True)

    _plot_network(data, solution, output_dir)
    _plot_cost_breakdown(solution, output_dir)
    _print_solution_report(data, solution)


def _plot_network(data, solution, output_dir):
    """Gráfica de la red con centros, clientes y rutas."""
    coords = data['coords']
    depots = data['depots']
    customers = data['customers']
    restricted = data['restricted_customers']

    fig, ax = plt.subplots(figsize=(14, 10))

    # --- Dibujar clientes ---
    for j in customers:
        cx, cy = coords[j]
        if j in restricted:
            ax.scatter(cx, cy, c='#e67e22', s=100, zorder=5,
                       marker='D', edgecolors='black', linewidth=0.8)
            ax.annotate(f'{j}', (cx, cy), textcoords="offset points",
                        xytext=(5, 5), fontsize=7, color='#e67e22',
                        fontweight='bold')
        else:
            ax.scatter(cx, cy, c='#34495e', s=60, zorder=5,
                       marker='o', edgecolors='black', linewidth=0.5)
            ax.annotate(f'{j}', (cx, cy), textcoords="offset points",
                        xytext=(5, 5), fontsize=7, color='#34495e')

    # --- Dibujar centros de distribución ---
    for i in depots:
        cx, cy = coords[i]
        is_open = i in solution['opened_depots']
        color = DEPOT_COLORS.get(i, 'gray')
        marker_size = 250 if is_open else 100
        alpha = 1.0 if is_open else 0.3
        ax.scatter(cx, cy, c=color, s=marker_size, zorder=10,
                   marker='s', edgecolors='black', linewidth=1.5,
                   alpha=alpha)
        status = '✓' if is_open else '✗'
        ax.annotate(f'CD{i} {status}', (cx, cy), textcoords="offset points",
                    xytext=(8, 8), fontsize=9, fontweight='bold', color=color)

    # --- Dibujar rutas ---
    for route_info in solution['routes']:
        depot = route_info['depot']
        vtype = route_info['vehicle_type']
        route = route_info['route']
        color = DEPOT_COLORS.get(depot, 'gray')
        style = VEHICLE_STYLES.get(vtype, '-')
        lw = 1.8 if vtype == 'A' else 2.5

        for idx in range(len(route) - 1):
            m, n = route[idx], route[idx + 1]
            mx, my = coords[m]
            nx, ny = coords[n]
            ax.annotate('', xy=(nx, ny), xytext=(mx, my),
                        arrowprops=dict(arrowstyle='->', color=color,
                                        lw=lw, linestyle=style,
                                        alpha=0.7))

    # --- Leyenda ---
    handles = []
    for i in solution['opened_depots']:
        handles.append(mpatches.Patch(
            color=DEPOT_COLORS.get(i, 'gray'), label=f'Centro {i}'))
    handles.append(plt.Line2D([0], [0], color='gray', linestyle='-',
                              lw=1.5, label='Tipo A (sólida)'))
    handles.append(plt.Line2D([0], [0], color='gray', linestyle='--',
                              lw=2, label='Tipo B (punteada)'))
    handles.append(plt.Line2D([0], [0], marker='D', color='#e67e22',
                              linestyle='None', markersize=8,
                              label='Zona restringida'))
    ax.legend(handles=handles, loc='upper right', fontsize=9,
              framealpha=0.9)

    ax.set_title('Solución LRP: Red de Distribución con Rutas Óptimas',
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('Coordenada X', fontsize=11)
    ax.set_ylabel('Coordenada Y', fontsize=11)
    ax.grid(True, linestyle=':', alpha=0.4)
    ax.set_axisbelow(True)

    plt.tight_layout()
    path = os.path.join(output_dir, 'solucion_lrp_red.png')
    plt.savefig(path, dpi=150)
    print(f"\nGráfica de red guardada en '{path}'")
    plt.show()


def _plot_cost_breakdown(solution, output_dir):
    """Gráfica de desglose de costos."""
    costs = solution['cost_breakdown']
    labels = ['Apertura\nCentros', 'Uso de\nVehículos',
              'Transporte', 'Penalizaciones']
    values = [costs['apertura'], costs['vehiculos'],
              costs['transporte'], costs['penalizaciones']]
    colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12']

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(labels, values, color=colors, edgecolor='black',
                  linewidth=0.8, width=0.6)

    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                f'${val:,.1f}', ha='center', va='bottom', fontweight='bold',
                fontsize=11)

    ax.set_title(f'Desglose de Costos — Total: ${costs["total"]:,.1f}',
                 fontsize=14, fontweight='bold')
    ax.set_ylabel('Costo', fontsize=11)
    ax.grid(axis='y', linestyle=':', alpha=0.4)
    ax.set_axisbelow(True)

    plt.tight_layout()
    path = os.path.join(output_dir, 'desglose_costos.png')
    plt.savefig(path, dpi=150)
    print(f"Gráfica de costos guardada en '{path}'")
    plt.show()


def _print_solution_report(data, solution):
    """Imprime un reporte detallado de la solución."""
    print(f"\n{'='*65}")
    print(f"  REPORTE DE SOLUCIÓN — MODELO LRP")
    print(f"{'='*65}")

    print(f"\n  Valor Objetivo:   ${solution['obj_value']:,.2f}")
    print(f"  MIP Gap:          {solution['mip_gap']*100:.2f}%")

    # Centros abiertos
    print(f"\n  --- Centros Abiertos ---")
    for i in solution['opened_depots']:
        print(f"    Centro {i}: Costo apertura = "
              f"${data['opening_cost'][i]}, "
              f"Capacidad = {data['depot_capacity'][i]}")

    # Rutas
    print(f"\n  --- Rutas de Distribución ({len(solution['routes'])}) ---")
    for r in solution['routes']:
        route_str = ' → '.join(str(n) for n in r['route'])
        print(f"    CD{r['depot']} | Tipo {r['vehicle_type']}-{r['vehicle_id']}"
              f" | Demanda: {r['demand_served']} "
              f"| Dist: {r['distance']:.1f} "
              f"| Ruta: {route_str}")

    # Costos
    costs = solution['cost_breakdown']
    print(f"\n  --- Desglose de Costos ---")
    print(f"    Apertura:        ${costs['apertura']:>10,.2f}")
    print(f"    Vehículos:       ${costs['vehiculos']:>10,.2f}")
    print(f"    Transporte:      ${costs['transporte']:>10,.2f}")
    print(f"    Penalizaciones:  ${costs['penalizaciones']:>10,.2f}")
    print(f"    {'─'*35}")
    print(f"    TOTAL:           ${costs['total']:>10,.2f}")

    # Violaciones de ventana
    if solution['time_violations']:
        print(f"\n  --- Violaciones de Ventana de Tiempo ---")
        for tv in solution['time_violations']:
            print(f"    Cliente {tv['customer']}: "
                  f"Llegada t={tv['arrival_time']:.1f}, "
                  f"Ventana={tv['window']}, "
                  f"Penalización={tv['penalty']:.2f}")
    else:
        print(f"\n  Sin violaciones de ventanas de tiempo.")

    print(f"\n{'='*65}\n")
