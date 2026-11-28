
def costo_minimo(costos, oferta, demanda):
    filas = len(oferta)
    columnas = len(demanda)

    if len(costos) != filas:
        raise ValueError("La cantidad de filas de costos no coincide con la oferta.")

    if any(len(fila) != columnas for fila in costos):
        raise ValueError("La matriz de costos tiene dimensiones incorrectas.")

    if any(x < 0 for x in oferta + demanda):
        raise ValueError("La oferta y demanda no pueden ser negativas.")

    if sum(oferta) != sum(demanda):
        raise ValueError("El problema no esta balanceado.")

    oferta_restante = oferta.copy()
    demanda_restante = demanda.copy()

    asignaciones = [
        [0 for j in range(columnas)]
        for i in range(filas)
    ]

    filas_activas = set(range(filas))
    columnas_activas = set(range(columnas))

    while filas_activas and columnas_activas:

        menor_costo = None
        fila_elegida = -1
        columna_elegida = -1

        for i in filas_activas:
            for j in columnas_activas:
                if menor_costo is None or costos[i][j] < menor_costo:
                    menor_costo = costos[i][j]
                    fila_elegida = i
                    columna_elegida = j

        cantidad = min(
            oferta_restante[fila_elegida],
            demanda_restante[columna_elegida]
        )

        asignaciones[fila_elegida][columna_elegida] = cantidad

        oferta_restante[fila_elegida] -= cantidad
        demanda_restante[columna_elegida] -= cantidad

        if oferta_restante[fila_elegida] == 0:
            filas_activas.remove(fila_elegida)

        if demanda_restante[columna_elegida] == 0:
            columnas_activas.remove(columna_elegida)

    costo_total = 0

    for i in range(filas):
        for j in range(columnas):
            costo_total += asignaciones[i][j] * costos[i][j]

    return asignaciones, costo_total
