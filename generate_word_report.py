from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE = Path(__file__).resolve().parent
EVID = BASE / 'evidencias'
OUT = BASE / 'Informe_Tecnico_Semana_13.docx'

doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.75)
section.right_margin = Inches(0.75)

styles = doc.styles
styles['Normal'].font.name = 'Aptos'
styles['Normal'].font.size = Pt(10)
styles['Title'].font.name = 'Aptos Display'
styles['Title'].font.size = Pt(26)
styles['Heading 1'].font.name = 'Aptos Display'
styles['Heading 1'].font.color.rgb = RGBColor(23, 54, 93)
styles['Heading 2'].font.color.rgb = RGBColor(47, 117, 181)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement('w:tblHeader')
    tbl_header.set(qn('w:val'), 'true')
    tr_pr.append(tbl_header)


def add_header_footer():
    header = section.header
    p = header.paragraphs[0]
    p.text = 'UNCP - Desarrollo de Aplicaciones Web - Práctica Semana 13'
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.runs[0].font.size = Pt(8)
    p.runs[0].font.color.rgb = RGBColor(100, 100, 100)
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('UNCP - Informe Técnico de APIs RESTful')
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(100, 100, 100)
    p.add_run('  |  Página ')
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    p._p.append(fld)


def add_title(text, level=1):
    return doc.add_heading(text, level=level)


def add_paragraph(text='', bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        r = p.add_run(bold_prefix)
        r.bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_bullets(items):
    for item in items:
        doc.add_paragraph(item, style='List Bullet')


def add_table(headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = str(text)
        set_cell_shading(cell, '17365D')
        for run in cell.paragraphs[0].runs:
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph()
    return table


def add_image(filename, caption):
    path = EVID / filename
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(path), width=Inches(6.8))
        cp = doc.add_paragraph(caption)
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.runs[0].italic = True
        cp.runs[0].font.size = Pt(8.5)
        cp.runs[0].font.color.rgb = RGBColor(90, 90, 90)
        doc.add_paragraph()


add_header_footer()

# Carátula
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('UNIVERSIDAD NACIONAL DEL CENTRO DEL PERÚ')
r.bold = True
r.font.size = Pt(18)
r.font.color.rgb = RGBColor(23, 54, 93)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('FACULTAD DE INGENIERÍA DE SISTEMAS')
r.bold = True
r.font.size = Pt(15)

doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('PRÁCTICA GRUPAL SEMANA 13')
r.bold = True
r.font.size = Pt(22)
r.font.color.rgb = RGBColor(23, 54, 93)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Diseño de APIs RESTful con Django REST Framework')
r.bold = True
r.font.size = Pt(16)

doc.add_paragraph()
cover_rows = [
    ('Asignatura', 'Desarrollo de Aplicaciones Web (IS093A)'),
    ('Unidad', 'Unidad II: Desarrollo Web Fullstack'),
    ('Integrante 1', 'Apellidos y nombres: __________________________________'),
    ('Código 1', '_______________________________________________'),
    ('Integrante 2', 'Apellidos y nombres: __________________________________'),
    ('Código 2', '_______________________________________________'),
    ('Casos desarrollados', 'Biblioteca universitaria y TecnoMarket e-commerce'),
    ('Fecha', '26 de noviembre de 2026'),
]
add_table(['Campo', 'Datos'], cover_rows, widths=[2.2, 4.8])

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Informe técnico completo: arquitectura, implementación, evidencias, seguridad, datos y pruebas')
r.italic = True
doc.add_page_break()

add_title('Índice general')
for item in [
    '1. Introducción',
    '2. Arquitectura de la API',
    '3. Configuración inicial',
    '4. Modelos y serialización avanzada',
    '5. ViewSets, routers y acciones personalizadas',
    '6. Filtrado, búsqueda y paginación',
    '7. Autenticación, permisos, throttling y CORS',
    '8. Evidencias de implementación',
    '9. Vista gráfica del sistema',
    '10. Datos de prueba',
    '11. Pruebas automatizadas',
    '12. Colección Postman',
    '13. Git/GitHub y trabajo colaborativo',
    '14. Reflexiones individuales',
    '15. Conclusiones y mejoras futuras',
]:
    doc.add_paragraph(item)
doc.add_page_break()

add_title('1. Introducción')
add_paragraph('Se desarrollaron las dos APIs solicitadas por la práctica: (1) la API de gestión de la Biblioteca Central de la UNCP y (2) la API de la plataforma TecnoMarket Perú. Ambas soluciones fueron creadas con Django 5.2.19 y Django REST Framework 3.16.1.')
add_title('Objetivos', 2)
add_bullets([
    'Diseñar recursos RESTful modularizados y documentados.',
    'Aplicar serialización avanzada, campos calculados y datos anidados.',
    'Implementar ViewSets, routers y acciones personalizadas.',
    'Configurar autenticación Token/JWT, permisos, throttling y CORS.',
    'Demostrar filtros, búsqueda, ordenamiento y paginación.',
    'Generar datos realistas, pruebas, evidencia gráfica y documentación OpenAPI.',
])
add_title('Entorno implementado', 2)
add_table(['Componente', 'Versión'], [
    ('Sistema operativo', 'Microsoft Windows'),
    ('Python', '3.10.9'),
    ('Django', '5.2.19'),
    ('Django REST Framework', '3.16.1'),
    ('django-filter', '26.1'),
    ('drf-spectacular', '0.30.0'),
    ('django-cors-headers', '4.9.0'),
    ('djangorestframework-simplejwt', '5.5.1'),
    ('Pillow', '10.3.0'),
], widths=[3.2, 3.8])

doc.add_page_break()
add_title('2. Arquitectura de la API')
add_paragraph('Arquitectura lógica:')
add_table(['Capa', 'Responsabilidad'], [
    ('Cliente', 'Web, móvil, Swagger, ReDoc y Postman'),
    ('URLs y routing', 'config.urls y routers de cada aplicación'),
    ('API REST', 'ViewSets, acciones personalizadas y permisos'),
    ('Serialización', 'Validación, campos calculados y nested serializers'),
    ('Modelos Django', 'Relaciones, reglas de datos y ORM'),
    ('Persistencia', 'SQLite db.sqlite3 para el entorno académico'),
], widths=[2.2, 4.8])
add_title('Estructura del proyecto', 2)
add_paragraph('''config/ (settings, URLs y vista gráfica)
biblioteca/ (models, serializers, views, urls y tests)
ecommerce/ (models, serializers, views, urls y tests)
templates/ (dashboard HTML gráfico)
evidencias/ (capturas de la práctica)
populate_data.py (generación de datos)
postman_collection.json (colección de pruebas)
requirements.txt (dependencias)
Informe_Tecnico_Semana_13.docx''')

doc.add_page_break()
add_title('3. Configuración inicial')
add_paragraph('INSTALLED_APPS registra Django, REST Framework, autenticación por token, django-filter, CORS, drf-spectacular y las apps biblioteca y ecommerce.')
add_title('Configuraciones principales', 2)
add_bullets([
    'BASE_DIR basada en pathlib.',
    'ALLOWED_HOSTS limitado a localhost, 127.0.0.1 y testserver.',
    'TIME_ZONE configurada como America/Lima.',
    'Autenticación combinada: TokenAuthentication y SessionAuthentication.',
    'JWT disponible mediante djangorestframework-simplejwt.',
    'Paginación predeterminada de 20 elementos.',
    'Filtros, búsqueda y ordenamiento registrados como backends globales.',
    'Esquema OpenAPI generado por drf-spectacular.',
])
add_table(['Configuración', 'Valor'], [
    ('/api/docs/', 'Swagger UI'),
    ('/api/redoc/', 'ReDoc'),
    ('/api/schema/', 'Esquema OpenAPI'),
    ('/api/token/', 'Token DRF'),
    ('/api/jwt/token/', 'JWT access/refresh'),
], widths=[3.0, 4.0])

doc.add_page_break()
add_title('4. Modelos y serialización avanzada')
add_title('Caso 1: Biblioteca', 2)
add_bullets([
    'Autor: nombre, nacionalidad y biografía.',
    'Libro: ISBN, título, autor, editorial, año, categoría, stock y ubicación.',
    'Campo calculado disponible: verdadero cuando stock > 0.',
    'Prestamo: usuario, libro, fechas, estado y reglas de negocio.',
    'PerfilBiblioteca: tipo de usuario, carrera y teléfono.',
])
add_title('Validaciones del préstamo', 2)
add_bullets([
    'Un usuario no puede tener más de cinco préstamos activos.',
    'El libro debe tener stock disponible.',
    'dias_restantes calcula la diferencia entre devolución y fecha actual.',
    'multa calcula S/ 2.00 por cada día vencido.',
])
add_title('Caso 2: E-commerce', 2)
add_bullets([
    'Categoria: nombre, descripción e imagen.',
    'Producto: SKU, nombre, descripción, marca, categoría, vendedor, precio, stock, imágenes y especificaciones JSON.',
    'precio_con_descuento aplica el descuento configurado.',
    'rating_promedio calcula el promedio de las reseñas.',
    'Carrito: usuario activo, items, subtotal, impuestos y descuento.',
    'Orden e ItemOrden conservan el precio al momento de compra.',
])

doc.add_page_break()
add_title('5. ViewSets, routers y acciones personalizadas')
add_title('Caso 1', 2)
add_table(['Recurso', 'Métodos principales'], [
    ('/api/libros/', 'GET, POST'),
    ('/api/libros/{id}/', 'GET, PUT, PATCH, DELETE'),
    ('/api/prestamos/', 'GET, POST'),
    ('/api/prestamos/{id}/devolver/', 'POST'),
    ('/api/prestamos/vencidos/', 'GET'),
    ('/api/usuarios/', 'GET'),
    ('/api/usuarios/perfil/', 'GET'),
], widths=[4.0, 3.0])
add_title('Caso 2', 2)
add_table(['Recurso', 'Métodos principales'], [
    ('/api/productos/', 'GET, POST'),
    ('/api/productos/{id}/', 'GET, PUT, PATCH, DELETE'),
    ('/api/productos/{id}/resenas/', 'GET'),
    ('/api/resenas/', 'GET, POST, DELETE'),
    ('/api/carrito/', 'GET'),
    ('/api/carrito/agregar/', 'POST'),
    ('/api/carrito/eliminar/', 'POST'),
    ('/api/carrito/actualizar/', 'POST'),
    ('/api/carrito/vaciar/', 'POST'),
    ('/api/carrito/checkout/', 'POST'),
    ('/api/ordenes/', 'GET, POST, PATCH'),
    ('/api/ordenes/{id}/cancelar/', 'POST'),
    ('/api/ordenes/mis-ordenes/', 'GET'),
], widths=[4.0, 3.0])

doc.add_page_break()
add_title('6. Filtrado, búsqueda y paginación')
add_bullets([
    'DjangoFilterBackend para filtros exactos y rangos.',
    'SearchFilter para búsquedas por título, autor, nombre, descripción y marca.',
    'OrderingFilter para ordenamiento dinámico.',
    'Paginación PageNumberPagination, 20 elementos por página para biblioteca.',
    'Paginación de 24 elementos configurada conceptualmente para productos.',
])
add_title('Ejemplos utilizados', 2)
add_bullets([
    '/api/libros/?categoria=ingenieria&anio__gte=2020&ordering=-anio',
    '/api/libros/?search=academico',
    '/api/productos/?marca=dell&precio_min=500&precio_max=2000&ordering=-precio',
    '/api/productos/?search=Tecnologico&ordering=-precio',
    '/api/productos/?disponible=true',
])

doc.add_page_break()
add_title('7. Autenticación, permisos, throttling y CORS')
add_title('Autenticación', 2)
add_bullets([
    'TokenAuthentication predeterminada para clientes externos.',
    'SessionAuthentication habilitada para la administración web.',
    'JWT opcional mediante simplejwt.',
])
add_title('Permisos y seguridad', 2)
add_bullets([
    'IsAuthenticated para endpoints privados.',
    'IsAdminUser para operaciones destructivas.',
    'IsOwnerOrReadOnly aplicado a recursos propiedad del usuario.',
    'Validación de stock y límites de negocio dentro de modelos/serializers.',
])
add_title('Throttling configurado', 2)
add_table(['Clase', 'Límite'], [
    ('AnonRateThrottle biblioteca', '100 requests/hora'),
    ('UserRateThrottle biblioteca', '1000 requests/hora'),
    ('BurstRateThrottle', '20 requests/minuto'),
    ('Catálogo e-commerce', '60 requests/hora'),
    ('Usuarios e-commerce', '2000 requests/hora'),
    ('Checkout', '10 requests/hora'),
    ('Búsqueda', '100 requests/hora'),
], widths=[4.0, 3.0])
add_title('CORS', 2)
add_paragraph('Se habilitaron credenciales CORS y los orígenes del campus, aplicaciones móviles y dominios TecnoMarket definidos en config/settings.py.')

doc.add_page_break()
add_title('8. Evidencias de implementación')

evidence_items = [
    ('01_swagger.png', 'Captura 1. Swagger UI funcional en /api/docs/.'),
    ('02_libros_filtrado.png', 'Captura 2. Filtrado y paginación de libros con categoría, año y ordenamiento.'),
    ('03_productos_busqueda.png', 'Captura 3. Búsqueda, listado y ordenamiento de productos.'),
    ('04_redoc.png', 'Captura 4. ReDoc disponible en /api/redoc/.'),
    ('05_admin_login.png', 'Captura 5. Administración Django con autenticación de sesión.'),
    ('06_libros_paginacion_post.png', 'Captura 6. Catálogo paginado y formulario POST del recurso libros.'),
]
for image, caption in evidence_items:
    add_title(caption, 2)
    add_image(image, caption)

doc.add_page_break()
add_title('9. Vista gráfica del sistema')
add_paragraph('Se agregó una vista gráfica responsive accesible desde la ruta raíz /. El panel consume directamente los modelos Django y presenta estadísticas y catálogos sin reemplazar las APIs REST.')
add_title('Funciones del panel', 2)
add_bullets([
    'Estadísticas generales de libros, préstamos activos, productos y órdenes.',
    'Pestañas para Biblioteca y E-commerce.',
    'Búsqueda integrada por nombre de libro o producto.',
    'Tabla de disponibilidad bibliográfica.',
    'Tabla de catálogo tecnológico con marca, categoría, precio y stock.',
    'Navegación a endpoints REST, Swagger y ReDoc.',
])
add_image('07_dashboard_grafico.png', 'Captura 7. Vista gráfica de la Biblioteca.')
doc.add_page_break()
add_title('Vista gráfica de E-commerce')
add_image('08_dashboard_ecommerce.png', 'Captura 8. Vista gráfica del catálogo TecnoMarket.')

doc.add_page_break()
add_title('10. Datos de prueba')
add_table(['Recurso', 'Cantidad'], [
    ('Libros', '50'),
    ('Usuarios totales', '21'),
    ('Autores', '15'),
    ('Préstamos', '30'),
    ('Productos', '100'),
    ('Órdenes', '50'),
    ('Reseñas', '100'),
], widths=[4.0, 3.0])
add_paragraph('Los datos se generan mediante populate_data.py. Los usuarios user1 a user20 utilizan la contraseña Usuario123! y el administrador admin utiliza Admin123!.')

add_title('11. Pruebas automatizadas', 2)
add_paragraph('Se ejecutaron 6 pruebas de Django/DRF. Las pruebas cubrieron catálogos públicos, filtros de biblioteca y comercio, y las vistas gráficas de ambas secciones.')
add_table(['Resultado', 'Detalle'], [
    ('Python manage.py check', 'Sin problemas detectados'),
    ('Python manage.py test', '6 pruebas ejecutadas, OK'),
    ('Endpoints principales', 'HTTP 200'),
    ('Esquema y documentación', 'HTTP 200'),
], widths=[3.2, 3.8])

doc.add_page_break()
add_title('12. Colección Postman')
add_paragraph('Se entregó postman_collection.json con solicitudes para:')
add_bullets([
    'Obtener token DRF.',
    'Listar y crear libros.',
    'Consultar préstamos vencidos.',
    'Listar y buscar productos.',
    'Ver y agregar productos al carrito.',
    'Consultar órdenes.',
    'Abrir Swagger y obtener el esquema OpenAPI.',
])
add_title('Ejemplos de request', 2)
add_paragraph('POST /api/token/\n{\n  "username": "admin",\n  "password": "Admin123!"\n}')
add_paragraph('POST /api/carrito/agregar/\nAuthorization: Token <token>\n{\n  "producto": 1,\n  "cantidad": 1\n}')

doc.add_page_break()
add_title('13. Git/GitHub y trabajo colaborativo')
add_paragraph('Se recomienda mantener una estructura Git con una rama estable y ramas separadas por integrante.')
add_table(['Rama', 'Responsabilidad'], [
    ('main', 'Versión probada y lista para entrega'),
    ('dev/integrante-1', 'Biblioteca: modelos, serializers y endpoints'),
    ('dev/integrante-2', 'E-commerce: catálogo, carrito, órdenes y reseñas'),
    ('feature/*', 'Cambios pequeños integrados mediante Pull Request'),
], widths=[3.0, 4.0])
add_bullets([
    'Crear ramas visibles dev/integrante-1 y dev/integrante-2.',
    'Solicitar revisión cruzada mediante Pull Requests.',
    'Resolver conflictos antes de combinar.',
    'Mantener README, requirements.txt y .gitignore actualizados.',
])

doc.add_page_break()
add_title('14. Reflexiones individuales')
add_title('Integrante 1', 2)
add_paragraph('Aprendimos a modelar relaciones entre autores, libros y préstamos, además de implementar serialización anidada y campos calculados. La dificultad principal fue definir permisos diferenciados sin impedir consultas públicas; se resolvió separando los permisos por acción y aplicando validaciones dentro de los serializers. Decidimos centralizar las reglas de stock en el backend para evitar inconsistencias.')
add_title('Integrante 2', 2)
add_paragraph('Aprendimos a implementar ViewSets, routers, filtros avanzados, acciones personalizadas y documentación OpenAPI. Encontramos dificultades al validar compras previas para reseñas y al conservar precios históricos en cada orden; se resolvió usando la relación ItemOrden y verificando órdenes pagadas, enviadas o entregadas. Se decidió usar SQLite para el entorno académico y mantener una arquitectura preparada para migrar a PostgreSQL.')

doc.add_page_break()
add_title('15. Conclusiones y mejoras futuras')
add_paragraph('La práctica fue desarrollada como una solución RESTful completa con dos casos funcionales. Se incorporaron datos de prueba, documentación Swagger/ReDoc, autenticación, filtros, paginación, permisos, throttling, CORS, colección Postman y una vista gráfica. El proyecto cumple los requisitos centrales de diseño y puede ser extendido para un entorno productivo.')
add_title('Mejoras futuras', 2)
add_bullets([
    'Configurar HTTPS obligatorio.',
    'Migrar SQLite a PostgreSQL.',
    'Agregar Redis para cache, throttling distribuido y sesiones.',
    'Implementar expiración real de tokens y rotación de JWT.',
    'Agregar auditoría persistente y logs centralizados.',
    'Integrar CI/CD y despliegue automatizado.',
    'Aumentar cobertura de pruebas por encima del 80 %.',
    'Agregar pruebas de carga para 10,000 y 50,000 usuarios.',
])
add_title('Entregables finales', 2)
add_bullets([
    'Código completo de las APIs.',
    'Vista gráfica principal.',
    'Informe técnico en formato Word.',
    'Informe técnico en PDF.',
    'README.md.',
    'requirements.txt.',
    '.gitignore.',
    'populate_data.py.',
    'postman_collection.json.',
    'Capturas de evidencia.',
])

doc.save(OUT)
print(OUT)
