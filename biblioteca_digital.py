import json
import re
from datetime import datetime, timedelta


class Libro:
    
    CATEGORIAS_PERMITIDAS = ["Ficción", "Técnico", "Ciencia", "Historia", "Arte"]
    
    def __init__(self, isbn, titulo, autor, año_publicacion, categoria, disponible=True):
        self.__isbn = None
        self.__titulo = titulo
        self.__autor = autor
        self.__año_publicacion = None
        self.__categoria = None
        self.__disponible = disponible
        self.__fecha_prestamo = None
        
        self.isbn = isbn
        self.año_publicacion = año_publicacion
        self.categoria = categoria
    
    @property
    def isbn(self):
        return self.__isbn
    
    @property
    def titulo(self):
        return self.__titulo
    
    @property
    def autor(self):
        return self.__autor
    
    @property
    def año_publicacion(self):
        return self.__año_publicacion
    
    @property
    def categoria(self):
        return self.__categoria
    
    @property
    def disponible(self):
        return self.__disponible
    
    @property
    def fecha_prestamo(self):
        return self.__fecha_prestamo
    
    @isbn.setter
    def isbn(self, valor):
        patron = r'^\d{3}-\d{1}-\d{5}-\d{3}-\d{1}$'
        if not re.match(patron, valor):
            raise ValueError(f"ISBN inválido: {valor}. Formato esperado: XXX-X-XXXXX-XXX-X")
        self.__isbn = valor
    
    @año_publicacion.setter
    def año_publicacion(self, valor):
        año_actual = datetime.now().year
        if not isinstance(valor, int):
            raise TypeError("El año debe ser un número entero")
        if valor < 1900 or valor > 2025:
            raise ValueError(f"Año inválido: {valor}. Debe estar entre 1900 y 2025")
        self.__año_publicacion = valor
    
    @categoria.setter
    def categoria(self, valor):
        if valor not in self.CATEGORIAS_PERMITIDAS:
            raise ValueError(f"Categoría inválida: {valor}. Permitidas: {self.CATEGORIAS_PERMITIDAS}")
        self.__categoria = valor
    
    def prestar(self):
        if not self.__disponible:
            return False
        
        self.__disponible = False
        self.__fecha_prestamo = datetime.now()
        return True
    
    def devolver(self):
        if self.__disponible:
            return False
        
        self.__disponible = True
        self.__fecha_prestamo = None
        return True
    
    def dias_prestado(self):
        if self.__disponible or self.__fecha_prestamo is None:
            return 0
        
        diferencia = datetime.now() - self.__fecha_prestamo
        return diferencia.days
    
    def __str__(self):
        estado = "Disponible" if self.__disponible else "Prestado"
        return f"{self.__titulo} - {self.__autor} ({self.__año_publicacion}) [{estado}]"
    
    def __repr__(self):
        return f"Libro(isbn='{self.__isbn}', titulo='{self.__titulo}')"
    
    def __eq__(self, otro):
        if not isinstance(otro, Libro):
            return False
        return self.__isbn == otro.__isbn
    
    def to_dict(self):
        return {
            'isbn': self.__isbn,
            'titulo': self.__titulo,
            'autor': self.__autor,
            'año_publicacion': self.__año_publicacion,
            'categoria': self.__categoria,
            'disponible': self.__disponible
        }


class Usuario:
    
    _contador_id = 1000
    LIMITE_PRESTAMOS = 3
    
    def __init__(self, nombre, email):
        self.__id = Usuario._contador_id
        Usuario._contador_id += 1
        
        self.__nombre = nombre
        self.__email = None
        self.__libros_prestados = []
        self.__fecha_registro = datetime.now()
        
        self.email = email
    
    @property
    def id(self):
        return self.__id
    
    @property
    def nombre(self):
        return self.__nombre
    
    @property
    def email(self):
        return self.__email
    
    @property
    def libros_prestados(self):
        return self.__libros_prestados.copy()
    
    @property
    def fecha_registro(self):
        return self.__fecha_registro
    
    @email.setter
    def email(self, valor):
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(patron, valor):
            raise ValueError(f"Email inválido: {valor}")
        self.__email = valor
    
    def puede_prestar(self):
        return len(self.__libros_prestados) < self.LIMITE_PRESTAMOS
    
    def agregar_prestamo(self, libro):
        if not self.puede_prestar():
            return False
        
        if libro not in self.__libros_prestados:
            self.__libros_prestados.append(libro)
            return True
        return False
    
    def remover_prestamo(self, libro):
        if libro in self.__libros_prestados:
            self.__libros_prestados.remove(libro)
            return True
        return False
    
    def obtener_cantidad_prestamos(self):
        return len(self.__libros_prestados)
    
    def __str__(self):
        return f"{self.__nombre} (ID: {self.__id}) - {self.__email}"
    
    def __repr__(self):
        return f"Usuario(id={self.__id}, nombre='{self.__nombre}')"
    
    def to_dict(self):
        return {
            'id': self.__id,
            'nombre': self.__nombre,
            'email': self.__email,
            'libros_prestados': len(self.__libros_prestados),
            'fecha_registro': self.__fecha_registro.strftime('%Y-%m-%d')
        }


class Prestamo:
    
    MULTA_POR_DIA = 500
    PERIODO_PRESTAMO = 14
    ESTADOS = ["Activo", "Devuelto", "Vencido"]
    
    def __init__(self, libro, usuario):
        self.__libro = libro
        self.__usuario = usuario
        self.__fecha_prestamo = datetime.now()
        self.__fecha_devolucion = None
        self.__estado = "Activo"
    
    @property
    def libro(self):
        return self.__libro
    
    @property
    def usuario(self):
        return self.__usuario
    
    @property
    def fecha_prestamo(self):
        return self.__fecha_prestamo
    
    @property
    def fecha_devolucion(self):
        return self.__fecha_devolucion
    
    @property
    def estado(self):
        return self.__estado
    
    def dias_transcurridos(self):
        if self.__fecha_devolucion:
            diferencia = self.__fecha_devolucion - self.__fecha_prestamo
        else:
            diferencia = datetime.now() - self.__fecha_prestamo
        return diferencia.days
    
    def dias_retraso(self):
        dias = self.dias_transcurridos()
        retraso = dias - self.PERIODO_PRESTAMO
        return max(0, retraso)
    
    def calcular_multa(self):
        return self.dias_retraso() * self.MULTA_POR_DIA
    
    def actualizar_estado(self):
        if self.__estado == "Devuelto":
            return
        
        if self.dias_transcurridos() > self.PERIODO_PRESTAMO:
            self.__estado = "Vencido"
        else:
            self.__estado = "Activo"
    
    def marcar_devuelto(self):
        self.__fecha_devolucion = datetime.now()
        self.__estado = "Devuelto"
        return self.calcular_multa()
    
    def fecha_limite(self):
        return self.__fecha_prestamo + timedelta(days=self.PERIODO_PRESTAMO)
    
    def __str__(self):
        fecha_lim = self.fecha_limite().strftime('%Y-%m-%d')
        multa = self.calcular_multa()
        multa_str = f" - Multa: ${multa}" if multa > 0 else ""
        return f"{self.__libro.titulo} -> {self.__usuario.nombre} [{self.__estado}]{multa_str}"
    
    def __repr__(self):
        return f"Prestamo(libro='{self.__libro.titulo}', usuario='{self.__usuario.nombre}')"
    
    def to_dict(self):
        return {
            'libro': self.__libro.titulo,
            'isbn': self.__libro.isbn,
            'usuario': self.__usuario.nombre,
            'usuario_id': self.__usuario.id,
            'fecha_prestamo': self.__fecha_prestamo.strftime('%Y-%m-%d %H:%M'),
            'fecha_limite': self.fecha_limite().strftime('%Y-%m-%d'),
            'fecha_devolucion': self.__fecha_devolucion.strftime('%Y-%m-%d %H:%M') if self.__fecha_devolucion else None,
            'estado': self.__estado,
            'dias_transcurridos': self.dias_transcurridos(),
            'dias_retraso': self.dias_retraso(),
            'multa': self.calcular_multa()
        }


class Biblioteca:
    
    def __init__(self, nombre="Biblioteca Digital"):
        self.__nombre = nombre
        self.__libros = []
        self.__usuarios = []
        self.__prestamos = []
        self.__prestamos_historicos = []
    
    def cargar_datos_json(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
                datos = json.load(archivo)
            
            libros_cargados = 0
            usuarios_cargados = 0
            errores = []
            
            for libro_data in datos.get('libros', []):
                try:
                    libro = Libro(
                        isbn=libro_data['isbn'],
                        titulo=libro_data['titulo'],
                        autor=libro_data['autor'],
                        año_publicacion=libro_data['año_publicacion'],
                        categoria=libro_data['categoria'],
                        disponible=libro_data.get('disponible', True)
                    )
                    self.__libros.append(libro)
                    libros_cargados += 1
                except Exception as e:
                    errores.append(f"Error cargando libro {libro_data.get('titulo', 'desconocido')}: {str(e)}")
            
            for usuario_data in datos.get('usuarios', []):
                try:
                    usuario = Usuario(
                        nombre=usuario_data['nombre'],
                        email=usuario_data['email']
                    )
                    self.__usuarios.append(usuario)
                    usuarios_cargados += 1
                except Exception as e:
                    errores.append(f"Error cargando usuario {usuario_data.get('nombre', 'desconocido')}: {str(e)}")
            
            resultado = {
                'exito': True,
                'libros_cargados': libros_cargados,
                'usuarios_cargados': usuarios_cargados,
                'errores': errores
            }
            
            return resultado
            
        except FileNotFoundError:
            return {
                'exito': False,
                'error': f"Archivo no encontrado: {ruta_archivo}"
            }
        except json.JSONDecodeError:
            return {
                'exito': False,
                'error': "Error al decodificar JSON. Verifica el formato del archivo."
            }
    
    def agregar_libro(self, libro):
        if libro not in self.__libros:
            self.__libros.append(libro)
            return True
        return False
    
    def buscar_libro(self, criterio, valor):
        resultados = []
        valor_lower = valor.lower()
        
        for libro in self.__libros:
            if criterio == 'titulo' and valor_lower in libro.titulo.lower():
                resultados.append(libro)
            elif criterio == 'autor' and valor_lower in libro.autor.lower():
                resultados.append(libro)
            elif criterio == 'isbn' and libro.isbn == valor:
                resultados.append(libro)
        
        return resultados
    
    def listar_libros_disponibles(self):
        return [libro for libro in self.__libros if libro.disponible]
    
    def listar_libros_por_categoria(self, categoria):
        return [libro for libro in self.__libros if libro.categoria == categoria]
    
    def agregar_usuario(self, usuario):
        self.__usuarios.append(usuario)
        return True
    
    def buscar_usuario(self, id_usuario):
        for usuario in self.__usuarios:
            if usuario.id == id_usuario:
                return usuario
        return None
    
    def listar_usuarios(self):
        return self.__usuarios.copy()
    
    def realizar_prestamo(self, isbn, id_usuario):
        libros = self.buscar_libro('isbn', isbn)
        if not libros:
            return {'exito': False, 'mensaje': 'Libro no encontrado'}
        
        libro = libros[0]
        
        if not libro.disponible:
            return {'exito': False, 'mensaje': 'Libro no disponible'}
        
        usuario = self.buscar_usuario(id_usuario)
        if not usuario:
            return {'exito': False, 'mensaje': 'Usuario no encontrado'}
        
        if not usuario.puede_prestar():
            return {
                'exito': False, 
                'mensaje': f'Usuario ha alcanzado el límite de {Usuario.LIMITE_PRESTAMOS} préstamos'
            }
        
        libro.prestar()
        usuario.agregar_prestamo(libro)
        prestamo = Prestamo(libro, usuario)
        self.__prestamos.append(prestamo)
        
        return {
            'exito': True,
            'mensaje': f'Préstamo realizado exitosamente',
            'prestamo': prestamo,
            'fecha_limite': prestamo.fecha_limite().strftime('%Y-%m-%d')
        }
    
    def realizar_devolucion(self, isbn, id_usuario):
        prestamo_encontrado = None
        for prestamo in self.__prestamos:
            if (prestamo.libro.isbn == isbn and 
                prestamo.usuario.id == id_usuario and 
                prestamo.estado != "Devuelto"):
                prestamo_encontrado = prestamo
                break
        
        if not prestamo_encontrado:
            return {'exito': False, 'mensaje': 'Préstamo no encontrado'}
        
        multa = prestamo_encontrado.marcar_devuelto()
        prestamo_encontrado.libro.devolver()
        prestamo_encontrado.usuario.remover_prestamo(prestamo_encontrado.libro)
        
        self.__prestamos.remove(prestamo_encontrado)
        self.__prestamos_historicos.append(prestamo_encontrado)
        
        return {
            'exito': True,
            'mensaje': 'Devolución realizada exitosamente',
            'multa': multa,
            'dias_prestado': prestamo_encontrado.dias_transcurridos()
        }
    
    def listar_prestamos_activos(self):
        for prestamo in self.__prestamos:
            prestamo.actualizar_estado()
        return self.__prestamos.copy()
    
    def listar_prestamos_vencidos(self):
        vencidos = []
        for prestamo in self.__prestamos:
            prestamo.actualizar_estado()
            if prestamo.estado == "Vencido":
                vencidos.append(prestamo)
        return vencidos
    
    def generar_estadisticas(self):
        total_libros = len(self.__libros)
        libros_disponibles = len([l for l in self.__libros if l.disponible])
        libros_prestados = total_libros - libros_disponibles
        
        prestamos_activos = len([p for p in self.__prestamos if p.estado == "Activo"])
        prestamos_vencidos = len([p for p in self.__prestamos if p.estado == "Vencido"])
        
        categorias = {}
        for libro in self.__libros:
            if not libro.disponible:
                categorias[libro.categoria] = categorias.get(libro.categoria, 0) + 1
        
        categoria_popular = max(categorias.items(), key=lambda x: x[1])[0] if categorias else "N/A"
        
        multas_totales = sum(p.calcular_multa() for p in self.__prestamos)
        
        estadisticas = {
            'total_libros': total_libros,
            'libros_disponibles': libros_disponibles,
            'libros_prestados': libros_prestados,
            'total_usuarios': len(self.__usuarios),
            'prestamos_activos': prestamos_activos,
            'prestamos_vencidos': prestamos_vencidos,
            'prestamos_historicos': len(self.__prestamos_historicos),
            'categoria_mas_popular': categoria_popular,
            'multas_pendientes': multas_totales
        }
        
        return estadisticas
    
    def exportar_reporte_mensual(self, nombre_archivo="reporte_biblioteca.txt"):
        try:
            fecha_actual = datetime.now()
            estadisticas = self.generar_estadisticas()
            
            with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
                archivo.write("=" * 70 + "\n")
                archivo.write(f"REPORTE MENSUAL - {self.__nombre}\n".center(70))
                archivo.write(f"Generado: {fecha_actual.strftime('%Y-%m-%d %H:%M:%S')}\n".center(70))
                archivo.write("=" * 70 + "\n\n")
                
                archivo.write("ESTADISTICAS GENERALES\n")
                archivo.write("-" * 70 + "\n")
                archivo.write(f"Total de libros en biblioteca: {estadisticas['total_libros']}\n")
                archivo.write(f"Libros disponibles: {estadisticas['libros_disponibles']}\n")
                archivo.write(f"Libros prestados: {estadisticas['libros_prestados']}\n")
                archivo.write(f"Total de usuarios registrados: {estadisticas['total_usuarios']}\n")
                archivo.write(f"Categoría más popular: {estadisticas['categoria_mas_popular']}\n\n")
                
                archivo.write("INFORMACION DE PRESTAMOS\n")
                archivo.write("-" * 70 + "\n")
                archivo.write(f"Préstamos activos: {estadisticas['prestamos_activos']}\n")
                archivo.write(f"Préstamos vencidos: {estadisticas['prestamos_vencidos']}\n")
                archivo.write(f"Préstamos históricos: {estadisticas['prestamos_historicos']}\n")
                archivo.write(f"Multas pendientes: ${estadisticas['multas_pendientes']}\n\n")
                
                if estadisticas['prestamos_vencidos'] > 0:
                    archivo.write("PRESTAMOS VENCIDOS (REQUIEREN ATENCION)\n")
                    archivo.write("-" * 70 + "\n")
                    for prestamo in self.listar_prestamos_vencidos():
                        archivo.write(f"- {prestamo.libro.titulo}\n")
                        archivo.write(f"  Usuario: {prestamo.usuario.nombre} (ID: {prestamo.usuario.id})\n")
                        archivo.write(f"  Días de retraso: {prestamo.dias_retraso()}\n")
                        archivo.write(f"  Multa: ${prestamo.calcular_multa()}\n\n")
                
                archivo.write("\nDISTRIBUCION POR CATEGORIA\n")
                archivo.write("-" * 70 + "\n")
                categorias_count = {}
                for libro in self.__libros:
                    categorias_count[libro.categoria] = categorias_count.get(libro.categoria, 0) + 1
                
                for categoria, cantidad in sorted(categorias_count.items()):
                    archivo.write(f"{categoria}: {cantidad} libros\n")
                
                archivo.write("\n" + "=" * 70 + "\n")
                archivo.write("FIN DEL REPORTE\n".center(70))
                archivo.write("=" * 70 + "\n")
            
            return True
            
        except Exception as e:
            print(f"Error al exportar reporte: {e}")
            return False
    
    def __str__(self):
        return f"{self.__nombre} - {len(self.__libros)} libros, {len(self.__usuarios)} usuarios"
    
    def __repr__(self):
        return f"Biblioteca(nombre='{self.__nombre}', libros={len(self.__libros)})"


def main():
    print("=" * 70)
    print("SISTEMA DE GESTION DE BIBLIOTECA DIGITAL FESC".center(70))
    print("=" * 70)
    print()
    
    biblioteca = Biblioteca("Biblioteca CentralDigital FESC")
    print(f"Sistema creado: {biblioteca}")
    print()
    
    print("Cargando datos desde JSON...")
    resultado = biblioteca.cargar_datos_json('datos_iniciales.json')
    
    if resultado['exito']:
        print(f"Datos cargados exitosamente:")
        print(f"   - Libros: {resultado['libros_cargados']}")
        print(f"   - Usuarios: {resultado['usuarios_cargados']}")
        if resultado['errores']:
            print("Errores encontrados:")
            for error in resultado['errores']:
                print(f"   - {error}")
    else:
        print(f"Error: {resultado.get('error', 'Error desconocido')}")
        return
    
    print()
    
    print("BUSQUEDA DE LIBROS")
    print("-" * 70)
    resultados = biblioteca.buscar_libro('titulo', 'Cien')
    print(f"Busqueda por titulo 'Cien': {len(resultados)} resultado(s)")
    for libro in resultados:
        print(f"   {libro}")
    print()
    
    print("LIBROS DISPONIBLES")
    print("-" * 70)
    disponibles = biblioteca.listar_libros_disponibles()
    for libro in disponibles[:3]:
        print(f"   {libro}")
    print(f"   ... y {len(disponibles) - 3} mas")
    print()
    
    print("REALIZAR PRESTAMO")
    print("-" * 70)
    prestamo_resultado = biblioteca.realizar_prestamo('978-3-16148-410-0', 1000)
    print(f"Resultado: {prestamo_resultado['mensaje']}")
    if prestamo_resultado['exito']:
        print(f"Fecha limite: {prestamo_resultado['fecha_limite']}")
    print()
    
    print("LISTADO DE USUARIOS")
    print("-" * 70)
    for usuario in biblioteca.listar_usuarios():
        print(f"   {usuario}")
        print(f"   Libros prestados: {usuario.obtener_cantidad_prestamos()}")
    print()
    
    print("ESTADISTICAS DE LA BIBLIOTECA")
    print("-" * 70)
    stats = biblioteca.generar_estadisticas()
    for clave, valor in stats.items():
        print(f"   {clave.replace('_', ' ').title()}: {valor}")
    print()
    
    print("GENERANDO REPORTE MENSUAL")
    print("-" * 70)
    if biblioteca.exportar_reporte_mensual():
        print("Reporte exportado exitosamente a 'reporte_biblioteca.txt'")
    else:
        print("Error al generar el reporte")
    print()

if __name__ == "__main__":
    main()