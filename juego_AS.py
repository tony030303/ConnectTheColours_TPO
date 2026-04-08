import random
import sys
import math
import copy

"""
Connect the Colours - PART 1 (Annealing Simulated)
Autores:
- Davor Kissner
- Paula Coronel
- Antonio Sarmiento
"""
#- Representación 
class Color:
    def __init__(self,nombre,pos_inicial,pos_final,camino,checkpoints):
        """Inicializa cada Color del juego, es creado por el EstadoJuego."""
        self.nombre = nombre
        self.pos_inicial = pos_inicial
        self.pos_final = pos_final
        self.completo = False
        self.camino = camino
        self.checkpoints = checkpoints
        self.checkpoints_visitados = [] #checkpoints visitados (para evitar volver al mismo objetivo)
    
    def actualizar_checkpoint(self, pos):
        """Actualiza aquellos checkpoints que ya no interesan porque están ocupados."""

        if pos in self.checkpoints:
            if pos not in self.checkpoints_visitados:
                #agregamos en caso de que haya más de un mismo color.
                self.checkpoints_visitados.append(pos)    
    
    def actualizar_camino(self, pos):
        """Actualiza el camino dada una posicion."""
        self.camino.append(pos)
        # Actualiza la variable completo para saber si el color ya se completo
        self.completo =  self.camino[-1] == self.pos_final 
        
    def get_pos_inicial(self):
        return self.pos_inicial
    
    def get_pos_actual(self):
        return self.camino[-1]
    
    def get_pos_final(self):
        return self.pos_final
    
    def get_camino(self):
        return self.camino
    
    def get_nombre(self):
        return self.nombre
    
    def get_completo(self):
        return self.completo
    
    def get_checkpoints(self):
        return self.checkpoints

    def get_checkpoints_visitados(self):
        return self.checkpoints_visitados
    
    def obtener_objetivo(self):
        """Obtiene el objetivo (en caso de que exista un checkpoint no visitado, será prioridad)"""
        objetivo = self.pos_final #guardamos en caso de que no exista un checkpoint.
        for checkpoint in self.checkpoints:
            if checkpoint not in self.checkpoints_visitados:
                objetivo = checkpoint #actualizo el objetivo ya que hay un checkpoint disponible.
                break
        return objetivo   
    
    
    def costo_color(self):
        """ Función que calcula el costo del color, desde la ultima posicion pasando por cada checkpoint hasta la posicion final."""
        costo = 0
        if not self.completo:
            pos_actual = self.camino[-1] #extraigo la pos actual del camino para el color

             # checkpoints pendientes (en orden)
            pendientes = []
            for checkpoint in self.checkpoints:
                if checkpoint not in self.checkpoints_visitados:
                    pendientes.append(checkpoint)
                
            # vamos acumulando distancias encadenadas

            for checkpoint in pendientes:
                costo += heuristica(pos_actual[0], pos_actual[1], checkpoint[0], checkpoint[1])
                pos_actual = checkpoint  # guardamos la posicion del ultimpo checkpoint

            costo += heuristica(pos_actual[0], pos_actual[1], self.pos_final[0], self.pos_final[1])

        return costo
    
    def retroceder_camino(self):
        """ Retrocede el camino si es que se puede, no se puede cuando no se realizo ningun movimiento."""
        pos_a_borrar = self.camino[-1] 

        if len(self.camino) > 1: # el inicio no se puede borrar
            self.camino.pop() # Eliminamos la última coordenada

            if pos_a_borrar in self.checkpoints_visitados:
                self.checkpoints_visitados.remove(pos_a_borrar)

#Estado del juego:  
class EstadoJuego:
    def __init__(self,filas,altura,ancho,acciones,colores_validos,checkpoints):
        """Inicialización de un Estado del juego."""
        
        #Información base (se guarda a partir del estado inicial)
        self.altura = altura
        self.ancho = ancho
        self.acciones = acciones # (arriba,abajo,izquierda,derecha)
        self.checkpoints = checkpoints # ej = { 'color': [(x1, y1), (x2, y2), ...], ... }
        self.bloqueados = self._extraer_bloqueados(filas) #celdas con 'X'
        self.verticales = self._extraer_verticales(filas) #celdas con 'V'
        self.horizontales = self._extraer_horizontales(filas) #celdas con 'H'
        self.colores_validos = colores_validos
        self.colores = self._extraer_colores(filas) #celdas con '0-9' / 'a-e' colores = { 0: {'inicio': (x1,y1)}, 'fin': (x2,y2), ...}
        
        #lista que guarda posiciones finales de cada color (para validaciones futuras)
        self.posiciones_finales = self._extraer_posiciones_finales()

        #lista que guarda posiciones de los checkpoints y su pertenencia a cada color.
        self.posiciones_checkpoints = {}
        for color, lista in self.checkpoints.items():
            for pos in lista:
                self.posiciones_checkpoints[pos] = color
        
        #Información que se va a ir completando para los siguientes estados:
        self.celdas_ocupadas = set() #celdas que están en caminos
        
        self.actualizar_ocupadas() #actualizamos las celdas que ya vienen ocupadas
    
    #Métodos internos
    def _extraer_bloqueados(self,filas):
        """Recorre caracterxcaracter, guardando la pos de los bloques restringidos"""
        bloqueados_set = set()
        for nro_fila,contenido in filas.items():
            for nro_col, bloque in enumerate(contenido):
                if bloque == 'X':
                    bloqueados_set.add((nro_col,nro_fila))
        return bloqueados_set               
                   
    def _extraer_verticales(self,filas):
        """Recorre caracterxcaracter, guardando la pos de los bloques verticales"""
        verticales_set = set()
        for nro_fila,contenido in filas.items():
            for nro_col, bloque in enumerate(contenido):
                if bloque == 'V' or bloque == 'v':
                    verticales_set.add((nro_col,nro_fila))    
        return verticales_set
    
    def _extraer_horizontales(self,filas):
        """Recorre caracterxcaracter, guardando la pos de los bloques horizontales"""
        horizontales_set = set()
        for nro_fila,contenido in filas.items():
            for nro_col, bloque in enumerate(contenido):
                if bloque == 'H' or bloque == 'h':
                    horizontales_set.add((nro_col,nro_fila))    
        return horizontales_set
    
    def _extraer_colores(self,filas):
        """Recorre caracterxcaracter, guardando la pos inicial,final de los bloques colores"""    
        colores_bloques = {}
        colores = []
        
        for nro_fila, contenido in filas.items():
            for nro_col, nombre_color in enumerate(contenido):
                if nombre_color in self.colores_validos:
                    if nombre_color not in colores_bloques:
                        colores_bloques[nombre_color] = [] #puesto que hay dos bloques para cada color.
                    
                    colores_bloques[nombre_color].append((nro_col,nro_fila))
        

        #luego, identificamos cuál es la pos inicial y cuál es la final para cada color.
        #(la primera que guardemos, será donde empezarán los caminos de cada color)
        for color, posiciones in colores_bloques.items():
            checkpoints_color = self.checkpoints.get(color, [])
            colores.append(Color(color,posiciones[0],posiciones[1],[posiciones[0]],checkpoints_color))
            
        return colores 
    
    def _extraer_posiciones_finales(self):
        """Extrae las posiciones finales de todos los colores del tablero"""
        posiciones_finales = {}
        for color in self.colores:
            nombre = color.get_nombre()
            pos_final = color.get_pos_final()
            posiciones_finales[pos_final] = nombre
        return posiciones_finales
                                                         
    #Métodos públicos:
    def copiar_estado(self):
        """Copia el estado para futuros sucesores
        (para que ninguna estructura tenga la misma referencia que la original)
        """
        return copy.deepcopy(self)
    
    def actualizar_ocupadas(self):
        """Actualiza aquellas celdas que están ocupadas (es decir, que estan en caminos)
        la idea es que evitemos pasar de nuevo
        """
        self.celdas_ocupadas = set()
        for color in self.colores:
            for pos in color.get_camino():
                self.celdas_ocupadas.add(pos)

    def mov_valido(self, pos, mov,color_actual):
        """ En base a la posición futura en el tablero, junto a su acción elegida (mov) y el color que posee
            determina si es una pos válida para generar un nodo vecino.
        """
        x, y = pos
        es_valido = True
        
        # fuera del tablero
        if not (0 <= x < self.ancho and 0 <= y < self.altura):
            es_valido = False

        # bloqueado
        if pos in self.bloqueados:
            es_valido = False

        # ocupado
        if pos in self.celdas_ocupadas:
            es_valido = False

        # solo se puede vertical
        if pos in self.verticales:
            if mov not in ['arriba', 'abajo']:
                es_valido = False
            
        # solo se puede horizontal
        if pos in self.horizontales:
            if mov not in ['izquierda', 'derecha']:
                es_valido = False


        #obtengo el objetivo del color (para comprobaciones más abajo)    
        objetivo = color_actual.obtener_objetivo()
        
        #evitar entrar a un color 'final' incorrecto
        if pos in self.posiciones_finales:
            color_destino = self.posiciones_finales[pos]
            
            #si no es el mismo color está prohibido.
            if color_destino != color_actual.get_nombre():
                es_valido = False
            
            #si es mi color pero no corresponde aún
            #porque x ejemplo tiene: Un Checkpoint pendiente
            #tambien está prohibido
            if pos != objetivo:
                es_valido = False
        
        if pos in self.posiciones_checkpoints:
            color_cp = self.posiciones_checkpoints[pos]
            # evitar entrar en checkpoints de otro color
            if color_cp != color_actual.get_nombre():
                es_valido = False
            else:
                # o checkpoint propio pero que no es objetivo por ahora
                # (ya que puede haber más de un checkpoint para un mismo color)
                if pos != objetivo:
                    es_valido = False           

        return es_valido

    def generar_acciones_posibles(self):
        """Función que dado un estado, genera todas las acciones posibles desde ese estado"""
        acciones = {}
        for color in self.colores:
            movs_validos = []
            ultima_pos = color.get_pos_actual()

            #si es un bloque vertical, las acciones se restringen
            if ultima_pos in self.verticales:
                for m in self.acciones:
                    if m[0] in ['arriba','abajo']:
                        movs_validos.append(m)
            #idem pero para horizontal                
            elif ultima_pos in self.horizontales:    
                for m in self.acciones:
                    if m[0] in ['izquierda','derecha']:
                        movs_validos.append(m)
            else:
                movs_validos = self.acciones #si no es una celda V/H, todas las acciones son posibles.     
            
            acciones[color] = []
            for mov, (dx, dy) in movs_validos:
                nueva_pos = (ultima_pos[0] + dx, ultima_pos[1] + dy)

               #evalua si el movimiento es válido (dependiendo su posición, color)
                if self.mov_valido(nueva_pos, mov, color):
                    # si lo es, lo agrego a acciones
                    acciones[color].append((mov, nueva_pos))

        return acciones
    
    def generar_estado(self, accion):
        """Función que dado un estado y una accion, returna un nuevo estado al realizar una determinada accion"""
        # accion = (color, movimiento, nueva_pos)
        color, movimiento, nueva_pos = accion
        nuevo_estado = self.copiar_estado()
        color_nombre = color.get_nombre()
        color_nuevo = next(c for c in nuevo_estado.colores if c.get_nombre() == color_nombre)
        color_nuevo.actualizar_camino(nueva_pos)
        color_nuevo.actualizar_checkpoint(nueva_pos)
        nuevo_estado.actualizar_ocupadas()
        
        return nuevo_estado
        
    def generar_todos_los_vecinos(self):
        """Genera todos los vecinos de un nodo en base a los movimientos disponibles del estado."""
        vecinos = []

        acciones = self.generar_acciones_posibles()
        for color, acciones_color in acciones.items():
            for (mov, nueva_pos) in acciones_color:
                vecino = self.generar_estado((color, mov, nueva_pos))
                vecinos.append(vecino)
            
        return vecinos

    
    def generar_vecino_pasado(self, color):
        """Genera un estado que representa el paso previo del color indicado."""
        anterior = None

        if color in self.colores:
            anterior = self.copiar_estado()
            color_nuevo = next(c for c in anterior.colores if c.get_nombre() == color.get_nombre())
            
            # Aplicamos el retroceso
            color_nuevo.retroceder_camino()

            # Recalculamos las celdas ocupadas con el camino más corto
            anterior.actualizar_ocupadas()
            
        return anterior # No se puede retroceder más
        
                        
    def calcular_costo_estado(self):
        """ Calcula costo estado a través de la siguiente heuristica:
            La suma de las distancias a todos los objetivos para cada color del tablero.
        """
        costo = 0

        for color in self.colores:
            costo += color.costo_color()

        return costo

def vecino_aleatorio(estado):
    """Metodo que encuentra un vecino, donde cicla hasta encontrar un movimiento válido o agotar intentos."""
    # obtenemos los colores que no estan completos 
    colores_incompletos = [
        color for color in estado.colores
        if not color.get_completo()
    ]
    if not colores_incompletos:
        return None

    # creamos todas las combinaciones posibles de color y movimiento
    opciones_totales = []
    acciones_con_retroceso = estado.acciones + [('retroceder', None)] 
    
    for c in colores_incompletos:
        for mov, vector in acciones_con_retroceso:
            opciones_totales.append((c, mov, vector))

    # mezclamos la lista completa una sola vez
    random.shuffle(opciones_totales)

    # recorremos la lista: el primero que sea válido se devuelve
    for color, movimiento, vector in opciones_totales:
        
        if movimiento == 'retroceder':
            nuevo_estado = estado.generar_vecino_pasado(color)
            if nuevo_estado is not None:
                return nuevo_estado
        else:
            ultima_pos = color.get_pos_actual()
            dx, dy = vector
            nueva_pos = (ultima_pos[0] + dx, ultima_pos[1] + dy)
            se_puede = True

            #si es un bloque vertical, las acciones se restringen
            if ultima_pos in estado.verticales:
                if movimiento[0] not in ['arriba','abajo']: 
                    se_puede = False
            #idem pero para horizontal                
            elif ultima_pos in estado.horizontales:
                if movimiento[0] not in ['izquierda','derecha']:
                    se_puede = False
            

            if se_puede and estado.mov_valido(nueva_pos, movimiento, color):
                nuevo_estado = estado.generar_estado((color, movimiento, nueva_pos))
                return nuevo_estado

    return None
        
#Función heuristica (para el costo):
def heuristica(x1,y1,x2,y2):
    """Determina la distancia entre dos puntos (distancia Manhattan)"""
    return abs(x1 - x2) + abs(y1 - y2)

def funcion_temperatura(t):
    temperatura_inicial = 100
    alfa = 0.9 # usar entre 0.8 y 0.99
    return temperatura_inicial * (alfa ** t)

def templado_simulado(inicial):
    """ Función para Algoritmo Annealing Simulated"""
    actual = inicial
    costo_actual = actual.calcular_costo_estado()
    for t in range(1,1000):
        #print(f"  ---------------------------------------------------------------")
        
        temperatura = funcion_temperatura(t)
        print(f"  temperatura = {temperatura}", file=sys.stderr)
        if temperatura <= 0.01 :
            return actual
        intentos = 0
        vecino = None
        while vecino == None and intentos < 50: 
            vecino = vecino_aleatorio(actual)
            intentos += 1

        if vecino is None: continue

        #print(f"  Vecino aleatorio = {vecino}")
        costo_vecino = vecino.calcular_costo_estado()
        #print(f"  costo_vecino = {costo_vecino}")
        #print(f"  costo_actual = {costo_actual}")
        deltaE = costo_vecino - costo_actual
        #print(f"  deltaE = {deltaE}")
        if deltaE < 0 : 
            # si el costo bajo, nos quedamos con el vecino
            #print(f"  Mejor el vecino, ACTUAL = VECINO")
            actual = vecino
            costo_actual = costo_vecino
        else:
            probabilidad = math.exp(-deltaE / temperatura)
            if random.random() < probabilidad:
                #print(f"  ALEATORIO, ACTUAL = VECINO")
                actual = vecino
                costo_actual = costo_vecino
        #caminos_debug = {c.get_nombre(): c.get_camino() for c in actual.colores}
        #print(f"Estado actual: {caminos_debug}", file=sys.stderr)
    return actual
    
def generar_movimientos(resultado):
    movimientos = []
    """Permite que se pueda visualizar el paso-paso del juego habiendo aplicado
    algun algoritmo (Hill Climbing - Annealing Simulated)"""
    for color in resultado.colores:
        camino = color.get_camino()
        nombre = color.get_nombre()
        for i in range(len(camino) - 1):
            x1, y1 = camino[i]
            x2, y2 = camino[i+1]
            movimientos.append((x1, y1, x2, y2, nombre))
    
    return movimientos

#acciones totales posibles
acciones = [
    ('arriba', (0, -1)),
    ('abajo', (0, 1)),
    ('izquierda', (-1, 0)),
    ('derecha', (1, 0)),
]

#estructuras
filas = {}
checkpoints = {}

colores_validos = ['0','1','2','3','4','5','6','7','8','9','a','b','c','d','e']

# leer tamaño del tablero
altura, ancho = [int(i) for i in input().split()]

# leer tablero
for i in range(altura):
    filaCompleta = input()
    filas[i] = filaCompleta
    
# leer y almacenar checkpoints
cant_checkpoints = int(input())

for i in range(cant_checkpoints):
    inputs = input().split()
    col = int(inputs[0])
    fila = int(inputs[1])
    color = inputs[2]

    if color not in checkpoints:
        checkpoints[color] = []

    checkpoints[color].append((col, fila))


# Estado inicial
inicial = EstadoJuego(filas,altura,ancho,acciones,colores_validos,checkpoints)

# ejecutar algoritmo
resultado = templado_simulado(inicial)

# generar movimientos
movimientos = generar_movimientos(resultado)

# muestra todos los movimientos
i = 0
if movimientos:
    for m in movimientos:
        print(f"{m[0]} {m[1]} {m[2]} {m[3]} {m[4]}", flush=True)
else:
    print("No se encontró solución", file=sys.stderr)