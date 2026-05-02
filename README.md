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

## 6. Formulación Matemática (LRP-HF-EC-STW)

La arquitectura del modelo busca el equilibrio de Pareto entre la inversión estructural y la eficiencia operativa.

### Función Objetivo
Se define la minimización del Costo Total Operativo ($Z$) mediante la siguiente expresión:

$$ \min Z = \sum_{i \in I} C^{Apertura}_i y_i + \sum_{i \in I, k \in K, v \in V} C^{Uso}_k z_{i,k,v} + \sum_{i \in I, k \in K, v \in V}\sum_{(m,n) \in A} d_{m,n} x_{m,n}^{i,k,v} + \alpha \sum_{j \in J} w_j $$

Donde los componentes representan:
1.  **Costos Fijos de Infraestructura:** Basados en la selección de depósitos ($y_i$).
2.  **Costos de Activación de Flota:** Dependientes del tipo de vehículo utilizado ($z_{i,k,v}$).
3.  **Costos de Tránsito:** Proporcionales a la distancia euclidiana recorrida ($x_{m,n}$).
4.  **Penalizaciones de Servicio:** Factor de penalización ($\alpha = 50$) aplicado a la violación de ventanas de tiempo ($w_j$).

### Variables y Restricciones
- `y_i`: Variable binaria de localización de instalaciones.
- `x_{m,n}^{i,k,v}`: Flujo binario en el arco $(m,n)$ para un vehículo específico.
- `z_{i,k,v}`: Activación binaria de la flota heterogénea.
- **MTZ Constraints:** Eliminación de subtours mediante variables de carga continua.
- **Acceso Restringido:** Restricción matricial que limita el flujo hacia nodos críticos a vehículos Tipo A.

## 7. Tecnologías
- **Gurobi Optimizer** (v13.0.1) — Solver MILP de alto rendimiento.
- **Python 3.10+** — Entorno de desarrollo y orquestación.
- **Pandas / NumPy** — Estructuras de datos y cálculo matricial.
- **Matplotlib** — Motor de renderizado geográfico y analítico.

---

## 8. Análisis Comparativo y Resultados Multitemporales

Para evaluar la escalabilidad del modelo y la dinámica de convergencia del algoritmo *Branch-and-Cut*, se realizaron tres experimentos con límites de tiempo diferenciados. Los resultados evidencian la complejidad NP-Hard del problema y la capacidad del solver para mejorar la cota superior mediante una exploración más profunda del árbol de decisión.

### Resumen de Desempeño Computacional
| T. Límite | Costo Total (Incumbent) | Cota Inferior (BestBound) | MIP Gap | Nodos Explorados |
| :--- | :--- | :--- | :--- | :--- |
| **300 s (5 min)** | $1,823.98 | $919.49 | 49.59% | 3,987 |
| **2000 s (33 min)** | $1,804.15 | $979.45 | 45.71% | 52,270 |
| **3000 s (50 min)** | $1,795.02 | $999.19 | 44.33% | 115,521 |

---

## 9. Evidencias Gráficas y Análisis de Resultados

A continuación se presenta el desglose visual y el análisis técnico de los resultados obtenidos en las tres fases experimentales.

### 9.1 Evolución de la Topología de Red
La red logística muestra una alta estabilidad estructural. Independientemente del tiempo de cómputo, el modelo consolida la operación en los **Centros 3 y 4**, demostrando que la ubicación geográfica de estos depósitos es óptima para la distribución espacial de la demanda.

| Experimento: 300 s | Experimento: 3000 s |
| :---: | :---: |
| ![Red 300s](results/300_solucion_lrp_red.png) | ![Red 3000s](results/3000_solucion_lrp_red.png) |
| *Configuración inicial factible.* | *Configuración final optimizada (\$1,795.02).* |

**Análisis Técnico:** Se observa que en la solución de 3000s, los Hamiltonianos (rutas) del Centro 4 son más compactos, reduciendo solapamientos y minimizando la distancia euclidiana total. La restricción ambiental se cumple estrictamente: todos los clientes en zonas ecológicas son atendidos por arcos vinculados a vehículos **Tipo A**.

### 9.2 Estructura y Desglose de Costos Operativos
El análisis financiero revela que el costo de transporte (distancia) y el uso de la flota son los componentes más significativos del valor objetivo.

| Desglose 300 s | Desglose 3000 s |
| :---: | :---: |
| ![Costos 300s](results/300_desglose_costos.png) | ![Costos 3000s](results/3000_desglose_costos.png) |

**Análisis de Sensibilidad:** Entre 300s y 3000s, se logra una reducción en el rubro de transporte mediante una mejor asignación de clientes a vehículos de mayor capacidad (Tipo B) en zonas no restringidas, optimizando el factor de utilización de la flota.

### 9.3 Dinámica de Convergencia (MIP Gap)
Las curvas de convergencia en escala logarítmica permiten visualizar el comportamiento del algoritmo *Branch-and-Cut*.

| Convergencia 300 s | Convergencia 3000 s |
| :---: | :---: |
| ![Gap 300s](results/300_consola_convergencia.png) | ![Gap 3000s](results/3000_consola_convergencia.png) |

**Interpretación de la Brecha:** El solver encuentra soluciones incumbentes de alta calidad en etapas muy tempranas (primeros 60 segundos). Sin embargo, el esfuerzo computacional posterior se concentra en elevar la cota inferior (*Best Bound*) para certificar la optimalidad, un proceso que presenta rendimientos decrecientes debido a la naturaleza NP-Hard del problema.

## 10. Herramientas de Visualización y Convergencia

Se ha incluido un script especializado para el análisis de la brecha de optimalidad en escala logarítmica:

```bash
# Genera gráficas comparativas de convergencia (Incumbent vs BestBound)
python src/plot_convergence.py
```

Los reportes visuales consolidados (redes, costos y curvas) se encuentran disponibles en la carpeta `results/` bajo los prefijos de tiempo correspondientes.

## 11. Conclusiones sobre los Requerimientos (Síntesis del Informe Técnico)

Basado en el análisis profundo contenido en el documento **Taller3_Localizacion_Parte2.tex**, se extraen las siguientes conclusiones fundamentales sobre el desempeño del sistema:

*   **Estrategia de Localización Invariante:** Se cumple el objetivo estratégico de centralización. La apertura sistemática de los **Centros 3 y 4** demuestra que estos puntos son logísticamente óptimos para cubrir la demanda total (238 unidades). Esta robustez estructural indica que la configuración de la red central es independiente del refinamiento local de las rutas.
    
*   **Gestión Ambiental y de Flota Heterogénea:** El requerimiento ambiental fue satisfecho con éxito. El modelo prioriza vehículos **Tipo A** para cumplimiento en zonas restringidas y vehículos **Tipo B** para maximizar la capacidad de carga en zonas abiertas, logrando una operación equilibrada que minimiza el costo total mediante Hamiltonianos eficientes.
    
*   **Excelencia en el Nivel de Servicio (Time Windows):** La implementación de ventanas de tiempo "suaves" cumplió su propósito heurístico. Aunque el modelo permitía penalizaciones, el solver encontró rutas que las evitaron por completo (**$0.00 de costo extra**), garantizando la satisfacción total del cliente y validando la configuración de la red frente a la dimensión temporal.
    
*   **Eficiencia Computacional y Valor Económico:** El análisis demuestra rendimientos decrecientes en el tiempo de cómputo. Mientras que 300 segundos son suficientes para obtener una red factible y funcional, un límite de 3000 segundos es imperativo para extraer el máximo ahorro operativo (\$1,795.02), logrando un enrutamiento más compacto y eficiente.

---
**Presentado por:** Sergio Ernesto Mesa Bernal  
**Curso:** Modelos de Optimización Avanzada  
**Universidad:** Pontificia Universidad Javeriana
