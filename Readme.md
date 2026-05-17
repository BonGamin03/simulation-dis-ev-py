# Happy Computing — Simulación 
 
Simulación de eventos discretos para un taller de reparaciones electrónicas con una jornada laboral de 8 horas. Se estiman el promedio de clientes atendidos y la ganancia total promedio mediante **1.000.000 réplicas**.
 
---
 
## Modelo del sistema
 
El taller tiene tres tipos de empleados: **2 vendedores**, **3 técnicos comunes** y **1 técnico especializado**.

El flujo de atención sigue un **modelo de servidores en serie**: un cliente llega y es atendido primero por un vendedor, para que posteriormente, en caso de que lo requiera, sea atendido por un técnico:
 
```
ARRIBO → [ Vendedores ] → [ Técnicos ] → SALIDA
              Etapa 1          Etapa 2
```
 
Los servidores del mismo tipo operan como un  **modelo de servidores en paralelo**: un cliente toma el primer servidor disponible. Si todos están ocupados, ingresa a la cola correspondiente.
 
### Lógica de asignación en la Etapa 2
 
| Tipo de servicio | Quién lo atiende |
|---|---|
| Reparación (tipo 1 o 2) | Técnico común (cualquiera libre) |
| Cambio de equipo (tipo 3) | Técnico especializado |
| Venta de equipo reparado (tipo 4) | No requiere técnico |
 
El técnico especializado puede absorber reparaciones **solo si no hay clientes esperando cambio de equipo** en la cola.
 
---
 
## Generación de variables aleatorias — Transformada Inversa
 
Todas las variables aleatorias se generan a partir de uniformes `U ~ Uniform(0,1)` aplicando el **método de la transformada inversa**: dado que `U = F(X)`, se despeja `X = F⁻¹(U)`.
 
### Distribución Exponencial
Usada para los tiempos entre arribos (λ = 20 min) y tiempos de atención de técnicos (λ = 20 min reparaciones, λ = 15 min cambios).
 
La función de distribución acumulada es `F(x) = 1 - e^(-x/λ)`, por lo que su inversa es:
 
```
X = -λ · ln(1 - U)
```
 
### Distribución Normal
Usada para el tiempo de atención del vendedor `N(5 min, 2 min)`. Como la normal no tiene inversa analítica cerrada, se aplica el método **Box-Muller**, que transforma dos uniformes independientes en una variable normal estándar:
 
```
Z = √(-2·ln(U₁)) · cos(2π·U₂)
X = μ + Z·σ
```
 
### Variable Discreta (tipo de servicio)
La distribución discreta se invierte mediante acumulación de probabilidades:
 
| Rango de U | Servicio asignado | P |
|---|---|---|
| [0.00, 0.45) | Reparación garantía | 0.45 |
| [0.45, 0.70) | Reparación fuera garantía | 0.25 |
| [0.70, 0.80) | Cambio de equipo | 0.10 |
| [0.80, 1.00) | Venta equipo reparado | 0.20 |
 
---
 
## Ejecución
 
```bash
python happy_computing.py
```
 
Salida esperada (aprox.):
```
Resultados después de 1000000 simulaciones:
Promedio de clientes atendidos: XX
Promedio de ganancia total: $XXXXX
```