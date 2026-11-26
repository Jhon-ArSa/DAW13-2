import os
import random
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from biblioteca.models import Autor, Libro, PerfilBiblioteca, Prestamo
from ecommerce.models import Categoria, Producto, Resena, Orden, ItemOrden, PerfilVendedor


random.seed(13)

admin, _ = User.objects.get_or_create(username='admin', defaults={'is_staff': True, 'is_superuser': True, 'email': 'admin@uncp.edu.pe'})
admin.set_password('Admin123!')
admin.save()

for i in range(1, 21):
    user, _ = User.objects.get_or_create(username=f'user{i}', defaults={'first_name': f'Usuario{i}', 'email': f'user{i}@uncp.edu.pe'})
    user.set_password('Usuario123!')
    user.save()
    PerfilBiblioteca.objects.get_or_create(usuario=user, defaults={
        'tipo': 'estudiante' if i <= 15 else 'docente',
        'carrera': 'Ingenieria de Sistemas',
        'telefono': f'999000{i:03d}',
    })

for i in range(1, 6):
    user = User.objects.get(username=f'user{i}')
    PerfilVendedor.objects.get_or_create(usuario=user, defaults={'nombre_tienda': f'Tienda Tecnologica {i}'})

autores = []
for i in range(1, 16):
    autores.append(Autor.objects.get_or_create(nombre=f'Autor Academico {i}', defaults={
        'nacionalidad': random.choice(['Peruana', 'Mexicana', 'Argentina', 'Chilena']),
        'biografia': f'Investigador especializado en area academica {i}.',
    })[0])

for i in range(1, 51):
    Libro.objects.update_or_create(isbn=f'978000{i:05d}', defaults={
        'titulo': f'Libro Academico {i}',
        'autor': random.choice(autores),
        'editorial': 'Editorial UNCP',
        'anio': random.randint(2018, 2026),
        'categoria': random.choice(['ingenieria', 'ciencias', 'literatura', 'gestion']),
        'stock': random.randint(1, 15),
        'estante': f'E-{i % 10}',
        'piso': str((i % 4) + 1),
    })

libros = list(Libro.objects.all())
usuarios = list(User.objects.filter(username__startswith='user'))
for i in range(30):
    usuario = usuarios[i % len(usuarios)]
    libro = libros[i % len(libros)]
    Prestamo.objects.get_or_create(usuario=usuario, libro=libro, defaults={
        'fecha_devolucion': timezone.localdate() + timedelta(days=random.choice([-10, 5, 15, 30]))
    })

categorias = []
for nombre in ['laptops', 'smartphones', 'componentes', 'accesorios']:
    categorias.append(Categoria.objects.get_or_create(nombre=nombre, defaults={
        'descripcion': f'Categoria de {nombre}',
        'imagen': 'https://placehold.co/600x400',
    })[0])

vendedores = list(User.objects.filter(username__startswith='user')[:5])
for i in range(1, 101):
    Producto.objects.update_or_create(sku=f'TM-{i:04d}', defaults={
        'nombre': f'Producto Tecnologico {i}',
        'descripcion': f'Descripcion comercial del producto tecnologico numero {i}.',
        'marca': random.choice(['Dell', 'HP', 'Lenovo', 'Samsung', 'Apple', 'Logitech']),
        'categoria': random.choice(categorias),
        'vendedor': random.choice(vendedores),
        'precio': random.randint(100, 3000) + 0.90,
        'descuento': random.choice([0, 5, 10, 15]),
        'stock': random.randint(5, 100),
        'imagenes': [f'https://placehold.co/800x800?text=Producto{i}'],
        'especificaciones': {'garantia': '12 meses', 'color': 'Negro', 'modelo': f'M-{i}'},
    })

productos = list(Producto.objects.all())
for i in range(50):
    usuario = usuarios[i % len(usuarios)]
    producto = productos[i % len(productos)]
    orden, created = Orden.objects.get_or_create(
        usuario=usuario,
        direccion_envio=f'Avenida Tecnologica {i + 1}, Lima',
        metodo_pago=random.choice(['tarjeta', 'yape', 'contraentrega']),
        defaults={'estado': random.choice(['pagada', 'enviada', 'entregada']), 'total': producto.precio}
    )
    ItemOrden.objects.get_or_create(orden=orden, producto=producto, defaults={
        'cantidad': random.randint(1, 3),
        'precio_compra': producto.precio,
    })

for i in range(100):
    usuario = usuarios[i % len(usuarios)]
    producto = productos[i % len(productos)]
    Resena.objects.update_or_create(usuario=usuario, producto=producto, defaults={
        'calificacion': random.randint(1, 5),
        'titulo': f'Resena verificada {i + 1}',
        'comentario': 'Producto probado y recibido conforme a la descripcion.',
    })

print('Datos poblados: 50 libros, 20 usuarios, 30 prestamos, 100 productos, 50 ordenes y 100 resenas.')
