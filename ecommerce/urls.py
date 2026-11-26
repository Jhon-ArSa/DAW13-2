from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAdminUser
from rest_framework.routers import DefaultRouter
from django.contrib.auth.models import User
from .views import ProductoViewSet, ResenaViewSet, CarritoViewSet, OrdenViewSet


class UsuarioSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = ('url', 'id', 'username', 'first_name', 'email')
        extra_kwargs = {'url': {'view_name': 'ecommerce:usuario-detail'}}


class UsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAdminUser]


router = DefaultRouter()
router.register('productos', ProductoViewSet, basename='producto')
router.register('resenas', ResenaViewSet, basename='resena')
router.register('carrito', CarritoViewSet, basename='carrito')
router.register('ordenes', OrdenViewSet, basename='orden')
router.register('usuarios', UsuarioViewSet, basename='usuario')
urlpatterns = router.urls
