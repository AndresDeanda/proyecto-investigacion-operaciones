# Sistema de Investigación de Operaciones

Proyecto académico en Python con métodos de programación lineal, transporte y asignación.

## Métodos incluidos

- **Programación lineal:** Simplex para maximización con restricciones `<=` y lado derecho no negativo.
- **Transporte:** Esquina Noroeste.
- **Transporte:** Costo Mínimo.
- **Asignación:** Método Húngaro.

## Requisitos

- Python 3.10 o superior.
- Tkinter (normalmente viene incluido con Python en Windows).
- No requiere instalar paquetes externos.

## Ejecutar en terminal

Desde la carpeta del proyecto:

```bash
python main.py
```

## Abrir la interfaz de escritorio

```bash
python interfaz.py
```

La interfaz está organizada en tres pestañas. En Transporte se elige entre Esquina Noroeste y Costo Mínimo.

## Formato de captura en la interfaz

- Los vectores se escriben en una línea, separados por espacios o comas.
- Las matrices se escriben con un renglón por fila.
- En Transporte, cada fila de costos corresponde a un origen y cada columna a un destino.
- En Húngaro, cada fila corresponde a un agente y cada columna a una tarea.

## Publicar la versión web

La carpeta `web` contiene una versión para navegador. Se puede publicar como sitio estático con GitHub Pages desde la carpeta `/web` usando GitHub Actions o copiando su contenido a la raíz de una rama de publicación. GitHub Pages no ejecuta los archivos Python; la versión web realiza los cálculos en JavaScript dentro del navegador.

## Estructura

```text
proyecto_io/
├── main.py
├── interfaz.py
├── simplex.py
├── esquina_noroeste.py
├── costo_minimo.py
├── hungaro.py
├── README.md
└── web/
    ├── index.html
    ├── estilos.css
    └── app.js
```

## Pruebas realizadas

Se verificó que los archivos Python compilan y se probaron ejemplos de los cuatro métodos:

- Simplex: `Z = 36` con `x1 = 2` y `x2 = 6` para el ejemplo de prueba.
- Esquina Noroeste: costo de `400000` en el ejercicio de distribución de latas con cantidades expresadas en miles.
- Costo Mínimo: costo de `315000` en ese mismo ejercicio.
- Húngaro: costo mínimo de `9` en una matriz de prueba de 3 por 3.

Estos son resultados de pruebas de funcionamiento; cada ejercicio nuevo debe capturarse con sus propios datos.
