import sys


# Clase que redirige la salida a consola y a un archivo de texto al mismo tiempo
class SalidaDoble:
    def __init__(self, ruta):
        self.terminal = sys.stdout
        self.archivo = open(ruta, "w", encoding="utf-8")

    # Escribe el texto tanto en consola como en el archivo
    def write(self, texto):
        self.terminal.write(texto)
        self.archivo.write(texto)

    def flush(self):
        self.terminal.flush()
        self.archivo.flush()


# Clase principal que modela y resuelve el problema de tamaño de fuerza laboral
class FuerzaLaboral:
    # Inicializa los parametros del problema y las estructuras de almacenamiento
    def __init__(self, demanda, c_exceso=300, c_fijo=400, c_nuevo=200, inicial=0):
        self.demanda = demanda
        self.c_exceso = c_exceso
        self.c_fijo = c_fijo
        self.c_nuevo = c_nuevo
        self.inicial = inicial
        self.semanas = len(demanda)
        self.tope = max(max(demanda), inicial)
        self.optimos = {}
        self.tablas = {}

    # Calcula el costo de una etapa dado el personal previo, actual y el requerimiento
    def costo(self, prev, actual, req):
        exceso = self.c_exceso * (actual - req)
        contrato = 0
        if actual > prev:
            contrato = self.c_fijo + self.c_nuevo * (actual - prev)
        return exceso + contrato

    # Aplica programacion dinamica hacia atras para encontrar la solucion optima
    def resolver(self):
        for n in range(self.semanas, 0, -1):
            req = self.demanda[n - 1]

            if n == 1:
                estados = [self.inicial]
            else:
                estados = list(range(self.demanda[n - 2], self.tope + 1))

            decisiones = list(range(req, self.tope + 1))
            self.tablas[n] = {}

            for prev in estados:
                self.tablas[n][prev] = {}
                mejor = float('inf')
                eleccion = None

                for act in decisiones:
                    c_etapa = self.costo(prev, act, req)
                    c_futuro = 0
                    if n < self.semanas:
                        c_futuro = self.optimos[(n + 1, act)][0]

                    total = c_etapa + c_futuro
                    self.tablas[n][prev][act] = total

                    if total < mejor:
                        mejor = total
                        eleccion = act

                self.optimos[(n, prev)] = (mejor, eleccion)

    # Muestra las tablas de decision de cada etapa paso a paso
    def mostrar_tablas(self):
        print("=" * 80)
        print("        TABLAS DE DECISION PASO A PASO (PROGRAMACION DINAMICA)")
        print("=" * 80)

        for n in sorted(self.tablas.keys(), reverse=True):
            req = self.demanda[n - 1]
            decs = list(range(req, self.tope + 1))

            print(f"\nETAPA {n} (Semana {n}) - Requerimiento minimo b{n} = {req}")
            print("-" * 80)

            cab = f"{'x' + str(n - 1):<12} | "
            for d in decs:
                cab += f"{d:^9} | "
            cab += f"{'x' + str(n) + '*':^6} | {'f' + str(n) + '(x)':^10}"
            print(cab)
            print("-" * 80)

            for prev, vals in self.tablas[n].items():
                fila = f"{prev:^12} | "
                for d in decs:
                    v = vals.get(d, float('inf'))
                    fila += f"{v:^9} | " if v != float('inf') else f"{'-':^9} | "

                opt, dec = self.optimos[(n, prev)]
                fila += f"{dec:^6} | {opt:^10}"
                print(fila)
            print("-" * 80)

    # Muestra el resumen del plan optimo con el costo total acumulado
    def mostrar_plan(self):
        print("\n" + "=" * 80)
        print("                  RESUMEN DEL PLAN DE CONTRATACION OPTIMO")
        print("=" * 80)
        print(f"{'Semana':^8} | {'Req':^6} | {'Asignado':^10} | {'Previo':^10} | {'Nuevos':^8} | {'Costo ($)':^12}")
        print("-" * 80)

        prev = self.inicial
        acumulado = 0

        for n in range(1, self.semanas + 1):
            req = self.demanda[n - 1]
            _, act = self.optimos[(n, prev)]
            c = self.costo(prev, act, req)
            nuevos = max(0, act - prev)

            print(f"{n:^8} | {req:^6} | {act:^10} | {prev:^10} | {nuevos:^8} | {c:^12,}")
            acumulado += c
            prev = act

        print("-" * 80)
        print(f"{'COSTO TOTAL MINIMO:':<55} $ {acumulado:,.2f}")
        print("=" * 80)


# Punto de entrada del programa
if __name__ == "__main__":
    sys.stdout = SalidaDoble("salidas-programa.txt")

    demanda = [5, 7, 8, 4, 6]

    modelo = FuerzaLaboral(demanda)
    modelo.resolver()

    modelo.mostrar_tablas()
    modelo.mostrar_plan()
