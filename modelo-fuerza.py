import sys

class DualOutput:
    def __init__(self, filepath):
        self.terminal = sys.stdout
        self.log = open(filepath, "w", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)

    def flush(self):
        self.terminal.flush()
        self.log.flush()

class PlanificadorFuerzaTrabajo:
    def __init__(self, requerimientos, costo_exceso=300, costo_fijo_contratacion=400, costo_var_contratacion=200, x0=0):
        # Parámetros del problema
        self.requerimientos = requerimientos
        self.costo_exceso = costo_exceso
        self.costo_fijo = costo_fijo_contratacion
        self.costo_var = costo_var_contratacion
        self.x0 = x0
        self.num_etapas = len(requerimientos)
        self.max_trabajadores = max(max(requerimientos), x0)
        self.f_optimo = {}          # Almacena (etapa, estado) (costo_min, decision_optima)
        self.tablas_etapas = {}     # Resultados de cada etapa para visualización

    def calcular_costo_etapa(self, x_prev, x_curr, req_curr):
        # Costo por exceso de personal
        costo_exceso = self.costo_exceso * (x_curr - req_curr)
        
        # Costo por contratación
        costo_contratacion = 0
        if x_curr > x_prev:
            costo_contratacion = self.costo_fijo + self.costo_var * (x_curr - x_prev)
            
        return costo_contratacion + costo_exceso

    def resolver(self):
        # Algoritmo de Programación Dinámica hacia atrás
        for n in range(self.num_etapas, 0, -1):
            req_curr = self.requerimientos[n - 1]
            
            # Determina estados posibles x_{n-1}
            if n == 1:
                estados_previos = [self.x0]
            else:
                req_prev = self.requerimientos[n - 2]
                estados_previos = list(range(req_prev, self.max_trabajadores + 1))
            
            # Decisiones posibles x_n
            decisiones = list(range(req_curr, self.max_trabajadores + 1))
            
            self.tablas_etapas[n] = {}
            for x_prev in estados_previos:
                self.tablas_etapas[n][x_prev] = {}
                mejor_costo = float('inf')
                mejor_decision = None
                
                for x_curr in decisiones:
                    costo_etapa = self.calcular_costo_etapa(x_prev, x_curr, req_curr)
                    costo_futuro = 0
                    if n < self.num_etapas:
                        costo_futuro = self.f_optimo[(n + 1, x_curr)][0]
                    
                    costo_total = costo_etapa + costo_futuro
                    self.tablas_etapas[n][x_prev][x_curr] = costo_total
                    
                    if costo_total < mejor_costo:
                        mejor_costo = costo_total
                        mejor_decision = x_curr
                
                self.f_optimo[(n, x_prev)] = (mejor_costo, mejor_decision)

    def mostrar_tablas_paso_paso(self):
        print("=" * 80)
        print("          TABLAS DE DECISION PASO A PASO (PROGRAMACION DINAMICA)")
        print("=" * 80)
        
        for n in sorted(self.tablas_etapas.keys(), reverse=True):
            req_curr = self.requerimientos[n - 1]
            decisiones = list(range(req_curr, self.max_trabajadores + 1))
            
            print(f"\nETAPA {n} (Semana {n}) - Requerimiento minimo (b{n}) = {req_curr}")
            print("-" * 80)
            
            # Encabezado
            header = f"{'Estado x' + str(n-1):<12} | "
            for d in decisiones:
                header += f"{d:^9} | "
            header += f"{'x' + str(n) + '*':^6} | {'fn(x' + str(n-1) + ')':^10}"
            print(header)
            print("-" * 80)
            
            # Filas
            for x_prev, dec_dict in self.tablas_etapas[n].items():
                row = f"{x_prev:^12} | "
                for d in decisiones:
                    val = dec_dict.get(d, float('inf'))
                    val_str = f"{val:^9}" if val != float('inf') else f"{'-':^9}"
                    row += f"{val_str} | "
                
                costo_opt, dec_opt = self.f_optimo[(n, x_prev)]
                row += f"{dec_opt:^6} | {costo_opt:^10}"
                print(row)
            print("-" * 80)

    def mostrar_solucion_optima(self):
        # Reconstruye y muestra el plan óptimo final
        print("\n" + "=" * 80)
        print("                 RESUMEN DEL PLAN DE CONTRATACION OPTIMO")
        print("=" * 80)
        print(f"{'Semana':^8} | {'Req (bn)':^8} | {'Asignado (xn)':^13} | {'Previo (xn-1)':^13} | {'Contratados':^11} | {'Costo ($)':^12}")
        print("-" * 80)
        
        x_prev = self.x0
        costo_acumulado = 0
        
        for n in range(1, self.num_etapas + 1):
            req = self.requerimientos[n - 1]
            _, x_curr = self.f_optimo[(n, x_prev)]
            
            costo_semana = self.calcular_costo_etapa(x_prev, x_curr, req)
            contratados = max(0, x_curr - x_prev)
            
            print(f"{n:^8} | {req:^8} | {x_curr:^13} | {x_prev:^13} | {contratados:^11} | {costo_semana:^12,}")
            
            costo_acumulado += costo_semana
            x_prev = x_curr
            
        print("-" * 80)
        print(f"{'COSTO TOTAL MINIMO OPTIMIZADO:':<63} $ {costo_acumulado:,.2f}")
        print("=" * 80)

if __name__ == "__main__":
    # Redirecciona la salida estándar para imprimir en consola y en archivo de texto
    sys.stdout = DualOutput("salidas-programa.txt")
    
    # Requerimientos específicos del problema
    reqs = [5, 7, 8, 4, 6]
    
    modelo = PlanificadorFuerzaTrabajo(requerimientos=reqs)
    modelo.resolver()
    
    modelo.mostrar_tablas_paso_paso()
    modelo.mostrar_solucion_optima()
