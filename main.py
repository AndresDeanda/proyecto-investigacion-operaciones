from simplex import resolver_simplex_max
from esquina_noroeste import esquina_noroeste
from costo_minimo import costo_minimo
from hungaro import metodo_hungaro


def ejecutar_simplex():
    print("\n--- PROGRAMACION LINEAL: SIMPLEX (MAXIMIZAR) ---")
    num_vars = int(input("Numero de variables de decision: "))
    num_rest = int(input("Numero de restricciones (<=): "))

    c = []
    print("\nCoeficientes de la funcion objetivo Z:")
    for j in range(num_vars):
        c.append(float(input(f"Coeficiente de x{j + 1}: ")))

    matriz_a = []
    b = []
    print("\nRestricciones del tipo a1*x1 + ... <= b:")
    for i in range(num_rest):
        fila = []
        print(f"Restriccion {i + 1}:")
        for j in range(num_vars):
            fila.append(float(input(f"  Coeficiente de x{j + 1}: ")))
        lado_derecho = float(input(f"  Valor limite (b{i + 1}): "))
        matriz_a.append(fila)
        b.append(lado_derecho)

    valores_x, z_optimo = resolver_simplex_max(c, matriz_a, b)

    print("\nRESULTADOS SIMPLEX")
    for j, val in enumerate(valores_x):
        print(f"x{j + 1} = {val:g}")
    print(f"Valor maximo de Z: {z_optimo:,.2f}")


def ejecutar_transporte(metodo):
    print("\n--- DATOS DEL PROBLEMA DE TRANSPORTE ---")
    filas = int(input("Numero de origenes: "))
    columnas = int(input("Numero de destinos: "))

    nombres_origenes = []
    nombres_destinos = []

    print("\nNombres de los origenes:")
    for i in range(filas):
        nombres_origenes.append(input(f"Origen {i + 1}: "))

    print("\nNombres de los destinos:")
    for j in range(columnas):
        nombres_destinos.append(input(f"Destino {j + 1}: "))

    costos = []
    print("\nCostos unitarios de envio:")
    for i in range(filas):
        fila = []
        for j in range(columnas):
            fila.append(
                float(input(f"Costo de {nombres_origenes[i]} a {nombres_destinos[j]}: "))
            )
        costos.append(fila)

    oferta = []
    print("\nOferta de cada origen:")
    for nombre in nombres_origenes:
        oferta.append(float(input(f"Oferta de {nombre}: ")))

    demanda = []
    print("\nDemanda de cada destino:")
    for nombre in nombres_destinos:
        demanda.append(float(input(f"Demanda de {nombre}: ")))

    if metodo == "1":
        asignaciones, costo_total = esquina_noroeste(costos, oferta, demanda)
        titulo = "METODO DE LA ESQUINA NOROESTE"
    else:
        asignaciones, costo_total = costo_minimo(costos, oferta, demanda)
        titulo = "METODO DEL COSTO MINIMO"

    print(f"\n{titulo}")
    print("TABLA DE ASIGNACIONES")
    print(f"{'Origen':<15}", end="")
    for nombre in nombres_destinos:
        print(f"{nombre:>15}", end="")
    print()

    for i, nombre in enumerate(nombres_origenes):
        print(f"{nombre:<15}", end="")
        for j in range(columnas):
            print(f"{asignaciones[i][j]:>15g}", end="")
        print()

    print(f"\nCosto total de distribucion: ${costo_total:,.2f}")


def ejecutar_hungaro():
    print("\n--- ASIGNACION: METODO HUNGARO (MINIMIZAR) ---")
    filas = int(input("Numero de agentes / filas: "))
    columnas = int(input("Numero de tareas / columnas: "))

    agentes = [input(f"Nombre agente/fila {i + 1}: ") for i in range(filas)]
    tareas = [input(f"Nombre tarea/columna {j + 1}: ") for j in range(columnas)]

    matriz = []
    print("\nIngresa los costos de asignacion:")
    for i in range(filas):
        fila = []
        for j in range(columnas):
            fila.append(float(input(f"Costo de {agentes[i]} -> {tareas[j]}: ")))
        matriz.append(fila)

    asignaciones, costo_total = metodo_hungaro(matriz)

    print("\nRESULTADOS METODO HUNGARO")
    for i, idx_tarea in enumerate(asignaciones):
        if idx_tarea != -1:
            print(
                f"{agentes[i]} -> {tareas[idx_tarea]} (costo: {matriz[i][idx_tarea]:g})"
            )
    print(f"Costo total minimo: ${costo_total:,.2f}")


def main():
    while True:
        print("\n==========================================")
        print("      INVESTIGACION DE OPERACIONES")
        print("==========================================")
        print("[Programacion Lineal]")
        print("  1. Metodo Simplex (Maximizacion)")
        print("[Transporte]")
        print("  2. Metodo de la Esquina Noroeste")
        print("  3. Metodo del Costo Minimo")
        print("[Asignacion]")
        print("  4. Metodo Hungaro")
        print("  0. Salir")

        opcion = input("\nSelecciona una opcion: ").strip()

        if opcion == "0":
            print("\nPrograma finalizado.")
            break
        elif opcion == "1":
            try:
                ejecutar_simplex()
            except ValueError as error:
                print("\nError:", error)
        elif opcion in ("2", "3"):
            try:
                ejecutar_transporte(opcion)
            except ValueError as error:
                print("\nError:", error)
        elif opcion == "4":
            try:
                ejecutar_hungaro()
            except ValueError as error:
                print("\nError:", error)
        else:
            print("\nOpcion no valida. Intenta nuevamente.")


if __name__ == "__main__":
    main()