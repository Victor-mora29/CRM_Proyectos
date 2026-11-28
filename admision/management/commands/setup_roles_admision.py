from django.core.management.base import BaseCommand
from admision.models import Rol

class Command(BaseCommand):
    help = 'Crea los 4 roles base del sistema de Admisión'

    def handle(self, *args, **kwargs):
        roles = ['Administrador', 'Personal de Admisión', 'Evaluador', 'Revisor de Documentos']
        for nombre in roles:
            rol, created = Rol.objects.get_or_create(nombre=nombre, defaults={'descripcion': f'Rol de {nombre}'})
            if created:
                self.stdout.write(self.style.SUCCESS(f'Rol "{nombre}" creado exitosamente.'))