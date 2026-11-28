def metodo_hungaro(matriz_costos):
    """
    Resuelve un problema de asignacion de costo minimo.
    Si la matriz no es cuadrada, rellena con un costo alto ficticio.
    """
    if not matriz_costos or not matriz_costos[0]:
        raise ValueError("La matriz de costos no puede estar vacia.")

    filas_orig = len(matriz_costos)
    cols_orig = len(matriz_costos[0])

    if any(len(fila) != cols_orig for fila in matriz_costos):
        raise ValueError("Todas las filas de la matriz deben tener el mismo tamano.")

    if any(val < 0 for fila in matriz_costos for val in fila):
        raise ValueError("Los costos de asignacion no pueden ser negativos.")

    n = max(filas_orig, cols_orig)
    penalizacion = max(max(fila) for fila in matriz_costos) + 1.0

    costo = [
        [
            float(matriz_costos[i][j])
            if i < filas_orig and j < cols_orig
            else penalizacion
            for j in range(n)
        ]
        for i in range(n)
    ]

    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    camino = [0] * (n + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n + 1)
        usado = [False] * (n + 1)

        while True:
            usado[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0

            for j in range(1, n + 1):
                if not usado[j]:
                    actual = costo[i0 - 1][j - 1] - u[i0] - v[j]
                    if actual < minv[j]:
                        minv[j] = actual
                        camino[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j

            for j in range(n + 1):
                if usado[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta

            j0 = j1
            if p[j0] == 0:
                break

        while True:
            j1 = camino[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    asignaciones = [-1] * filas_orig
    for j in range(1, n + 1):
        if p[j] != 0 and p[j] <= filas_orig and (j - 1) < cols_orig:
            asignaciones[p[j] - 1] = j - 1

    costo_total = sum(
        matriz_costos[i][asignaciones[i]]
        for i in range(filas_orig)
        if asignaciones[i] != -1
    )

    return asignaciones, costo_total