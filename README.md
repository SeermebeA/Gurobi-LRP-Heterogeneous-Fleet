# LRP — Localización-Ruteo con Flota Heterogénea

Modelo de optimización para la planificación integrada de localización de centros de distribución y diseño de rutas de distribución con flota heterogénea.

## 1. Planteamiento del Problema (LRP-HF-EC-STW)

El presente proyecto aborda una variante avanzada del clásico Problema de Ruteo de Vehículos (VRP), clasificada en la literatura de optimización combinatoria como un **Problema de Localización-Ruteo con Flota Heterogénea, Restricciones Ambientales y Ventanas de Tiempo Flexibles (LRP-HF-EC-STW)**.

El objetivo estratégico-táctico consiste en determinar simultáneamente:
1. **Decisión de Localización (Facility Location):** Selección óptima de un subconjunto de nodos operativos a partir de un conjunto de $4$ centros de distribución candidatos, equilibrando el costo fijo de apertura con la minimización de la distancia logística.
2. **Decisión de Asignación (Allocation):** Mapeo de $26$ nodos de demanda (clientes) hacia los depósitos habilitados, respetando la capacidad volumétrica agregada de las instalaciones.
3. **Decisión de Ruteo (Routing):** Diseño de la topología de circuitos de distribución empleando una flota heterogénea (vehículos *Tipo A* y *Tipo B*), caracterizada por capacidades de carga diferenciadas y costos operativos asimétricos.

### Restricciones Operativas y de Dominio
- **Políticas Ambientales Restrictivas:** Implementación de restricciones de acceso espacial; 6 nodos de demanda residen en zonas de baja emisión y su abastecimiento está estrictamente limitado a la flota de baja huella ecológica (vehículos *Tipo A*).
- **Ventanas de Tiempo Suaves (Soft Time Windows):** La dimensión temporal se introduce mediante intervalos de servicio permitidos. Se admite la violación de dichos umbrales (llegadas tempranas o tardías) sujeta a una función de penalización económica ponderada, linealizando el costo de oportunidad del nivel de servicio.
- **Eliminación de Subtours (MTZ):** Incorporación de las restricciones de Miller-Tucker-Zemlin con relajación continua adaptadas a la demanda para asegurar la conexidad estructural de los grafos generados.

---

## 2. Contexto del Negocio y Requerimientos

El proyecto responde a la necesidad de una empresa de logística urbana de rediseñar su red de distribución en una ciudad intermedia, buscando mitigar altos costos operativos y mejorar el nivel de servicio.

### Requerimientos Representativos
*   **Decisión Integrada:** Se deben tomar decisiones estratégicas (¿Qué centros abrir?) y tácticas (¿Cómo rutear?) de forma simultánea.
*   **Capacidad Limitada:** Tanto los centros de distribución como los vehículos poseen capacidades volumétricas finitas que no deben ser excedidas.
*   **Flota Heterogénea:** El sistema opera con vehículos **Tipo A** (flexibles, menor capacidad) y **Tipo B** (mayor capacidad, restricciones de acceso).
*   **Zonas de Baja Emisión:** Los clientes 7, 10, 15, 18, 22 y 27 están ubicados en zonas restringidas, por lo que el modelo debe garantizar que solo sean visitados por vehículos Tipo A.
*   **Nivel de Servicio:** El cumplimiento de las ventanas de tiempo es crítico. El modelo debe equilibrar el costo de ruteo con las penalizaciones por desvíos temporales.

## 3. Insumos y Datos del Problema

La carpeta `datos/` contiene la infraestructura de información necesaria para parametrizar el modelo MILP, aportando los siguientes componentes:

*   **`Centros_de_distribucion.csv`**: Define los costos fijos de apertura y la capacidad máxima de despacho para los 4 centros candidatos.
*   **`Coordenadas.csv`**: Proporciona la ubicación espacial ($x, y$) de depósitos y clientes para el cálculo de matrices de distancias euclidianas.
*   **`Demanda_de_clientes.csv`**: Especifica los requerimientos de carga (unidades) para cada uno de los 26 clientes.
*   **`Disponibilidad_de_vehiculos_por_centro.csv`**: Establece el número máximo de vehículos Tipo A y Tipo B asignados a cada instalación.
*   **`Tipos_de_vehiculos.csv`**: Contiene la capacidad de carga y el costo operativo fijo por el uso de cada tipo de vehículo.
*   **`Ventanas_de_tiempo.csv`**: Define los intervalos de tiempo permitidos para el inicio del servicio en cada nodo cliente.

---

## 4. Jerarquía y Estructura del Proyecto

A continuación se detalla la organización de los archivos que conforman la solución:

```text
.
├── src/                        # Núcleo de lógica y optimización
│   ├── main.py                 # Pipeline principal: coordina la carga, resolución y reporte.
│   ├── model_lrp.py            # Formulación MILP del modelo LRP (Variables, FO y Restricciones).
│   ├── data_loader.py          # Lógica de ingesta y validación de archivos CSV.
│   ├── visualizer.py           # Utilidades para graficar redes de distribución y costos.
│   └── plot_convergence.py     # Script para parsear logs de Gurobi y graficar convergencia.
├── datos/                      # Repositorio de información de entrada
│   ├── Centros_de_distribucion.csv            # Costos fijos y capacidades de CDs.
│   ├── Coordenadas.csv                        # Ubicación espacial de todos los nodos.
│   ├── Demanda_de_clientes.csv                # Requerimientos de carga por cliente.
│   ├── Disponibilidad_de_vehiculos_por_centro.csv # Flota asignada a cada depósito.
│   ├── Tipos_de_vehiculos.csv                 # Capacidades y costos por tipo de flota.
│   ├── Ventanas_de_tiempo.csv                 # Horarios de atención permitidos.
│   └── context.txt                            # Documento de requerimientos del negocio.
├── results/                    # Salidas y evidencias del modelo
│   ├── *_solucion_lrp_red.png  # Visualización de la topología y rutas óptimas.
│   ├── *_desglose_costos.png   # Gráficos de composición del costo total.
│   ├── *_consola_convergencia.png # Curvas de evolución de cotas (Incumbent/Bound).
│   └── *_consola.txt           # Logs históricos de la ejecución del solver Gurobi.
├── Taller3_Localizacion_Parte2.tex # Fuente del informe académico final.
├── requirements.txt            # Especificación de librerías y versiones.
├── README.md                   # Documentación principal del proyecto.
└── .gitignore                  # Definición de archivos excluidos de control de versiones.
```

## 5. Configuración Inicial

1. **Crear el entorno virtual:**
   ```bash
   python -m venv venv
   ```

2. **Activar el entorno virtual:**
   - En macOS / Linux:
     ```bash
     source venv/bin/activate
     ```
   - En Windows:
     ```cmd
     venv\Scripts\activate
     ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar el modelo principal:**
   ```bash
   python src/main.py
   ```

## 6. Formulación Matemática

### Función Objetivo
Minimizar: **Costos de apertura** + **Costos de vehículos** + **Costos de transporte** + **Penalizaciones por ventanas de tiempo**

### Variables de Decisión
- `y_i` ∈ {0,1}: Apertura del centro i
- `x_{m,n}^{i,k,v}` ∈ {0,1}: Arco (m→n) usado por vehículo (i,k,v)
- `z_{i,k,v}` ∈ {0,1}: Uso del vehículo v tipo k del centro i
- `t_j` ≥ 0: Tiempo de llegada al cliente j
- `w_j` ≥ 0: Penalización por incumplimiento de ventana

### Restricciones Clave
1. Cada cliente visitado exactamente una vez
2. Conservación de flujo en todos los nodos
3. Rutas inician y terminan en su centro de distribución
4. Capacidad de vehículos y centros respetada
5. Clientes en zona restringida solo atendidos por Tipo A
6. Eliminación de subtours (MTZ)
7. Ventanas de tiempo con penalización suave

## 7. Tecnologías
- **Gurobi Optimizer** (v13.0.1) — Solver MIP
- **Python 3.10+** — Lenguaje de implementación
- **Pandas / NumPy** — Procesamiento de datos
- **Matplotlib** — Visualización

---

## 8. Análisis Comparativo y Resultados Multitemporales

Para evaluar la escalabilidad del modelo y la dinámica de convergencia del algoritmo *Branch-and-Cut*, se realizaron tres experimentos con límites de tiempo diferenciados. Los resultados evidencian la complejidad NP-Hard del problema y la capacidad del solver para mejorar la cota superior mediante una exploración más profunda del árbol de decisión.

### Resumen de Desempeño Computacional
| T. Límite | Costo Total (Incumbent) | Cota Inferior (BestBound) | MIP Gap | Nodos Explorados |
| :--- | :--- | :--- | :--- | :--- |
| **300 s (5 min)** | $1,823.98 | $919.49 | 49.59% | 3,987 |
| **2000 s (33 min)** | $1,804.15 | $979.45 | 45.71% | 52,270 |
| **3000 s (50 min)** | $1,795.02 | $999.19 | 44.33% | 115,521 |

### Hallazgos Estratégicos
1.  **Estabilidad de la Localización:** En todos los escenarios, la apertura de los **Centros 3 y 4** se mantuvo como la decisión óptima. Esta robustez estructural indica que la configuración de la red central es independiente del refinamiento local de las rutas.
2.  **Optimización de Flota Heterogénea:** El incremento en el tiempo de búsqueda permitió una reducción del 1.6% en el costo total, logrando una mejor orquestación de la flota Tipo B para capturar economías de escala.
3.  **Excelencia Operativa:** Se logró un cumplimiento del 100% en las ventanas de tiempo y restricciones ambientales (\$0.00 de penalización), validando la alta calidad de las soluciones heurísticas encontradas por Gurobi en etapas tempranas.

## 9. Herramientas de Visualización y Convergencia

Se ha incluido un script especializado para el análisis de la brecha de optimalidad en escala logarítmica:

```bash
# Genera gráficas comparativas de convergencia (Incumbent vs BestBound)
python src/plot_convergence.py
```

Los reportes visuales consolidados (redes, costos y curvas) se encuentran disponibles en la carpeta `results/` bajo los prefijos de tiempo correspondientes.

## 10. Conclusión Académica Final

La formulación matemática del modelo LRP-HF-EC-STW captura con rigor el *trade-off* clásico de la logística integral: el balance de Pareto entre los costos intensivos en capital y los variables operativos. El análisis multitemporal concluye que mientras la configuración estratégica de la red se define con celeridad, la optimización táctica y el cierre del *MIP Gap* requieren un esfuerzo computacional exponencial. La solución final de **$1,795.02** proyecta un estado de alta eficiencia operativa, rigurosamente factible y alineado con los estándares de excelencia requeridos para la logística urbana moderna.

---
**Presentado por:** Sergio Ernesto Mesa Bernal  
**Curso:** Modelos de Optimización Avanzada  
**Universidad:** Pontificia Universidad Javeriana
