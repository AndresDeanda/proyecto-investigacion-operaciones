
def esquina_noroeste(costos, oferta, demanda):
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

    i = 0
    j = 0

    while i < filas and j < columnas:
        cantidad = min(
            oferta_restante[i],
            demanda_restante[j]
        )

        asignaciones[i][j] = cantidad

        oferta_restante[i] -= cantidad
        demanda_restante[j] -= cantidad

        if oferta_restante[i] == 0:
            i += 1

        if demanda_restante[j] == 0:
            j += 1

    costo_total = 0

    for i in range(filas):
        for j in range(columnas):
            costo_total += asignaciones[i][j] * costos[i][j]

    return asignaciones, costo_total
