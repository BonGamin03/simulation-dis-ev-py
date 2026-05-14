import random
import math

# Generacion de variables aleatorias 

def tti_exponencial(lam_minutos):
    """
    TTI para Distribución Exponencial.
    F(x) = 1 - e^(-x / lambda)  =>  X = -lambda * ln(1 - U)
    """
    u = random.random()
    return -lam_minutos * math.log(1 - u)

def tti_normal(media, desviacion):
    """
    TTI para Distribución Normal usando el método Box-Muller debido a que la distribucion de la normal no tiene inversa 
    """
    u1 = random.random()
    u2 = random.random()
    z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return media + z0 * desviacion

def tti_discreta_servicios():
    """
    TTI para la variable discreta del tipo de servicio requerido.
    1: Reparación garantía (0.45)      -> Acumulada: 0.45
    2: Reparación fuera garantía (0.25)-> Acumulada: 0.70
    3: Cambio de equipo (0.10)         -> Acumulada: 0.80
    4: Venta equipos reparados (0.20)  -> Acumulada: 1.00
    """
    u = random.random()
    if u < 0.45:
        return 1
    elif u < 0.70:
        return 2
    elif u < 0.80:
        return 3
    else:
        return 4

# Precios asociados a cada servicio
PRECIOS = {1: 0, 2: 350, 3: 500, 4: 750}

class Cliente:
    def __init__(self, id_cliente, tiempo_arribo):
        self.id = id_cliente
        self.tiempo_arribo = tiempo_arribo
        self.tipo_servicio = tti_discreta_servicios()
        self.ganancia = PRECIOS[self.tipo_servicio]

class SimulacionHappyComputing:
    def __init__(self, duracion_jornada=480): # 8h por defecto
        self.duracion_jornada = duracion_jornada
        
      
        self.tiempo_actual = 0.0
        self.lef = []  # Lista de tuplas: (tiempo, tipo_evento, entidad)
        
       
        self.vendedores = [0.0, 0.0]                         
        self.tecnicos_comunes = [0.0, 0.0, 0.0]               
        self.tecnico_especializado = [0.0]                
        
        # Colas de espera
        self.cola_vendedores = []   
        self.cola_reparaciones = []
        self.cola_cambios = []     
        
        # Contadores totales 
        self.ganancia_total = 0.0
        self.total_clientes_atendidos = 0

    def agendar_evento(self, tiempo, tipo, entidad=None):
        """Inserta un evento en la LEF de forma ordenada por tiempo."""
        self.lef.append((tiempo, tipo, entidad))
        self.lef.sort(key=lambda x: x[0])

    def ejecutar(self):
        # Primer arribo de cliente
        primer_arribo = tti_exponencial(20)
        if primer_arribo < self.duracion_jornada:
            self.agendar_evento(primer_arribo, "ARRIBO", Cliente(1, primer_arribo))
        
        # Bucle principal de simulación
        while self.lef and self.tiempo_actual < self.duracion_jornada:
            tiempo_evento, tipo_evento, entidad = self.lef.pop(0)
            self.tiempo_actual = tiempo_evento
            
            if self.tiempo_actual > self.duracion_jornada:
                break
                
            if tipo_evento == "ARRIBO":
                self.manejar_arribo(entidad)
            elif tipo_evento == "FIN_VENDEDOR":
                self.manejar_fin_vendedor(entidad)
            elif tipo_evento == "FIN_TECNICO":
                self.manejar_fin_tecnico(entidad)

        return self.total_clientes_atendidos , self.ganancia_total


    def manejar_arribo(self, cliente):
        self.total_clientes_atendidos += 1
        
        # Programar el próximo arribo de manera independiente
        proximo_arribo = self.tiempo_actual + tti_exponencial(20)
        if proximo_arribo < self.duracion_jornada:
            self.agendar_evento(proximo_arribo, "ARRIBO", Cliente(self.total_clientes_atendidos + 1, proximo_arribo))
        
        
        vendedor_libre = self.buscar_servidor_libre(self.vendedores)
        
        if vendedor_libre != -1:
            # Ocupar vendedor inmediatamente
            duracion_atencion = tti_normal(5, 2)
           
           # Asegurar que la duración no sea negativa o demasiado corta
            duracion_atencion = max(0.1, duracion_atencion) 
            
            self.vendedores[vendedor_libre] = self.tiempo_actual + duracion_atencion
            self.agendar_evento(self.tiempo_actual + duracion_atencion, "FIN_VENDEDOR", cliente)
        else:
            
            self.cola_vendedores.append(cliente)

    def manejar_fin_vendedor(self, cliente):

        self.ganancia_total += cliente.ganancia
        
        # Liberar al vendedor actual permitiendo atender al siguiente de la cola
        for i, fin_tiempo in enumerate(self.vendedores):
            if fin_tiempo <= self.tiempo_actual:
                if self.cola_vendedores:
                    siguiente_cliente = self.cola_vendedores.pop(0)
                    duracion = max(0.1, tti_normal(5, 2))
                    self.vendedores[i] = self.tiempo_actual + duracion
                    self.agendar_evento(self.tiempo_actual + duracion, "FIN_VENDEDOR", siguiente_cliente)
                break

        # Pasar el cliente actual a la fase de Técnicos según su requerimiento
        if cliente.tipo_servicio in [1, 2]: # Reparaciones
            self.cola_reparaciones.append(cliente)
            self.intentar_asignar_tecnico()
        elif cliente.tipo_servicio == 3: # Cambio de equipo
            self.cola_cambios.append(cliente)
            self.intentar_asignar_tecnico()
        else:
            # Servicio 4 (Venta de equipos reparados)
            pass

    def intentar_asignar_tecnico(self):
        """
        Lógica de asignación y prioridad de la segunda etapa en serie.
        """

        if self.cola_cambios:
            idx_esp = self.buscar_servidor_libre(self.tecnico_especializado)
            if idx_esp != -1:
                cliente = self.cola_cambios.pop(0)
                duracion = tti_exponencial(15) # Especializado tarda 15 min en cambios
                self.tecnico_especializado[idx_esp] = self.tiempo_actual + duracion
                self.agendar_evento(self.tiempo_actual + duracion, "FIN_TECNICO", ("ESP", cliente))
                return

        if self.cola_reparaciones:
            idx_comun = self.buscar_servidor_libre(self.tecnicos_comunes)
            if idx_comun != -1:
                cliente = self.cola_reparaciones.pop(0)
                duracion = tti_exponencial(20) # Común tarda 20 min en reparaciones
                self.tecnicos_comunes[idx_comun] = self.tiempo_actual + duracion
                self.agendar_evento(self.tiempo_actual + duracion, "FIN_TECNICO", ("COMUN", idx_comun, cliente))
                return
            
            # Si los comunes están llenos, vemos si el especializado puede absorber la reparación
            # Condición estricta: NO debe haber nadie esperando cambios en cola
            if not self.cola_cambios:
                idx_esp = self.buscar_servidor_libre(self.tecnico_especializado)
                if idx_esp != -1:
                    cliente = self.cola_reparaciones.pop(0)
                    duracion = tti_exponencial(20) # Asumimos que hereda los 20 min para reparaciones genéricas
                    self.tecnico_especializado[idx_esp] = self.tiempo_actual + duracion
                    self.agendar_evento(self.tiempo_actual + duracion, "FIN_TECNICO", ("ESP", cliente))
                    return

    def manejar_fin_tecnico(self, datos_tecnico):
        tipo_tec = datos_tecnico[0]
        
        if tipo_tec == "COMUN":
            _, idx_comun, cliente = datos_tecnico
            self.tecnicos_comunes[idx_comun] = 0.0
        else: # Especializado
            _, cliente = datos_tecnico
            self.tecnico_especializado[0] = 0.0
            
        # Al liberarse cualquier recurso técnico, re-evaluamos las colas de la segunda etapa
        self.intentar_asignar_tecnico()

    
    def buscar_servidor_libre(self, lista_servidores):
        """Devuelve el índice del primer servidor libre (tiempo de liberación <= actual)"""
        for i, fin_tiempo in enumerate(lista_servidores):
            if fin_tiempo <= self.tiempo_actual:
                return i
        return -1
    
if __name__ == "__main__":
        
        clientes_totales = 0
        ganancias_totales = 0
        total_simulaciones = 1000000
        
        for i in range(1,total_simulaciones):
            taller = SimulacionHappyComputing(duracion_jornada=480)
            clientes , ganancia = taller.ejecutar()
            clientes_totales += clientes
            ganancias_totales += ganancia
            

        print("Resultados después de 1000000 simulaciones:")
        print(f"Promedio de clientes atendidos: {int(clientes_totales/total_simulaciones)}")
        print(f"Promedio de ganancia total: ${int(ganancias_totales/total_simulaciones)}")
