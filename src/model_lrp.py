"""
model_lrp.py
Modelo de Localización-Ruteo (LRP) con flota heterogénea, restricciones
ambientales y penalizaciones por ventanas de tiempo.

Este módulo implementa el modelo matemático utilizando la API de Gurobi Optimizer.
Se encarga de crear las variables de decisión (apertura de centros, uso de vehículos, 
rutas, tiempos de llegada, etc.), definir la función objetivo (minimización de costos)
y agregar todas las restricciones operativas y lógicas del problema de ruteo.
"""

import os
import gurobipy as gp
from gurobipy import GRB


def build_and_solve(data, time_limit=300, mip_gap=0.05, penalty_alpha=50,
                    speed=20.0, output_prefix=""):
    """
    Construye el modelo LRP en Gurobi y lanza la optimización.

    El modelo evalúa:
      - Localización: ¿Qué CDs abrir?
      - Ruteo: ¿Qué vehículos usar y qué rutas seguir?
      - Restricciones ambientales: Solo vehículos Tipo A en zonas restringidas.
      - Restricciones temporales: Ventanas de tiempo evaluadas de forma "soft" con penalizaciones.

    Args:
        data (dict): Diccionario con datos preprocesados (proveniente de data_loader.load_data).
        time_limit (int): Límite de tiempo en segundos para la ejecución del solver de Gurobi.
        mip_gap (float): Gap de optimalidad aceptable (ej. 0.05 representa un 5% de tolerancia).
        penalty_alpha (float): Factor de costo o penalización por unidad de tiempo de incumplimiento en las ventanas.
        speed (float): Factor de velocidad para normalizar las distancias espaciales (euclidianas) a unidades de tiempo.
        output_prefix (str): Prefijo para los archivos de salida y logs generados.

    Returns:
        dict: Solución parseada con el detalle de centros, rutas, costos y ventanas, o None si no es factible.
    """
    depots = data['depots']
    customers = data['customers']
    vehicles = data['vehicles']
    dist = data['dist']
    demand = data['demand']
    opening_cost = data['opening_cost']
    depot_capacity = data['depot_capacity']
    vehicle_capacity = data['vehicle_capacity']
    vehicle_cost = data['vehicle_cost']
    restricted = data['restricted_customers']
    time_windows = data['time_windows']

    # Tiempo de viaje = distancia / velocidad
    # speed normaliza las distancias euclidianas al rango de las ventanas de tiempo
    travel_time = {key: val / speed for key, val in dist.items()}

    # Big-M para restricciones de tiempo
    max_tt = max(travel_time[(m, n)] for m in data['all_nodes']
                 for n in data['all_nodes'] if m != n)
    M = max_tt * len(customers)

    try:
        with gp.Env() as env, gp.Model("LRP_Flota_Heterogenea", env=env) as model:
            # Configuración de logs y límites
            if output_prefix:
                log_path = os.path.join("results", f"{output_prefix}consola.txt")
                model.setParam('LogFile', log_path)
            
            model.setParam('TimeLimit', time_limit)
            model.setParam('MIPGap', mip_gap)
            model.setParam('OutputFlag', 1)

            # =========================================================
            # VARIABLES DE DECISIÓN
            # =========================================================

            # y[i]: 1 si el centro i se abre
            y = model.addVars(depots, vtype=GRB.BINARY, name="y")

            # z[i,k,v]: 1 si el vehículo (i,k,v) se utiliza
            z = {}
            for (i, k, v) in vehicles:
                z[i, k, v] = model.addVar(vtype=GRB.BINARY,
                                          name=f"z_{i}_{k}_{v}")

            # x[i,k,v,m,n]: 1 si vehículo (i,k,v) viaja de m a n
            x = {}
            for (i, k, v) in vehicles:
                for j in customers:
                    x[i, k, v, i, j] = model.addVar(
                        vtype=GRB.BINARY, name=f"x_{i}_{k}_{v}_{i}_{j}")
                    x[i, k, v, j, i] = model.addVar(
                        vtype=GRB.BINARY, name=f"x_{i}_{k}_{v}_{j}_{i}")
                for j1 in customers:
                    for j2 in customers:
                        if j1 != j2:
                            x[i, k, v, j1, j2] = model.addVar(
                                vtype=GRB.BINARY,
                                name=f"x_{i}_{k}_{v}_{j1}_{j2}")

            # u[i,k,v,j]: Variable MTZ para eliminación de subtours
            u = {}
            for (i, k, v) in vehicles:
                cap_k = vehicle_capacity[k]
                for j in customers:
                    u[i, k, v, j] = model.addVar(
                        lb=0, ub=cap_k, vtype=GRB.CONTINUOUS,
                        name=f"u_{i}_{k}_{v}_{j}")

            # t[j]: Tiempo de llegada al cliente j
            t = model.addVars(customers, lb=0, vtype=GRB.CONTINUOUS, name="t")

            # w[j]: Penalización por incumplimiento de ventana
            w = model.addVars(customers, lb=0, vtype=GRB.CONTINUOUS, name="w")

            # =========================================================
            # FUNCIÓN OBJETIVO
            # =========================================================
            # min: apertura + uso vehículos + transporte + penalizaciones

            obj_opening = gp.quicksum(
                opening_cost[i] * y[i] for i in depots)

            obj_vehicle = gp.quicksum(
                vehicle_cost[k] * z[i, k, v] for (i, k, v) in vehicles)

            obj_transport = gp.quicksum(
                dist[(m, n)] * x[i, k, v, m, n]
                for (i, k, v) in vehicles
                for m, n in (
                    [(i, j) for j in customers] +
                    [(j, i) for j in customers] +
                    [(j1, j2) for j1 in customers
                     for j2 in customers if j1 != j2]
                )
            )

            obj_penalty = penalty_alpha * gp.quicksum(
                w[j] for j in customers)

            model.setObjective(
                obj_opening + obj_vehicle + obj_transport + obj_penalty,
                GRB.MINIMIZE)

            # =========================================================
            # RESTRICCIONES
            # =========================================================

            # --- R1: Cada cliente visitado exactamente una vez ---
            for j in customers:
                predecessors = []
                for (i, k, v) in vehicles:
                    predecessors.append(x[i, k, v, i, j])
                    for j2 in customers:
                        if j2 != j:
                            predecessors.append(x[i, k, v, j2, j])
                model.addConstr(
                    gp.quicksum(predecessors) == 1, name=f"visit_{j}")

            # --- R2: Conservación de flujo ---
            for (i, k, v) in vehicles:
                for j in customers:
                    inflow = x[i, k, v, i, j] + gp.quicksum(
                        x[i, k, v, j2, j] for j2 in customers if j2 != j)
                    outflow = x[i, k, v, j, i] + gp.quicksum(
                        x[i, k, v, j, j2] for j2 in customers if j2 != j)
                    model.addConstr(inflow == outflow,
                                    name=f"flow_{i}_{k}_{v}_{j}")

            # --- R3: Ruta inicia y termina en su depósito ---
            for (i, k, v) in vehicles:
                model.addConstr(
                    gp.quicksum(x[i, k, v, i, j] for j in customers)
                    == z[i, k, v], name=f"start_{i}_{k}_{v}")
                model.addConstr(
                    gp.quicksum(x[i, k, v, j, i] for j in customers)
                    == z[i, k, v], name=f"end_{i}_{k}_{v}")

            # --- R4: Capacidad del vehículo ---
            for (i, k, v) in vehicles:
                cap_k = vehicle_capacity[k]
                served = gp.quicksum(
                    demand[j] * (
                        x[i, k, v, i, j] + gp.quicksum(
                            x[i, k, v, j2, j]
                            for j2 in customers if j2 != j)
                    ) for j in customers)
                model.addConstr(served <= cap_k,
                                name=f"veh_cap_{i}_{k}_{v}")

            # --- R5: Capacidad del centro ---
            for i in depots:
                depot_vehicles = [(ii, k, v) for (ii, k, v) in vehicles
                                  if ii == i]
                total_served = gp.quicksum(
                    demand[j] * (
                        x[ii, k, v, ii, j] + gp.quicksum(
                            x[ii, k, v, j2, j]
                            for j2 in customers if j2 != j)
                    )
                    for (ii, k, v) in depot_vehicles
                    for j in customers
                )
                model.addConstr(total_served <= depot_capacity[i] * y[i],
                                name=f"depot_cap_{i}")

            # --- R6: Solo usar vehículos de centros abiertos ---
            for (i, k, v) in vehicles:
                model.addConstr(z[i, k, v] <= y[i],
                                name=f"link_{i}_{k}_{v}")

            # --- R7: Restricción ambiental (zona restringida) ---
            for j in restricted:
                for (i, k, v) in vehicles:
                    if k == 'B':
                        arrival = x[i, k, v, i, j] + gp.quicksum(
                            x[i, k, v, j2, j]
                            for j2 in customers if j2 != j)
                        model.addConstr(arrival == 0,
                                        name=f"restrict_{i}_{k}_{v}_{j}")

            # --- R8: Eliminación de subtours (MTZ) ---
            for (i, k, v) in vehicles:
                cap_k = vehicle_capacity[k]
                for j1 in customers:
                    for j2 in customers:
                        if j1 != j2:
                            model.addConstr(
                                u[i, k, v, j2] >=
                                u[i, k, v, j1] + demand[j2]
                                - cap_k * (1 - x[i, k, v, j1, j2]),
                                name=f"mtz_{i}_{k}_{v}_{j1}_{j2}")
                for j in customers:
                    visited = x[i, k, v, i, j] + gp.quicksum(
                        x[i, k, v, j2, j] for j2 in customers if j2 != j)
                    model.addConstr(
                        u[i, k, v, j] >= demand[j] * visited,
                        name=f"mtz_lb_{i}_{k}_{v}_{j}")

            # --- R9: Tiempo de llegada (desde depósito) ---
            for j in customers:
                for (i, k, v) in vehicles:
                    model.addConstr(
                        t[j] >= travel_time[(i, j)]
                        - M * (1 - x[i, k, v, i, j]),
                        name=f"td_{i}_{k}_{v}_{j}")

            # --- R10: Tiempo de llegada (entre clientes) ---
            for j1 in customers:
                for j2 in customers:
                    if j1 != j2:
                        sum_x = gp.quicksum(
                            x[i, k, v, j1, j2]
                            for (i, k, v) in vehicles)
                        model.addConstr(
                            t[j2] >= t[j1] + travel_time[(j1, j2)]
                            - M * (1 - sum_x),
                            name=f"tc_{j1}_{j2}")

            # --- R11: Penalización por ventanas de tiempo ---
            for j in customers:
                e_j, l_j = time_windows[j]
                model.addConstr(w[j] >= t[j] - l_j, name=f"late_{j}")
                model.addConstr(w[j] >= e_j - t[j], name=f"early_{j}")

            # =========================================================
            # RESOLVER
            # =========================================================
            print(f"\nNúmero de variables:      {model.NumVars}")
            print(f"Número de restricciones:  {model.NumConstrs}")
            print(f"Variables binarias:       {model.NumBinVars}")
            print(f"TimeLimit: {time_limit}s | MIPGap: {mip_gap*100}%\n")

            model.optimize()

            # =========================================================
            # EXTRAER SOLUCIÓN
            # =========================================================
            feasible = [GRB.OPTIMAL, GRB.TIME_LIMIT, GRB.SUBOPTIMAL]
            if model.status in feasible and model.SolCount > 0:
                return _extract_solution(
                    model, y, z, x, t, w, data, penalty_alpha)
            else:
                print(f"\nNo se encontró solución factible. "
                      f"Status: {model.status}")
                return None

    except gp.GurobiError as e:
        print(f"Error de Gurobi: {e}")
        return None
    except Exception as e:
        print(f"Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return None


def _extract_solution(model, y, z, x, t, w, data, penalty_alpha):
    """Extrae y parsea la solución del modelo optimizado."""
    depots = data['depots']
    customers = data['customers']
    vehicles = data['vehicles']
    demand = data['demand']
    opening_cost = data['opening_cost']
    vehicle_cost = data['vehicle_cost']
    dist = data['dist']
    time_windows = data['time_windows']

    sol = {
        'obj_value': model.ObjVal,
        'mip_gap': model.MIPGap,
        'opened_depots': [],
        'routes': [],
        'cost_breakdown': {},
        'time_violations': [],
    }

    # Centros abiertos
    for i in depots:
        if y[i].X > 0.5:
            sol['opened_depots'].append(i)

    # Costos desglosados
    cost_opening = sum(opening_cost[i] for i in sol['opened_depots'])
    cost_vehicle = 0.0
    cost_transport = 0.0

    # Rutas por vehículo
    for (i, k, v) in vehicles:
        if z[i, k, v].X < 0.5:
            continue

        cost_vehicle += vehicle_cost[k]

        # Reconstruir la ruta siguiendo los arcos
        route = [i]
        current = i
        route_demand = 0
        route_dist = 0.0
        visited = set()

        while True:
            next_node = None
            for j in customers:
                if j not in visited and (i, k, v, current, j) in x:
                    if x[i, k, v, current, j].X > 0.5:
                        next_node = j
                        break
            if next_node is None:
                # Verificar retorno al depósito
                if (i, k, v, current, i) in x:
                    if x[i, k, v, current, i].X > 0.5:
                        route_dist += dist[(current, i)]
                        route.append(i)
                break

            route_dist += dist[(current, next_node)]
            route_demand += demand[next_node]
            route.append(next_node)
            visited.add(next_node)
            current = next_node

        cost_transport += route_dist

        sol['routes'].append({
            'depot': i,
            'vehicle_type': k,
            'vehicle_id': v,
            'route': route,
            'demand_served': route_demand,
            'distance': round(route_dist, 2),
        })

    # Penalizaciones
    cost_penalty = 0.0
    for j in customers:
        if w[j].X > 0.01:
            e_j, l_j = time_windows[j]
            sol['time_violations'].append({
                'customer': j,
                'arrival_time': round(t[j].X, 2),
                'window': (int(e_j), int(l_j)),
                'penalty': round(w[j].X, 2),
            })
            cost_penalty += w[j].X

    sol['cost_breakdown'] = {
        'apertura': round(cost_opening, 2),
        'vehiculos': round(cost_vehicle, 2),
        'transporte': round(cost_transport, 2),
        'penalizaciones': round(penalty_alpha * cost_penalty, 2),
        'total': round(model.ObjVal, 2),
    }

    return sol
