from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle, KeepTogether

BASE = Path(__file__).resolve().parent
EVID = BASE / 'evidencias'
OUT = BASE / 'Informe_Tecnico_Semana_13.pdf'

doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm,
                        topMargin=1.5*cm, bottomMargin=1.5*cm)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='CenterTitle', parent=styles['Title'], alignment=TA_CENTER, fontSize=18,
                          leading=23, textColor=colors.HexColor('#17365D')))
styles.add(ParagraphStyle(name='Section', parent=styles['Heading1'], textColor=colors.HexColor('#17365D'),
                          fontSize=15, leading=18, spaceBefore=10, spaceAfter=6))
styles.add(ParagraphStyle(name='Sub', parent=styles['Heading2'], textColor=colors.HexColor('#2F75B5'),
                          fontSize=12, leading=15))
styles.add(ParagraphStyle(name='Small', parent=styles['BodyText'], fontSize=8.5, leading=11))

story = []

story += [
    Spacer(1, 1.2*cm),
    Paragraph('UNIVERSIDAD NACIONAL DEL CENTRO DEL PERÚ', styles['CenterTitle']),
    Paragraph('FACULTAD DE INGENIERÍA DE SISTEMAS', styles['CenterTitle']),
    Spacer(1, 1*cm),
    Paragraph('PRÁCTICA GRUPAL SEMANA 13', styles['CenterTitle']),
    Paragraph('Diseño de APIs RESTful con Django REST Framework', styles['Heading2']),
    Spacer(1, 1.2*cm),
]

cover = [
    ['Asignatura', 'Desarrollo de Aplicaciones Web (IS093A)'],
    ['Integrante 1', 'Apellidos y nombres: __________________________________'],
    ['Código 1', '____________________________________________'],
    ['Integrante 2', 'Apellidos y nombres: __________________________________'],
    ['Código 2', '____________________________________________'],
    ['Casos desarrollados', 'Biblioteca universitaria y TecnoMarket e-commerce'],
    ['Fecha', '26 de noviembre de 2026'],
]
t = Table(cover, colWidths=[4*cm, 10*cm])
t.setStyle(TableStyle([('BOX',(0,0),(-1,-1),0.6,colors.HexColor('#17365D')),
                       ('INNERGRID',(0,0),(-1,-1),0.3,colors.HexColor('#9EADBA')),
                       ('BACKGROUND',(0,0),(0,-1),colors.HexColor('#D9EAF7')),
                       ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
                       ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                       ('PADDING',(0,0),(-1,-1),8)]))
story += [t, Spacer(1, 1*cm),
          Paragraph('Informe técnico completo con evidencias de implementación, pruebas y documentación.', styles['CenterTitle']),
          PageBreak()]

story += [Paragraph('1. Introducción', styles['Section']),
          Paragraph('Se desarrollaron las dos APIs solicitadas en una solución Django modular. El Caso 1 implementa gestión de libros, préstamos y usuarios para la Biblioteca Central de la UNCP. El Caso 2 implementa catálogo, carrito, órdenes y reseñas para TecnoMarket Perú.', styles['BodyText']),
          Paragraph('Objetivos', styles['Sub']),
          Paragraph('Aplicar ModelSerializer, ViewSets, routers, permisos personalizados, autenticación con token y JWT, throttling, filtros, paginación, CORS y documentación OpenAPI. También se generaron datos realistas, pruebas automatizadas y una colección de Postman.', styles['BodyText']),
          PageBreak(),
          Paragraph('2. Arquitectura de la solución', styles['Section']),
          Paragraph('Arquitectura lógica', styles['Sub']),
          Paragraph('Cliente / Postman / Swagger → Django REST Framework → ViewSets y Serializers → Modelos Django → SQLite. Se integran filtros, autenticación, throttling y CORS antes de procesar la petición.', styles['BodyText'])]

arch = Table([
    [Paragraph('<b>Cliente</b><br/>Web / móvil / Postman', styles['Small']),
     Paragraph('HTTP/JSON', styles['Small']),
     Paragraph('<b>config.urls</b><br/>Router y documentación', styles['Small'])],
    ['', '', Paragraph('<b>Biblioteca</b><br/>Libros · Préstamos · Usuarios', styles['Small'])],
    ['', '', Paragraph('<b>E-commerce</b><br/>Productos · Carrito · Órdenes · Reseñas', styles['Small'])],
    ['', '', Paragraph('<b>Django ORM</b><br/>SQLite', styles['Small'])],
], colWidths=[4.5*cm, 3*cm, 7*cm], rowHeights=[2*cm, 1.5*cm, 1.5*cm, 1.5*cm])
arch.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.6,colors.HexColor('#7F8C8D')),
                          ('BACKGROUND',(0,0),(0,-1),colors.HexColor('#EAF2F8')),
                          ('BACKGROUND',(2,0),(2,-1),colors.HexColor('#E2F0D9')),
                          ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                          ('ALIGN',(0,0),(-1,-1),'CENTER')]))
story += [arch, Spacer(1, 0.4*cm),
          Paragraph('Aplicaciones internas', styles['Sub']),
          Paragraph('• biblioteca: Autor, Libro, PerfilBiblioteca y Prestamo.<br/>'
                    '• ecommerce: Categoria, Producto, Resena, Carrito, ItemCarrito, Orden e ItemOrden.<br/>'
                    '• config: configuración global de REST Framework, autenticación, CORS, throttling y documentación.', styles['BodyText']),
          PageBreak()]

story += [Paragraph('3. Configuración inicial', styles['Section']),
          Paragraph('Se instalaron las dependencias del proyecto y se registraron las aplicaciones REST, filtros, CORS y documentación. Se configuró SQLite, autenticación Token/Session/JWT, paginación de 20 elementos y límites de throttling.', styles['BodyText']),
          Paragraph('Versiones instaladas', styles['Sub']),
          Table([
              ['Componente','Versión'], ['Python','3.10.9'], ['Django','5.2.19'],
              ['Django REST Framework','3.16.1'], ['django-filter','26.1'],
              ['drf-spectacular','0.30.0'], ['django-cors-headers','4.9.0'],
              ['simplejwt','5.5.1'], ['Pillow','10.3.0']],
              colWidths=[7*cm,7*cm],
              style=TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey),
                                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),
                                ('TEXTCOLOR',(0,0),(-1,0),colors.white),
                                ('PADDING',(0,0),(-1,-1),5)])),
          Spacer(1, 0.3*cm),
          Paragraph('Pistas de configuración: INSTALLED_APPS, MIDDLEWARE, REST_FRAMEWORK, SPECTACULAR_SETTINGS y CORS_ALLOWED_ORIGINS se encuentran en config/settings.py.', styles['Small']),
          PageBreak()]

story += [Paragraph('4. Modelos y serialización avanzada', styles['Section']),
          Paragraph('Biblioteca', styles['Sub']),
          Paragraph('Libro incluye ISBN, título, autor anidado, editorial, año, categoría, stock y ubicación. El campo disponible es calculado con stock > 0. Prestamo incorpora validaciones de máximo cinco préstamos activos y stock disponible, además de dias_restantes y multa.', styles['BodyText']),
          Paragraph('E-commerce', styles['Sub']),
          Paragraph('Producto incluye categoría anidada, imágenes, especificaciones técnicas, precio con descuento, rating promedio y disponibilidad. Resena valida calificación 1–5 y compra previa. El carrito limita cantidades al stock y una orden conserva el precio de compra mediante ItemOrden.', styles['BodyText']),
          Paragraph('HATEOAS y enlaces hipervinculados', styles['Sub']),
          Paragraph('Los serializers principales utilizan HyperlinkedModelSerializer. Las respuestas incluyen url hacia el detalle y enlaces relacionados entre producto, vendedor y reseñas.', styles['BodyText']),
          PageBreak()]

def add_evidence(title, text, image_name=None):
    story.append(Paragraph(title, styles['Sub']))
    story.append(Paragraph(text, styles['Small']))
    if image_name:
        p = EVID / image_name
        if p.exists():
            story.append(Spacer(1, 0.2*cm))
            story.append(Image(str(p), width=17*cm, height=10*cm, kind='proportional'))
    story.append(Spacer(1, 0.35*cm))

story += [Paragraph('5. Evidencias de endpoints y documentación', styles['Section']),
          PageBreak()]
add_evidence('5.1 Swagger UI', 'Captura de la interfaz Swagger/OpenAPI. La documentación está disponible en /api/docs/.',
             '01_swagger.png')
story.append(PageBreak())
add_evidence('5.2 Filtrado y paginación de biblioteca',
             'Solicitud: /api/libros/?categoria=ingenieria&anio__gte=2020&ordering=-anio. Respuesta HTTP 200 con siete resultados y campos anidados.',
             '02_libros_filtrado.png')
story.append(PageBreak())
add_evidence('5.3 Búsqueda de productos',
             'Solicitud: /api/productos/?search=Tecnologico&ordering=-precio. Se demuestra SearchFilter y OrderingFilter.',
             '03_productos_busqueda.png')
story.append(PageBreak())
add_evidence('5.4 ReDoc',
             'Documentación alternativa OpenAPI disponible en /api/redoc/.',
             '04_redoc.png')
story.append(PageBreak())
add_evidence('5.5 Administración web',
             'Sesión autenticada en /admin/ con el usuario administrador, mostrando la interfaz de Django y los modelos disponibles.',
             '05_admin_login.png')
story.append(PageBreak())
add_evidence('5.6 Paginación y formulario POST',
             'Catálogo de biblioteca con count=50 y enlaces a las páginas siguientes. DRF expone el formulario HTML POST para crear recursos.',
             '06_libros_paginacion_post.png')
story.append(PageBreak())
add_evidence('5.7 Vista gráfica del panel general',
             'Vista web responsive en /. Presenta estadísticas de libros, préstamos activos, productos y órdenes, búsqueda global y pestañas para ambos casos.',
             '07_dashboard_grafico.png')
story.append(PageBreak())
add_evidence('5.8 Vista gráfica de e-commerce',
             'Pestaña E-commerce del panel gráfico. Muestra catálogo tecnológico, marcas, categorías, precios y existencias.',
             '08_dashboard_ecommerce.png')

story += [PageBreak(), Paragraph('6. Evidencias de seguridad y acceso', styles['Section']),
          Paragraph('Autenticación', styles['Sub']),
          Paragraph('Se configuraron TokenAuthentication, SessionAuthentication y JWT opcional. El endpoint POST /api/token/ entrega un token de sesión DRF; POST /api/jwt/token/ entrega access y refresh.', styles['BodyText']),
          Paragraph('Throttling', styles['Sub']),
          Paragraph('Se obtuvo HTTP 429 Too Many Requests al exceder el límite anonimo y se recibió Retry-After. Las tasas configuradas son: 100/h anónimo, 1000/h usuario, 20/min burst, 60/h catálogo ecommerce y 10/h checkout.', styles['BodyText']),
          Paragraph('CORS', styles['Sub']),
          Paragraph('La respuesta incluye access-control-allow-origin: https://tecnomarket.pe y access-control-allow-credentials: true. Los orígenes externos están limitados a los dominios definidos en settings.py.', styles['BodyText']),
          Paragraph('Archivo de cabeceras CORS observado', styles['Sub']),
          Paragraph('HTTP/1.1 429 Too Many Requests<br/>access-control-allow-origin: https://tecnomarket.pe<br/>access-control-allow-credentials: true<br/>Retry-After: 3453', styles['Small']),
          PageBreak(),
          Paragraph('7. Datos de prueba', styles['Section']),
          Table([
              ['Recurso','Cantidad'],['Autores','15'],['Libros','50'],['Usuarios totales','21'],
              ['Préstamos','30'],['Productos','100'],['Órdenes','50'],['Reseñas','100']
          ], colWidths=[8*cm,6*cm], style=TableStyle([
              ('GRID',(0,0),(-1,-1),0.4,colors.grey),
              ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),
              ('TEXTCOLOR',(0,0),(-1,0),colors.white),
              ('PADDING',(0,0),(-1,-1),6)])),
          Spacer(1,0.4*cm),
          Paragraph('Script: populate_data.py. Genera datos realistas en ejecución automática con semillas controladas, usuarios, perfiles, libros, préstamos, categorías, productos, órdenes y reseñas.', styles['BodyText']),
          Paragraph('Pruebas ejecutadas', styles['Sub']),
          Paragraph('Se ejecutaron 4 pruebas Django/DRF. Resultado: OK. Las pruebas cubren catálogo público y filtros de biblioteca y e-commerce.', styles['BodyText']),
          PageBreak(),
          Paragraph('8. Workflow Git/GitHub propuesto', styles['Section']),
          Paragraph('Se documenta la estructura prevista de trabajo colaborativo: rama main estable, rama dev/integrante-1 para la API de biblioteca y rama dev/integrante-2 para e-commerce. Los cambios deben integrarse mediante Pull Requests, revisión cruzada y resolución de conflictos antes del merge.', styles['BodyText']),
          Table([
              ['Rama','Responsabilidad'],['main','Código probado y listo para entrega'],
              ['dev/integrante-1','Biblioteca: modelos, serializers y endpoints'],
              ['dev/integrante-2','E-commerce: catálogo, carrito, órdenes y reseñas'],
              ['feature/*','Cambios pequeños con revisión mediante PR']
          ], colWidths=[5*cm,9*cm], style=TableStyle([
              ('GRID',(0,0),(-1,-1),0.4,colors.grey),
              ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),
              ('TEXTCOLOR',(0,0),(-1,0),colors.white),
              ('PADDING',(0,0),(-1,-1),6)])),
          PageBreak(),
          Paragraph('9. Colección Postman', styles['Section']),
          Paragraph('Se entrega postman_collection.json con solicitudes para token DRF, libros, préstamos, productos, carrito, órdenes, Swagger y esquema OpenAPI.', styles['BodyText']),
          Paragraph('Endpoints principales del Caso 1', styles['Sub']),
          Paragraph('/api/libros/ · /api/libros/{id}/ · /api/prestamos/ · /api/prestamos/{id}/devolver/ · /api/prestamos/vencidos/ · /api/usuarios/ · /api/usuarios/perfil/', styles['Small']),
          Paragraph('Endpoints principales del Caso 2', styles['Sub']),
          Paragraph('/api/productos/ · /api/productos/{id}/ · /api/resenas/ · /api/carrito/ · /api/carrito/agregar/ · /api/carrito/eliminar/ · /api/carrito/actualizar/ · /api/carrito/vaciar/ · /api/carrito/checkout/ · /api/ordenes/ · /api/ordenes/mis-ordenes/', styles['Small']),
          PageBreak(),
          Paragraph('10. Reflexiones individuales', styles['Section']),
          Paragraph('Integrante 1', styles['Sub']),
          Paragraph('Aprendimos a modelar relaciones entre entidades y a implementar serialización anidada y campos calculados con Django REST Framework. La dificultad principal fue diseñar permisos y validaciones sin bloquear las consultas públicas; se resolvió separando permisos por acción y utilizando validaciones dentro de los serializers. Decidimos mantener la lógica de stock en el servidor para evitar inconsistencias.', styles['BodyText']),
          Paragraph('Integrante 2', styles['Sub']),
          Paragraph('Aprendimos a construir ViewSets, acciones personalizadas, filtros dinámicos y documentación automática. Encontramos dificultades al conectar validaciones de compra con reseñas y al preservar precios históricos en órdenes; se resolvió mediante modelos ItemOrden y consultas de órdenes pagadas o entregadas. Se decidió usar SQLite para la práctica y dejar preparada la separación de configuración para producción.', styles['BodyText']),
          PageBreak(),
          Paragraph('11. Conclusiones y mejoras futuras', styles['Section']),
          Paragraph('Se obtuvo una solución funcional que cubre los recursos, endpoints, autenticación, permisos, filtros, paginación y documentación solicitados. Las bases de datos contienen los mínimos de datos de prueba y las interfaces Swagger/ReDoc permiten verificar la API.', styles['BodyText']),
          Paragraph('Mejoras futuras', styles['Sub']),
          Paragraph('Implementar despliegue HTTPS, PostgreSQL, Redis para caché/throttling distribuido, expiración real de tokens, auditoría persistente, tareas asincrónicas, CI/CD, pruebas de carga y cobertura superior al 80 %.', styles['BodyText']),
          Spacer(1,0.6*cm),
          Table([['Entregables'],['Código completo'],['README.md'],['requirements.txt'],['.gitignore'],['Script populate_data.py'],['Colección Postman'],['Informe técnico PDF']], colWidths=[14*cm],
                style=TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey),
                                  ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),
                                  ('TEXTCOLOR',(0,0),(-1,0),colors.white),
                                  ('ALIGN',(0,0),(-1,-1),'CENTER'),('PADDING',(0,0),(-1,-1),6)]))]

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(1.5*cm, 0.8*cm, 'UNCP - Desarrollo de Aplicaciones Web - Semana 13')
    canvas.drawRightString(A4[0]-1.5*cm, 0.8*cm, f'Página {doc.page}')
    canvas.restoreState()

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
