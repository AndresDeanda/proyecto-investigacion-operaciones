import math
import tkinter as tk
from tkinter import ttk, messagebox

from simplex import resolver_simplex_max
from esquina_noroeste import esquina_noroeste
from costo_minimo import costo_minimo
from hungaro import metodo_hungaro


class AplicacionIO:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Investigacion de Operaciones")
        self.ventana.geometry("1050x760")
        self.ventana.minsize(850, 620)

        self.campos = {}
        self.filas_costos = []
        self.filas_restricciones = []
        self.nombres_filas = []
        self.nombres_columnas = []
        self.ofertas = []
        self.demandas = []
        self.resultado_tabla = None

        self.configurar_estilo()
        self.crear_ventana()
        self.cambiar_metodo()

    def configurar_estilo(self):
        estilo = ttk.Style()
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        estilo.configure("Titulo.TLabel", font=("Arial", 17, "bold"))
        estilo.configure("Subtitulo.TLabel", font=("Arial", 10))
        estilo.configure("Seccion.TLabelframe.Label", font=("Arial", 10, "bold"))
        estilo.configure("Accion.TButton", padding=(12, 7))
        estilo.configure("Treeview", rowheight=25)
        estilo.configure("Treeview.Heading", font=("Arial", 9, "bold"))

    def crear_ventana(self):
        encabezado = ttk.Frame(self.ventana, padding=(18, 14))
        encabezado.pack(fill="x")

        ttk.Label(
            encabezado,
            text="Investigacion de Operaciones",
            style="Titulo.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            encabezado,
            text="Selecciona un metodo e ingresa los datos del ejercicio.",
            style="Subtitulo.TLabel"
        ).pack(anchor="w", pady=(3, 0))

        seleccion = ttk.Frame(self.ventana, padding=(18, 5, 18, 12))
        seleccion.pack(fill="x")

        ttk.Label(seleccion, text="Metodo:").pack(side="left", padx=(0, 8))
        self.metodo = ttk.Combobox(
            seleccion,
            state="readonly",
            width=38,
            values=[
                "Simplex (maximizacion)",
                "Transporte - Esquina Noroeste",
                "Transporte - Costo Minimo",
                "Asignacion - Metodo Hungaro"
            ]
        )
        self.metodo.current(0)
        self.metodo.pack(side="left")
        self.metodo.bind("<<ComboboxSelected>>", self.cambiar_metodo)

        ttk.Button(
            seleccion,
            text="Nuevo ejercicio",
            command=self.cambiar_metodo
        ).pack(side="right")

        self.area_principal = ttk.Frame(self.ventana, padding=(18, 0, 18, 8))
        self.area_principal.pack(fill="both", expand=True)

        self.configuracion = ttk.LabelFrame(
            self.area_principal,
            text="Tamaño del problema",
            padding=10
        )
        self.configuracion.pack(fill="x", pady=(0, 10))

        self.formulario = ttk.LabelFrame(
            self.area_principal,
            text="Datos",
            padding=8
        )
        self.formulario.pack(fill="both", expand=True, pady=(0, 10))

        zona_formulario = ttk.Frame(self.formulario)
        zona_formulario.pack(fill="both", expand=True)
        self.canvas_formulario = tk.Canvas(zona_formulario, highlightthickness=0)
        barra_formulario = ttk.Scrollbar(
            zona_formulario,
            orient="vertical",
            command=self.canvas_formulario.yview
        )
        self.formulario_contenido = ttk.Frame(self.canvas_formulario)
        self.formulario_contenido.bind(
            "<Configure>",
            lambda evento: self.canvas_formulario.configure(
                scrollregion=self.canvas_formulario.bbox("all")
            )
        )
        self.ventana_formulario = self.canvas_formulario.create_window(
            (0, 0), window=self.formulario_contenido, anchor="nw"
        )
        self.canvas_formulario.configure(yscrollcommand=barra_formulario.set)
        self.canvas_formulario.bind(
            "<Configure>",
            lambda evento: self.canvas_formulario.itemconfigure(
                self.ventana_formulario, width=evento.width
            )
        )
        self.canvas_formulario.pack(side="left", fill="both", expand=True)
        barra_formulario.pack(side="right", fill="y")

        self.resultados = ttk.LabelFrame(
            self.area_principal,
            text="Resultado",
            padding=10
        )
        self.resultados.pack(fill="both", expand=True)

        acciones = ttk.Frame(self.ventana, padding=(18, 8, 18, 14))
        acciones.pack(fill="x")

        ttk.Button(
            acciones,
            text="Calcular",
            style="Accion.TButton",
            command=self.calcular
        ).pack(side="left")
        ttk.Button(
            acciones,
            text="Limpiar datos",
            command=self.limpiar_datos
        ).pack(side="left", padx=8)
        ttk.Button(
            acciones,
            text="Salir",
            command=self.ventana.destroy
        ).pack(side="right")

    def limpiar_contenedor(self, contenedor):
        for widget in contenedor.winfo_children():
            widget.destroy()

    def cambiar_metodo(self, evento=None):
        self.campos = {}
        self.filas_costos = []
        self.filas_restricciones = []
        self.nombres_filas = []
        self.nombres_columnas = []
        self.ofertas = []
        self.demandas = []
        self.limpiar_contenedor(self.configuracion)
        self.limpiar_contenedor(self.formulario_contenido)
        self.limpiar_contenedor(self.resultados)

        metodo = self.metodo.get()
        if metodo.startswith("Simplex"):
            self.crear_campo_config("Variables:", "variables", 2)
            self.crear_campo_config("Restricciones:", "restricciones", 3)
        elif metodo.startswith("Transporte"):
            self.crear_campo_config("Origenes:", "origenes", 3)
            self.crear_campo_config("Destinos:", "destinos", 5)
        else:
            self.crear_campo_config("Filas:", "filas", 3)
            self.crear_campo_config("Columnas:", "columnas", 3)

        ttk.Button(
            self.configuracion,
            text="Crear campos",
            command=self.generar_formulario
        ).pack(side="left", padx=12)

        ttk.Label(
            self.formulario_contenido,
            text="Indica las cantidades y selecciona 'Crear campos' para capturar el ejercicio."
        ).pack(anchor="w")
        ttk.Label(
            self.resultados,
            text="Los resultados apareceran aqui despues del calculo."
        ).pack(anchor="w")

    def crear_campo_config(self, texto, clave, valor):
        bloque = ttk.Frame(self.configuracion)
        bloque.pack(side="left", padx=(0, 15))
        ttk.Label(bloque, text=texto).pack(anchor="w")
        entrada = ttk.Entry(bloque, width=8)
        entrada.insert(0, str(valor))
        entrada.pack(anchor="w", pady=(3, 0))
        self.campos[clave] = entrada

    def nuevo_entrada(self, padre, ancho=12, valor=""):
        entrada = ttk.Entry(padre, width=ancho)
        if valor != "":
            entrada.insert(0, str(valor))
        return entrada

    def agregar_seccion(self, texto):
        marco = ttk.LabelFrame(self.formulario_contenido, text=texto, padding=8)
        marco.pack(fill="x", pady=5)
        return marco

    def generar_formulario(self):
        self.limpiar_contenedor(self.formulario_contenido)
        self.limpiar_contenedor(self.resultados)
        self.campos = {k: v for k, v in self.campos.items() if k in ("variables", "restricciones", "origenes", "destinos", "filas", "columnas")}

        try:
            metodo = self.metodo.get()
            if metodo.startswith("Simplex"):
                variables = self.leer_entero_config("variables")
                restricciones = self.leer_entero_config("restricciones")
                self.validar_dimension(variables, "variables")
                self.validar_dimension(restricciones, "restricciones")
                self.formulario_simplex(variables, restricciones)
            elif metodo.startswith("Transporte"):
                origenes = self.leer_entero_config("origenes")
                destinos = self.leer_entero_config("destinos")
                self.validar_dimension(origenes, "origenes")
                self.validar_dimension(destinos, "destinos")
                self.formulario_transporte(origenes, destinos)
            else:
                filas = self.leer_entero_config("filas")
                columnas = self.leer_entero_config("columnas")
                self.validar_dimension(filas, "filas")
                self.validar_dimension(columnas, "columnas")
                self.formulario_hungaro(filas, columnas)
        except ValueError as error:
            messagebox.showerror("Revisa los datos", str(error))

    def leer_entero_config(self, clave):
        try:
            return int(self.campos[clave].get())
        except (ValueError, KeyError):
            raise ValueError("Escribe cantidades enteras en la configuracion.")

    def validar_dimension(self, numero, nombre):
        if numero < 1 or numero > 15:
            raise ValueError(f"La cantidad de {nombre} debe estar entre 1 y 15.")

    def formulario_simplex(self, variables, restricciones):
        objetivo = self.agregar_seccion("Funcion objetivo: maximizar Z")
        ttk.Label(objetivo, text="Coeficientes de las variables").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.campos["objetivo"] = []
        for j in range(variables):
            celda = ttk.Frame(objetivo)
            celda.grid(row=1, column=j, padx=4, pady=4)
            ttk.Label(celda, text=f"X{j + 1}").pack()
            entrada = self.nuevo_entrada(celda, 10)
            entrada.pack()
            self.campos["objetivo"].append(entrada)

        marco = self.agregar_seccion("Restricciones (tipo <=)")
        self.filas_restricciones = []
        for i in range(restricciones):
            fila = ttk.Frame(marco)
            fila.pack(anchor="w", pady=3)
            ttk.Label(fila, text=f"R{i + 1}:").pack(side="left", padx=(0, 6))
            entradas = []
            for j in range(variables):
                celda = ttk.Frame(fila)
                celda.pack(side="left", padx=3)
                ttk.Label(celda, text=f"X{j + 1}").pack()
                entrada = self.nuevo_entrada(celda, 8)
                entrada.pack()
                entradas.append(entrada)
            ttk.Label(fila, text="<=").pack(side="left", padx=5)
            limite = self.nuevo_entrada(fila, 9)
            limite.pack(side="left")
            entradas.append(limite)
            self.filas_restricciones.append(entradas)

    def formulario_transporte(self, origenes, destinos):
        nombres = self.agregar_seccion("Nombres de origenes y destinos")
        self.nombres_filas = []
        self.nombres_columnas = []

        ttk.Label(nombres, text="Origenes").grid(row=0, column=0, sticky="w", padx=4)
        ttk.Label(nombres, text="Destinos").grid(row=0, column=1, sticky="w", padx=4)
        for i in range(origenes):
            entrada = self.nuevo_entrada(nombres, 18, f"Origen {i + 1}")
            entrada.grid(row=i + 1, column=0, padx=4, pady=2, sticky="w")
            self.nombres_filas.append(entrada)
        for j in range(destinos):
            entrada = self.nuevo_entrada(nombres, 18, f"Destino {j + 1}")
            entrada.grid(row=j + 1, column=1, padx=4, pady=2, sticky="w")
            self.nombres_columnas.append(entrada)

        matriz = self.agregar_seccion("Costos de envio")
        self.filas_costos = []
        ttk.Label(matriz, text="Origen / Destino").grid(row=0, column=0, padx=4, pady=4)
        for j in range(destinos):
            ttk.Label(matriz, text=f"Destino {j + 1}").grid(row=0, column=j + 1, padx=4, pady=4)
        ttk.Label(matriz, text="Oferta").grid(row=0, column=destinos + 1, padx=4, pady=4)

        self.ofertas = []
        for i in range(origenes):
            ttk.Label(matriz, text=f"Origen {i + 1}").grid(row=i + 1, column=0, padx=4, pady=3, sticky="w")
            fila = []
            for j in range(destinos):
                entrada = self.nuevo_entrada(matriz, 10)
                entrada.grid(row=i + 1, column=j + 1, padx=3, pady=3)
                fila.append(entrada)
            self.filas_costos.append(fila)
            oferta = self.nuevo_entrada(matriz, 10)
            oferta.grid(row=i + 1, column=destinos + 1, padx=3, pady=3)
            self.ofertas.append(oferta)

        ttk.Label(matriz, text="Demanda").grid(row=origenes + 1, column=0, padx=4, pady=5, sticky="w")
        self.demandas = []
        for j in range(destinos):
            entrada = self.nuevo_entrada(matriz, 10)
            entrada.grid(row=origenes + 1, column=j + 1, padx=3, pady=3)
            self.demandas.append(entrada)

    def formulario_hungaro(self, filas, columnas):
        nombres = self.agregar_seccion("Nombres de filas y columnas")
        self.nombres_filas = []
        self.nombres_columnas = []
        ttk.Label(nombres, text="Filas / Agentes").grid(row=0, column=0, sticky="w", padx=4)
        ttk.Label(nombres, text="Columnas / Tareas").grid(row=0, column=1, sticky="w", padx=4)
        for i in range(filas):
            entrada = self.nuevo_entrada(nombres, 18, f"Agente {i + 1}")
            entrada.grid(row=i + 1, column=0, padx=4, pady=2, sticky="w")
            self.nombres_filas.append(entrada)
        for j in range(columnas):
            entrada = self.nuevo_entrada(nombres, 18, f"Tarea {j + 1}")
            entrada.grid(row=j + 1, column=1, padx=4, pady=2, sticky="w")
            self.nombres_columnas.append(entrada)

        matriz = self.agregar_seccion("Matriz de costos de asignacion")
        self.filas_costos = []
        for j in range(columnas):
            ttk.Label(matriz, text=f"Tarea {j + 1}").grid(row=0, column=j + 1, padx=4, pady=4)
        for i in range(filas):
            ttk.Label(matriz, text=f"Agente {i + 1}").grid(row=i + 1, column=0, padx=4, pady=3, sticky="w")
            fila = []
            for j in range(columnas):
                entrada = self.nuevo_entrada(matriz, 10)
                entrada.grid(row=i + 1, column=j + 1, padx=3, pady=3)
                fila.append(entrada)
            self.filas_costos.append(fila)

    def leer_numero(self, entrada, permitir_negativo=False):
        try:
            numero = float(entrada.get())
        except ValueError:
            raise ValueError("Completa todos los campos numericos.")
        if not math.isfinite(numero):
            raise ValueError("Ingresa solamente numeros validos.")
        if not permitir_negativo and numero < 0:
            raise ValueError("No se permiten cantidades negativas en estos datos.")
        return numero

    def calcular(self):
        if not self.filas_costos and not self.filas_restricciones and "objetivo" not in self.campos:
            messagebox.showinfo("Datos", "Primero selecciona el metodo y crea los campos del ejercicio.")
            return

        try:
            metodo = self.metodo.get()
            if metodo.startswith("Simplex"):
                self.calcular_simplex()
            elif metodo.startswith("Transporte"):
                self.calcular_transporte(metodo)
            else:
                self.calcular_hungaro()
        except ValueError as error:
            messagebox.showerror("No se pudo calcular", str(error))
        except Exception as error:
            messagebox.showerror("Error", f"Ocurrio un problema al calcular: {error}")

    def calcular_simplex(self):
        objetivo = [self.leer_numero(e, True) for e in self.campos["objetivo"]]
        matriz_a = []
        limites = []
        for fila in self.filas_restricciones:
            matriz_a.append([self.leer_numero(e, True) for e in fila[:-1]])
            limites.append(self.leer_numero(fila[-1], True))

        valores, z = resolver_simplex_max(objetivo, matriz_a, limites)
        self.mostrar_tabla(
            ["Variable", "Valor"],
            [[f"X{i + 1}", f"{valor:g}"] for i, valor in enumerate(valores)],
            f"Valor maximo de Z: {z:,.2f}"
        )

    def calcular_transporte(self, metodo):
        origenes = [e.get().strip() for e in self.nombres_filas]
        destinos = [e.get().strip() for e in self.nombres_columnas]
        if any(not x for x in origenes + destinos):
            raise ValueError("Escribe el nombre de todos los origenes y destinos.")

        costos = [[self.leer_numero(e) for e in fila] for fila in self.filas_costos]
        oferta = [self.leer_numero(e) for e in self.ofertas]
        demanda = [self.leer_numero(e) for e in self.demandas]

        if metodo.endswith("Esquina Noroeste"):
            asignaciones, total = esquina_noroeste(costos, oferta, demanda)
            nombre = "Esquina Noroeste"
        else:
            asignaciones, total = costo_minimo(costos, oferta, demanda)
            nombre = "Costo Minimo"

        encabezados = ["Origen"] + destinos
        filas = []
        for i, origen in enumerate(origenes):
            filas.append([origen] + [f"{valor:g}" for valor in asignaciones[i]])
        self.mostrar_tabla(encabezados, filas, f"{nombre} - Costo total: ${total:,.2f}")

    def calcular_hungaro(self):
        filas = [e.get().strip() for e in self.nombres_filas]
        columnas = [e.get().strip() for e in self.nombres_columnas]
        if any(not x for x in filas + columnas):
            raise ValueError("Escribe el nombre de todas las filas y columnas.")

        matriz = [[self.leer_numero(e) for e in fila] for fila in self.filas_costos]
        asignaciones, total = metodo_hungaro(matriz)
        resultado = []
        for i, j in enumerate(asignaciones):
            if j != -1:
                resultado.append([filas[i], columnas[j], f"${matriz[i][j]:,.2f}"])
            else:
                resultado.append([filas[i], "Sin asignacion", "-"])
        self.mostrar_tabla(
            ["Fila / Agente", "Columna / Tarea", "Costo"],
            resultado,
            f"Costo total minimo: ${total:,.2f}"
        )

    def mostrar_tabla(self, encabezados, filas, resumen):
        self.limpiar_contenedor(self.resultados)
        tabla = ttk.Treeview(self.resultados, columns=encabezados, show="headings", height=min(max(len(filas), 2), 8))
        for encabezado in encabezados:
            tabla.heading(encabezado, text=encabezado)
            tabla.column(encabezado, width=max(110, min(190, 850 // len(encabezados))), anchor="center")
        for fila in filas:
            tabla.insert("", "end", values=fila)
        tabla.pack(fill="x", expand=True)
        ttk.Label(self.resultados, text=resumen, font=("Arial", 11, "bold")).pack(anchor="e", pady=(10, 2))

    def limpiar_datos(self):
        self.cambiar_metodo()


if __name__ == "__main__":
    ventana = tk.Tk()
    app = AplicacionIO(ventana)
    ventana.mainloop()
