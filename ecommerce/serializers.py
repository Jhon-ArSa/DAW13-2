from decimal import Decimal
from datetime import timedelta
from django.utils import timezone
from rest_framework import serializers
from .models import Categoria, Producto, Resena, Carrito, ItemCarrito, Orden, ItemOrden


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ('id', 'nombre', 'descripcion', 'imagen')


class ProductoSerializer(serializers.HyperlinkedModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    precio_con_descuento = serializers.ReadOnlyField()
    rating_promedio = serializers.SerializerMethodField()
    disponible = serializers.ReadOnlyField()
    vendedor = serializers.HyperlinkedRelatedField(read_only=True, view_name='ecommerce:usuario-detail')

    class Meta:
        model = Producto
        fields = ('url', 'id', 'sku', 'nombre', 'descripcion', 'marca', 'categoria', 'vendedor', 'precio',
                  'descuento', 'precio_con_descuento', 'stock', 'imagenes', 'especificaciones',
                  'rating_promedio', 'disponible', 'fecha_creacion')
        extra_kwargs = {'url': {'view_name': 'ecommerce:producto-detail'}}

    def get_rating_promedio(self, obj):
        resenas = obj.resenas.all()
        if not resenas:
            return 0
        return round(sum(r.calificacion for r in resenas) / resenas.count(), 2)


class ResenaSerializer(serializers.ModelSerializer):
    es_compra_verificada = serializers.SerializerMethodField()

    class Meta:
        model = Resena
        fields = ('id', 'usuario', 'producto', 'calificacion', 'titulo', 'comentario',
                  'fecha_creacion', 'es_compra_verificada')
        read_only_fields = ('usuario', 'fecha_creacion')

    def validate_calificacion(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('La calificacion debe estar entre 1 y 5.')
        return value

    def validate(self, attrs):
        request = self.context['request']
        producto = attrs.get('producto')
        if not Orden.objects.filter(usuario=request.user, estado__in=('pagada', 'enviada', 'entregada'),
                                     items__producto=producto).exists():
            raise serializers.ValidationError('Solo puedes resenar productos que hayas comprado.')
        if Resena.objects.filter(usuario=request.user, producto=producto).exists():
            raise serializers.ValidationError('Ya existe una resena para este producto.')
        return attrs

    def get_es_compra_verificada(self, obj):
        return Orden.objects.filter(usuario=obj.usuario, items__producto=obj.producto,
                                    estado__in=('pagada', 'enviada', 'entregada')).exists()


class ItemCarritoSerializer(serializers.ModelSerializer):
    producto = serializers.PrimaryKeyRelatedField(queryset=Producto.objects.all())

    class Meta:
        model = ItemCarrito
        fields = ('id', 'producto', 'cantidad')

    def validate(self, attrs):
        if attrs['cantidad'] > attrs['producto'].stock:
            raise serializers.ValidationError('La cantidad excede el stock disponible.')
        return attrs


class CarritoSerializer(serializers.ModelSerializer):
    items = ItemCarritoSerializer(many=True, read_only=True)
    subtotal = serializers.SerializerMethodField()
    impuestos = serializers.SerializerMethodField()
    total = serializers.SerializerMethodField()
    total_con_descuento = serializers.SerializerMethodField()
    cantidad_items = serializers.SerializerMethodField()

    class Meta:
        model = Carrito
        fields = ('id', 'usuario', 'items', 'subtotal', 'impuestos', 'total',
                  'total_con_descuento', 'cantidad_items', 'activo')
        read_only_fields = ('usuario', 'activo')

    def get_subtotal(self, obj):
        return sum((i.producto.precio * i.cantidad for i in obj.items.all()), Decimal('0'))

    def get_impuestos(self, obj):
        return round(self.get_subtotal(obj) * Decimal('0.18'), 2)

    def get_total(self, obj):
        return self.get_subtotal(obj) + self.get_impuestos(obj)

    def get_total_con_descuento(self, obj):
        subtotal = sum((i.producto.precio_con_descuento * i.cantidad for i in obj.items.all()), Decimal('0'))
        return round(subtotal + subtotal * Decimal('0.18'), 2)

    def get_cantidad_items(self, obj):
        return sum(i.cantidad for i in obj.items.all())


class ItemOrdenSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemOrden
        fields = ('id', 'producto', 'cantidad', 'precio_compra')


class OrdenSerializer(serializers.ModelSerializer):
    items = ItemOrdenSerializer(many=True, read_only=True)
    tiempo_estimado_entrega = serializers.SerializerMethodField()

    class Meta:
        model = Orden
        fields = ('id', 'usuario', 'items', 'direccion_envio', 'metodo_pago', 'estado',
                  'total', 'numero_seguimiento', 'fecha_creacion', 'tiempo_estimado_entrega')
        read_only_fields = ('usuario', 'total', 'numero_seguimiento', 'fecha_creacion')

    def get_tiempo_estimado_entrega(self, obj):
        return f'{(obj.fecha_creacion + timedelta(days=3)).date()} - {(obj.fecha_creacion + timedelta(days=5)).date()}'
