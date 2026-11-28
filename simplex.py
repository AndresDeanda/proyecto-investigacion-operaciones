def resolver_simplex_max(c, matriz_a, b):
    """
    Resuelve un problema de maximizacion en forma estandar:
    Maximizar Z = c^T * x
    Sujeto a: A * x <= b, x >= 0 (con b >= 0).
    """
    m = len(matriz_a)
    n = len(c)

    if m == 0 or n == 0:
        raise ValueError("Debe haber al menos una variable y una restriccion.")

    if len(b) != m or any(len(fila) != n for fila in matriz_a):
        raise ValueError("Las dimensiones de A o b no coinciden con las variables.")

    for i in range(m):
        if b[i] < 0:
            raise ValueError(
                "Este Simplex basico requiere terminos independientes (b) >= 0."
            )

    # Tabla: m restricciones + 1 fila objetivo; n variables + m holgura + 1 LD
    tabla = []
    for i in range(m):
        fila = (
            [float(matriz_a[i][j]) for j in range(n)]
            + [1.0 if k == i else 0.0 for k in range(m)]
            + [float(b[i])]
        )
        tabla.append(fila)

    fila_z = [-float(c[j]) for j in range(n)] + [0.0] * m + [0.0]
    tabla.append(fila_z)

    total_cols = n + m

    while True:
        # Variable que entra: coeficiente mas negativo en fila Z
        ultima = tabla[-1]
        col_pivote = -1
        mas_negativo = -1e-9

        for j in range(total_cols):
            if ultima[j] < mas_negativo:
                mas_negativo = ultima[j]
                col_pivote = j

        if col_pivote == -1:
            break  # Solucion optima alcanzada

        # Variable que sale: menor razon positiva b_i / a_{i, col_pivote}
        fila_pivote = -1
        menor_razon = float("inf")

        for i in range(m):
            if tabla[i][col_pivote] > 1e-9:
                razon = tabla[i][-1] / tabla[i][col_pivote]
                if razon < menor_razon:
                    menor_razon = razon
                    fila_pivote = i

        if fila_pivote == -1:
            raise ValueError("El problema es no acotado.")

        # Pivoteo
        pivote = tabla[fila_pivote][col_pivote]
        tabla[fila_pivote] = [val / pivote for val in tabla[fila_pivote]]

        for i in range(m + 1):
            if i != fila_pivote:
                factor = tabla[i][col_pivote]
                tabla[i] = [
                    tabla[i][k] - factor * tabla[fila_pivote][k]
                    for k in range(total_cols + 1)
                ]

    valores_x = [0.0] * n
    for j in range(n):
        columna = [tabla[i][j] for i in range(m)]
        unos = [i for i, val in enumerate(columna) if abs(val - 1.0) < 1e-7]
        ceros = [i for i, val in enumerate(columna) if abs(val) < 1e-7]
        if len(unos) == 1 and len(ceros) == m - 1:
            valores_x[j] = tabla[unos[0]][-1]

    z_optimo = tabla[-1][-1]
    return valores_x, z_optimo