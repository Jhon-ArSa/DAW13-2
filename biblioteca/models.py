from django.conf import settings
from django.db import models


class Autor(models.Model):
    nombre = models.CharField(max_length=200)
    nacionalidad = models.CharField(max_length=100)
    biografia = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Libro(models.Model):
    isbn = models.CharField(max_length=20, unique=True)
    titulo = models.CharField(max_length=255)
    autor = models.ForeignKey(Autor, related_name='libros', on_delete=models.PROTECT)
    editorial = models.CharField(max_length=150)
    anio = models.PositiveIntegerField()
    categoria = models.CharField(max_length=100)
    stock = models.PositiveIntegerField(default=0)
    estante = models.CharField(max_length=50)
    piso = models.CharField(max_length=50)

    class Meta:
        ordering = ['titulo']

    @property
    def disponible(self):
        return self.stock > 0

    def __str__(self):
        return self.titulo


class PerfilBiblioteca(models.Model):
    TIPOS = (('estudiante', 'Estudiante'), ('docente', 'Docente'), ('administrador', 'Administrador'))
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil_biblioteca')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    carrera = models.CharField(max_length=150, blank=True)
    telefono = models.CharField(max_length=30, blank=True)

    def __str__(self):
        return f'{self.usuario.username} ({self.tipo})'


class Prestamo(models.Model):
    ESTADOS = (('activo', 'Activo'), ('devuelto', 'Devuelto'), ('vencido', 'Vencido'))
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='prestamos_biblioteca', on_delete=models.CASCADE)
    libro = models.ForeignKey(Libro, related_name='prestamos', on_delete=models.PROTECT)
    fecha_prestamo = models.DateField(auto_now_add=True)
    fecha_devolucion = models.DateField()
    estado = models.CharField(max_length=20, choices=ESTADOS, default='activo')

    class Meta:
        ordering = ['-fecha_prestamo']
