from django.shortcuts import render
from django.db.models import Avg
from biblioteca.models import Libro, Prestamo, Autor
from ecommerce.models import Producto, Orden, Resena, Categoria


def dashboard(request):
    seccion = request.GET.get('seccion', 'biblioteca')
    consulta = request.GET.get('q', '').strip()

    libros = Libro.objects.select_related('autor').all()
    productos = Producto.objects.select_related('categoria', 'vendedor').annotate(
        rating_calculado=Avg('resenas__calificacion')
    )
    if consulta:
        libros = libros.filter(titulo__icontains=consulta)
        productos = productos.filter(nombre__icontains=consulta)

    context = {
        'seccion': seccion,
        'consulta': consulta,
        'libros': libros[:8],
        'productos': productos[:8],
        'stats': {
            'libros': Libro.objects.count(),
            'autores': Autor.objects.count(),
            'prestamos': Prestamo.objects.count(),
            'prestamos_activos': Prestamo.objects.filter(estado='activo').count(),
            'productos': Producto.objects.count(),
            'categorias': Categoria.objects.count(),
            'ordenes': Orden.objects.count(),
            'resenas': Resena.objects.count(),
        },
        'categorias_biblioteca': Libro.objects.exclude(categoria='').values_list('categoria', flat=True).distinct()[:8],
        'categorias_producto': Categoria.objects.all()[:8],
    }
    return render(request, 'dashboard.html', context)
