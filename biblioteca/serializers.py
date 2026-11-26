from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import serializers
from .models import Autor, Libro, PerfilBiblioteca, Prestamo


class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = ('id', 'nombre', 'nacionalidad', 'biografia')


class LibroSerializer(serializers.HyperlinkedModelSerializer):
    autor = AutorSerializer()
    disponible = serializers.ReadOnlyField()
    ubicacion = serializers.SerializerMethodField()

    class Meta:
        model = Libro
        fields = ('url', 'id', 'isbn', 'titulo', 'autor', 'editorial', 'anio', 'categoria', 'stock', 'ubicacion', 'disponible')
        extra_kwargs = {'url': {'view_name': 'biblioteca:libro-detail'}}

    def get_ubicacion(self, obj):
        return {'estante': obj.estante, 'piso': obj.piso}

    def create(self, validated_data):
        autor_data = validated_data.pop('autor')
        autor, _ = Autor.objects.get_or_create(nombre=autor_data['nombre'], defaults=autor_data)
        return Libro.objects.create(autor=autor, **validated_data)


class PrestamoSerializer(serializers.ModelSerializer):
    dias_restantes = serializers.SerializerMethodField()
    multa = serializers.SerializerMethodField()

    class Meta:
        model = Prestamo
        fields = ('id', 'usuario', 'libro', 'fecha_prestamo', 'fecha_devolucion', 'estado', 'dias_restantes', 'multa')
        read_only_fields = ('fecha_prestamo', 'estado')

    def validate(self, attrs):
        usuario = attrs.get('usuario')
        libro = attrs.get('libro')
        if usuario and usuario.prestamos_biblioteca.filter(estado='activo').count() >= 5:
            raise serializers.ValidationError('El usuario ya tiene 5 prestamos activos.')
        if libro and libro.stock <= 0:
            raise serializers.ValidationError('El libro no tiene stock disponible.')
        return attrs

    def get_dias_restantes(self, obj):
        return (obj.fecha_devolucion - timezone.localdate()).days

    def get_multa(self, obj):
        dias = -(obj.fecha_devolucion - timezone.localdate()).days
        return '%.2f' % (dias * 2 if obj.estado == 'vencido' or dias > 0 else 0)


class UsuarioBibliotecaSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(source='first_name', read_only=True)
    tipo = serializers.SerializerMethodField()
    carrera = serializers.SerializerMethodField()
    email = serializers.EmailField(read_only=True)
    telefono = serializers.SerializerMethodField()
    historial_prestamos = PrestamoSerializer(source='prestamos_biblioteca', many=True, read_only=True)
    prestamos_activos = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'nombre', 'tipo', 'carrera', 'email', 'telefono', 'historial_prestamos', 'prestamos_activos')

    def get_tipo(self, obj):
        return getattr(getattr(obj, 'perfil_biblioteca', None), 'tipo', '')

    def get_carrera(self, obj):
        return getattr(getattr(obj, 'perfil_biblioteca', None), 'carrera', '')

    def get_telefono(self, obj):
        return getattr(getattr(obj, 'perfil_biblioteca', None), 'telefono', '')

    def get_prestamos_activos(self, obj):
        return obj.prestamos_biblioteca.filter(estado='activo').count()
