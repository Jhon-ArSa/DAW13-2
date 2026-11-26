from django.contrib.auth.models import User
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Libro, Prestamo
from .serializers import LibroSerializer, PrestamoSerializer, UsuarioBibliotecaSerializer


class LibroViewSet(viewsets.ModelViewSet):
    queryset = Libro.objects.select_related('autor').all()
    serializer_class = LibroSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = {'categoria': ['exact'], 'anio': ['gte'], 'stock': ['gte']}
    search_fields = ('titulo', 'autor__nombre')
    ordering_fields = ('anio', 'titulo')

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update'):
            return [permissions.IsAuthenticated()]
        if self.action == 'destroy':
            return [permissions.IsAdminUser()]
        return [permissions.AllowAny()]


class PrestamoViewSet(viewsets.ModelViewSet):
    queryset = Prestamo.objects.select_related('usuario', 'libro').all()
    serializer_class = PrestamoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(usuario=self.request.user)
        return qs

    def perform_create(self, serializer):
        prestamo = serializer.save()
        prestamo.libro.stock = max(0, prestamo.libro.stock - 1)
        prestamo.libro.save(update_fields=['stock'])

    @action(detail=True, methods=['post'])
    def devolver(self, request, pk=None):
        if not request.user.is_staff:
            return Response({'detail': 'Solo bibliotecario o administrador puede devolver.'}, status=403)
        prestamo = self.get_object()
        prestamo.estado = 'devuelto'
        prestamo.save(update_fields=['estado'])
        prestamo.libro.stock += 1
        prestamo.libro.save(update_fields=['stock'])
        return Response(self.get_serializer(prestamo).data)

    @action(detail=False, methods=['get'])
    def vencidos(self, request):
        qs = self.get_queryset().filter(fecha_devolucion__lt=timezone.localdate()).exclude(estado='devuelto')
        return Response(self.get_serializer(qs, many=True).data)


class UsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.select_related('perfil_biblioteca').all()
    serializer_class = UsuarioBibliotecaSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_staff:
            qs = qs.filter(pk=self.request.user.pk)
        return qs

    @action(detail=False, methods=['get'])
    def perfil(self, request):
        return Response(self.get_serializer(request.user).data)
