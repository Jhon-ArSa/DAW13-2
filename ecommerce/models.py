from decimal import Decimal
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    imagen = models.URLField(blank=True)

    def __str__(self):
        return self.nombre


class PerfilVendedor(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='perfil_vendedor')
    nombre_tienda = models.CharField(max_length=150)
    vendedor_activo = models.BooleanField(default=True)


class Producto(models.Model):
    sku = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    marca = models.CharField(max_length=100)
    categoria = models.ForeignKey(Categoria, related_name='productos', on_delete=models.PROTECT)
    vendedor = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='productos_vendidos', on_delete=models.CASCADE)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0'))
    stock = models.PositiveIntegerField(default=0)
    imagenes = models.JSONField(default=list, blank=True)
    especificaciones = models.JSONField(default=dict, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha_creacion']

    @property
    def precio_con_descuento(self):
        return self.precio * (Decimal('1') - self.descuento / Decimal('100'))

    @property
    def disponible(self):
        return self.stock > 0

    def __str__(self):
        return self.nombre


class Resena(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='resenas', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, related_name='resenas', on_delete=models.CASCADE)
    calificacion = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    titulo = models.CharField(max_length=150)
    comentario = models.TextField(blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('usuario', 'producto')


class Carrito(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, related_name='carrito', on_delete=models.CASCADE)
    activo = models.BooleanField(default=True)
    cupon = models.CharField(max_length=30, blank=True)


class ItemCarrito(models.Model):
    carrito = models.ForeignKey(Carrito, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)


class Orden(models.Model):
    ESTADOS = (('pendiente', 'Pendiente'), ('pagada', 'Pagada'), ('enviada', 'Enviada'), ('entregada', 'Entregada'), ('cancelada', 'Cancelada'))
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='ordenes', on_delete=models.CASCADE)
    direccion_envio = models.TextField()
    metodo_pago = models.CharField(max_length=50)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    numero_seguimiento = models.CharField(max_length=100, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)


class ItemOrden(models.Model):
    orden = models.ForeignKey(Orden, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2)
