"""
Módulo principal para la ejecución y análisis del modelo LRP.

Este script coordina el flujo de datos, la construcción del modelo y la 
generación de reportes visuales. Permite realizar análisis de sensibilidad
variando el límite de tiempo de Gurobi para evaluar la convergencia.
"""

import os
import sys
from data_loader import load_data
from model_lrp import build_and_solve
from visualizer import plot_solution, plot_costs

def run_experiment(time_limit=300):
    """
    Ejecuta un experimento completo de optimización con un límite de tiempo dado.
    
    Args:
        time_limit (int): Tiempo máximo de ejecución en segundos para Gurobi.
    """
    # Carpeta para guardar resultados
    output_dir = "results"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # El pipeline principal carga los datos, construye el modelo MILP y 
    # genera las visualizaciones de red y costos una vez finalizada la búsqueda.
    data = load_data()
    result = build_and_solve(data, time_limit=time_limit, output_prefix=f"{time_limit}_")
    
    if result:
        plot_solution(data, result, filename=os.path.join(output_dir, f"{time_limit}_solucion_lrp_red.png"))
        plot_costs(result, filename=os.path.join(output_dir, f"{time_limit}_desglose_costos.png"))
        print(f"\nExperimento con {time_limit}s completado. Resultados en la carpeta '{output_dir}'.")

def main():
    """
    Punto de entrada principal. Por defecto ejecuta una prueba de 3000 segundos
    para buscar la mejor solución reportada.
    """
    # Se puede modificar este valor para realizar pruebas rápidas (ej. 300)
    # o de alta intensidad (ej. 3000)
    run_experiment(time_limit=3000)

if __name__ == "__main__":
    main()
