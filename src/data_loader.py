"""
data_loader.py
Módulo de carga y preprocesamiento de datos para el modelo LRP.

Este módulo se encarga de leer la información base contenida en diversos archivos CSV 
y de transformar esa información cruda en estructuras de datos procesables (diccionarios y listas)
que serán inyectados directamente al modelo matemático en Gurobi.
Además, calcula la matriz de distancias euclidianas a partir de las coordenadas geográficas (x, y).
"""

import pandas as pd
import numpy as np
import os


def load_data(data_dir):
    """
    Carga todos los archivos CSV y preprocesa los datos para el modelo LRP.

    Este método lee 6 archivos CSV y compila todos los conjuntos (sets) 
    y parámetros necesarios para el modelo matemático.

    Args:
        data_dir (str): Ruta absoluta o relativa al directorio que contiene los archivos CSV.

    Returns:
        dict: Un diccionario robusto con todos los datos preprocesados listos para usarse:
            - depots (list): Identificadores de los centros de distribución.
            - customers (list): Identificadores de los clientes.
            - all_nodes (list): Identificadores de todos los nodos (depots + customers).
            - vehicle_types (list): Tipos de vehículos disponibles ('A', 'B').
            - restricted_customers (list): Clientes ubicados en zonas con restricciones ambientales.
            - opening_cost (dict): Costo fijo por abrir cada centro.
            - depot_capacity (dict): Capacidad máxima de cada centro.
            - vehicle_capacity (dict): Capacidad máxima según el tipo de vehículo.
            - vehicle_cost (dict): Costo operativo fijo según el tipo de vehículo.
            - vehicle_availability (dict): Número de vehículos disponibles por centro y tipo.
            - demand (dict): Demanda en unidades para cada cliente.
            - time_windows (dict): Tuplas (Inicio, Fin) con las ventanas de tiempo por cliente.
            - coords (dict): Tuplas (x, y) con las coordenadas espaciales de cada nodo.
            - dist (dict): Diccionario indexado por tuplas (nodo1, nodo2) con distancias euclidianas.
            - vehicles (list): Lista expandida de todos los vehículos individuales como tuplas (Centro, Tipo, ID_vehículo).
    """
    # ==============================
    # 1. Cargar archivos CSV
    # ==============================
    centros_df = pd.read_csv(os.path.join(data_dir, 'Centros_de_distribucion.csv'))
    tipos_df = pd.read_csv(os.path.join(data_dir, 'Tipos_de_vehiculos.csv'))
    disponibilidad_df = pd.read_csv(os.path.join(data_dir, 'Disponibilidad_de_vehiculos_por_centro.csv'))
    demanda_df = pd.read_csv(os.path.join(data_dir, 'Demanda_de_clientes.csv'))
    ventanas_df = pd.read_csv(os.path.join(data_dir, 'Ventanas_de_tiempo.csv'))
    coordenadas_df = pd.read_csv(os.path.join(data_dir, 'Coordenadas.csv'))

    # ==============================
    # 2. Definir conjuntos
    # ==============================
    depots = centros_df['Centro'].tolist()          # [1, 2, 3, 4]
    customers = demanda_df['Cliente'].tolist()      # [5, 6, ..., 30]
    all_nodes = depots + customers
    vehicle_types = tipos_df['Tipo'].tolist()       # ['A', 'B']
    restricted_customers = [7, 10, 15, 18, 22, 27] # Solo tipo A

    # ==============================
    # 3. Parámetros de centros
    # ==============================
    opening_cost = dict(zip(centros_df['Centro'], centros_df['Costo apertura']))
    depot_capacity = dict(zip(centros_df['Centro'], centros_df['Capacidad']))

    # ==============================
    # 4. Parámetros de vehículos
    # ==============================
    vehicle_capacity = dict(zip(tipos_df['Tipo'], tipos_df['Capacidad']))
    vehicle_cost = dict(zip(tipos_df['Tipo'], tipos_df['Costo uso']))

    # ==============================
    # 5. Disponibilidad de vehículos por centro
    # ==============================
    vehicle_availability = {}
    for _, row in disponibilidad_df.iterrows():
        centro = row['Centro']
        vehicle_availability[(centro, 'A')] = row['Tipo A']
        vehicle_availability[(centro, 'B')] = row['Tipo B']

    # ==============================
    # 6. Demanda de clientes
    # ==============================
    demand = dict(zip(demanda_df['Cliente'], demanda_df['Demanda']))

    # ==============================
    # 7. Ventanas de tiempo
    # ==============================
    time_windows = {}
    for _, row in ventanas_df.iterrows():
        time_windows[row['Cliente']] = (row['Inicio'], row['Fin'])

    # ==============================
    # 8. Coordenadas y distancias euclidianas
    # ==============================
    coords = {}
    for _, row in coordenadas_df.iterrows():
        coords[row['Nodo']] = (row['x'], row['y'])

    dist = {}
    for m in all_nodes:
        for n in all_nodes:
            if m != n:
                dx = coords[m][0] - coords[n][0]
                dy = coords[m][1] - coords[n][1]
                dist[(m, n)] = round(np.sqrt(dx**2 + dy**2), 4)
            else:
                dist[(m, n)] = 0.0

    # ==============================
    # 9. Construir lista de vehículos (i, k, v)
    # ==============================
    vehicles = []
    for i in depots:
        for k in vehicle_types:
            num = vehicle_availability[(i, k)]
            for v in range(1, num + 1):
                vehicles.append((i, k, v))

    # ==============================
    # 10. Resumen de datos
    # ==============================
    total_demand = sum(demand.values())
    total_capacity = sum(depot_capacity.values())
    print(f"\n{'='*55}")
    print(f"  RESUMEN DE DATOS CARGADOS")
    print(f"{'='*55}")
    print(f"  Centros de distribución: {len(depots)} ({depots})")
    print(f"  Clientes:                {len(customers)} (nodos {customers[0]}-{customers[-1]})")
    print(f"  Tipos de vehículo:       {vehicle_types}")
    print(f"  Total vehículos:         {len(vehicles)}")
    print(f"  Demanda total:           {total_demand} unidades")
    print(f"  Capacidad total CDs:     {total_capacity} unidades")
    print(f"  Clientes zona restr.:    {restricted_customers}")
    print(f"{'='*55}\n")

    return {
        'depots': depots,
        'customers': customers,
        'all_nodes': all_nodes,
        'vehicle_types': vehicle_types,
        'restricted_customers': restricted_customers,
        'opening_cost': opening_cost,
        'depot_capacity': depot_capacity,
        'vehicle_capacity': vehicle_capacity,
        'vehicle_cost': vehicle_cost,
        'vehicle_availability': vehicle_availability,
        'demand': demand,
        'time_windows': time_windows,
        'coords': coords,
        'dist': dist,
        'vehicles': vehicles,
    }
