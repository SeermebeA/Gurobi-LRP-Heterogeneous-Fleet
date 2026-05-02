import re
import matplotlib.pyplot as plt
import os
import sys

def parse_gurobi_log(file_path):
    """
    Parsea un archivo de log de Gurobi para extraer la evolución de la 
    solución incumbente (Upper Bound) y el límite teórico (Best Bound) en el tiempo.
    """
    times = []
    incumbents = []
    best_bounds = []
    
    if not os.path.exists(file_path):
        print(f"Error: El archivo {file_path} no existe.")
        return None, None, None

    with open(file_path, 'r') as f:
        lines = f.readlines()
        
    in_table = False
    last_incumbent = None
    
    for line in lines:
        # Detectar el inicio de la tabla de progreso de Gurobi
        if "Expl Unexpl" in line and "Incumbent" in line:
            in_table = True
            continue
        # Detectar el final de la tabla
        if "Cutting planes:" in line or "Explored" in line or "Solution count" in line or "Time limit reached" in line:
            in_table = False
            continue
            
        if in_table:
            # Buscamos líneas que terminen en un tiempo (ej. "300s", "12029s")
            match_time = re.search(r'(\d+)s$', line.strip())
            if match_time:
                time_val = int(match_time.group(1))
                
                parts = line.split()
                # Gurobi Header: Expl Unexpl | Obj Depth IntInf | Incumbent BestBd Gap | It/Node Time
                # Las columnas de interés suelen ser las últimas 5: 
                # [Incumbent] [BestBd] [Gap] [It/Node] [Time]
                
                # Limpiar caracteres de control de Gurobi como 'H' o '*'
                clean_parts = [p for p in parts if p not in ['H', '*', '']]
                
                if len(clean_parts) >= 5:
                    try:
                        # El tiempo es el último
                        t = int(clean_parts[-1].replace('s', ''))
                        # El Best Bound es el 4to desde el final
                        bb_str = clean_parts[-4]
                        # El Incumbent es el 5to desde el final
                        inc_str = clean_parts[-5]
                        
                        # Manejar valores no numéricos
                        bb = float(bb_str) if bb_str != '-' else (best_bounds[-1] if best_bounds else None)
                        
                        if inc_str == '-':
                            inc = last_incumbent
                        else:
                            inc = float(inc_str)
                            last_incumbent = inc
                            
                        if inc is not None and bb is not None:
                            times.append(t)
                            incumbents.append(inc)
                            best_bounds.append(bb)
                    except (ValueError, IndexError):
                        continue
                        
    return times, incumbents, best_bounds

def generate_plots():
    """
    Genera las gráficas de convergencia para las ejecuciones de 300, 2000 y 3000 segundos.
    """
    # Rutas relativas basadas en la estructura del proyecto
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    results_dir = os.path.join(base_dir, 'results')
    
    files = ["300_consola.txt", "2000_consola.txt", "3000_consola.txt"]
    
    for filename in files:
        path = os.path.join(results_dir, filename)
        print(f"Procesando {filename}...")
        
        times, incumbents, best_bounds = parse_gurobi_log(path)
        
        if not times:
            print(f"No se pudieron extraer datos de {filename}.")
            continue
            
        plt.figure(figsize=(10, 6))
        
        # Graficar Incumbent y Best Bound
        plt.step(times, incumbents, where='post', label='Solución Incumbente (Upper Bound)', color='#2ecc71', linewidth=2)
        plt.plot(times, best_bounds, label='Límite Teórico (Lower Bound)', color='#e74c3c', linestyle='--', linewidth=1.5)
        
        # Configuración de escala logarítmica para el eje Y (costos)
        plt.yscale('log')
        
        # Formatear la gráfica
        title_time = filename.split('_')[0]
        plt.title(f'Convergencia del Modelo LRP — Ejecución {title_time}s', fontsize=14, fontweight='bold')
        plt.xlabel('Tiempo Transcurrido (segundos)', fontsize=12)
        plt.ylabel('Costo de Operación (Escala Logarítmica $)', fontsize=12)
        plt.grid(True, which="both", ls="-", alpha=0.2)
        plt.legend(loc='upper right', frameon=True, shadow=True)
        
        # Añadir anotación del GAP final
        final_gap = abs(incumbents[-1] - best_bounds[-1]) / incumbents[-1] * 100
        plt.annotate(f'Gap Final: {final_gap:.2f}%', 
                     xy=(times[-1], incumbents[-1]), 
                     xytext=(times[-1]*0.7, incumbents[-1]*1.2),
                     arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=5),
                     fontsize=10, fontweight='bold', bbox=dict(boxstyle="round", fc="white", ec="gray", alpha=0.8))

        # Guardar la gráfica
        output_name = filename.replace('.txt', '_convergencia.png')
        output_path = os.path.join(results_dir, output_name)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Gráfica guardada en: {output_path}")

if __name__ == "__main__":
    generate_plots()
