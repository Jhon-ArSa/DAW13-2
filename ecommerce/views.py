from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Avg
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from .models import Producto, Resena, Carrito, ItemCarrito, Orden, ItemOrden
from .serializers import ProductoSerializer, ResenaSerializer, CarritoSerializer, OrdenSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related('categoria', 'vendedor').prefetch_related('resenas')
    serializer_class = ProductoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = {'categoria__nombre': ['exact'], 'marca': ['exact'], 'precio': ['gte', 'lte'], 'stock': ['gte']}
    search_fields = ('nombre', 'descripcion', 'marca')
    ordering_fields = ('precio', 'fecha_creacion')

    def get_queryset(self):
        qs = super().get_queryset().annotate(rating_modelo=Avg('resenas__calificacion'))
        categoria = self.request.query_params.get('categoria')
        marca = self.request.query_params.get('marca')
        precio_min = self.request.query_params.get('precio_min')
        precio_max = self.request.query_params.get('precio_max')
        disponible = self.request.query_params.get('disponible')
        if categoria:
            qs = qs.filter(categoria__nombre__iexact=categoria)
        if marca:
            qs = qs.filter(marca__iexact=marca)
        if precio_min:
            qs = qs.filter(precio__gte=precio_min)
        if precio_max:
            qs = qs.filter(precio__lte=precio_max)
        if disponible == 'true':
            qs = qs.filter(stock__gt=0)
        elif disponible == 'false':
            qs = qs.filter(stock=0)
        return qs

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        ordering = self.request.query_params.get('ordering')
        if ordering in ('rating_promedio', '-rating_promedio'):
            prefix = '-' if ordering.startswith('-') else ''
            queryset = queryset.order_by(f'{prefix}rating_modelo')
        return queryset

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update'):
            return [permissions.IsAuthenticated()]
        if self.action == 'destroy':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]

    @action(detail=True, methods=['get'])
    def resenas(self, request, pk=None):
        qs = Resena.objects.filter(producto=self.get_object())
        return Response(ResenaSerializer(qs, many=True, context={'request': request}).data)


class ResenaViewSet(viewsets.ModelViewSet):
    queryset = Resena.objects.select_related('usuario', 'producto').all()
    serializer_class = ResenaSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ('producto',)

    def get_permissions(self):
        if self.action in ('create',):
            return [permissions.IsAuthenticated()]
        if self.action in ('destroy', 'update', 'partial_update'):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class CarritoViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        return Response(CarritoSerializer(carrito, context={'request': request}).data)

    @action(detail=False, methods=['post'])
    def agregar(self, request):
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        producto_id = request.data.get('producto')
        cantidad = int(request.data.get('cantidad', 1))
        try:
            producto = Producto.objects.get(pk=producto_id)
        except (Producto.DoesNotExist, ValueError, TypeError):
            return Response({'detail': 'Producto no valido.'}, status=400)
        if cantidad < 1 or cantidad > producto.stock:
            return Response({'detail': 'Cantidad invalida.'}, status=400)
        item, created = ItemCarrito.objects.get_or_create(carrito=carrito, producto=producto)
        item.cantidad = item.cantidad + cantidad if not created else cantidad
        if item.cantidad > producto.stock:
            return Response({'detail': 'La cantidad excede el stock.'}, status=400)
        item.save()
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'])
    def eliminar(self, request):
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        carrito.items.filter(producto_id=request.data.get('producto')).delete()
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'])
    def actualizar(self, request):
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        try:
            item = carrito.items.get(producto_id=request.data.get('producto'))
            cantidad = int(request.data.get('cantidad'))
            if cantidad < 1 or cantidad > item.producto.stock:
                return Response({'detail': 'Cantidad invalida.'}, status=400)
            item.cantidad = cantidad
            item.save(update_fields=['cantidad'])
        except (ItemCarrito.DoesNotExist, ValueError, TypeError):
            return Response({'detail': 'Item no encontrado.'}, status=404)
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'])
    def vaciar(self, request):
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        carrito.items.all().delete()
        return Response(CarritoSerializer(carrito).data)

    @action(detail=False, methods=['post'], throttle_classes=[ScopedRateThrottle])
    def checkout(self, request):
        self.throttle_scope = 'checkout'
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        if not carrito.items.exists():
            return Response({'detail': 'El carrito esta vacio.'}, status=400)
        with transaction.atomic():
            total = sum((i.producto.precio_con_descuento * i.cantidad for i in carrito.items.all()), 0)
            orden = Orden.objects.create(usuario=request.user,
                                          direccion_envio=request.data.get('direccion_envio', ''),
                                          metodo_pago=request.data.get('metodo_pago', ''),
                                          total=total)
            for item in carrito.items.select_related('producto'):
                if item.cantidad > item.producto.stock:
                    raise ValueError('Stock insuficiente')
                ItemOrden.objects.create(orden=orden, producto=item.producto,
                                         cantidad=item.cantidad, precio_compra=item.producto.precio)
                item.producto.stock -= item.cantidad
                item.producto.save(update_fields=['stock'])
            carrito.items.all().delete()
        return Response(OrdenSerializer(orden).data, status=201)


class OrdenViewSet(viewsets.ModelViewSet):
    queryset = Orden.objects.select_related('usuario').prefetch_related('items__producto')
    serializer_class = OrdenSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(usuario=self.request.user)
        return qs

    @action(detail=False, methods=['get'])
    def mis_ordenes(self, request):
        qs = Orden.objects.filter(usuario=request.user).prefetch_related('items__producto')
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        orden = self.get_object()
        if orden.estado != 'pendiente':
            return Response({'detail': 'Solo se puede cancelar una orden pendiente.'}, status=400)
        orden.estado = 'cancelada'
        orden.save(update_fields=['estado'])
        return Response(self.get_serializer(orden).data)
