from django.core.management.base import BaseCommand
from django.db import connection
from django.contrib.auth.models import User
from admision.models import Persona, Postulacion, ProgramaEstudio, Convocatoria, Rol

class Command(BaseCommand):
    help = 'Verifica el estado del backend, la conexión a la base de datos y los registros del sistema'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('============================================='))
        self.stdout.write(self.style.WARNING('   INICIANDO VERIFICACION DEL BACKEND (CRM)   '))
        self.stdout.write(self.style.WARNING('============================================='))

        try:
            # 1. Verificar conexión a la base de datos
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            self.stdout.write(self.style.SUCCESS('[OK] Conexion a la base de datos SQLite: Exitosa'))

            # 2. Mostrar conteo de registros en las tablas principales
            self.stdout.write('\n--- ESTADO DE LAS TABLAS ---')
            self.stdout.write(f'[INFO] Usuarios nativos (Django User): {User.objects.count()}')
            self.stdout.write(f'[INFO] Roles configurados: {Rol.objects.count()}')
            self.stdout.write(f'[INFO] Postulantes (Personas): {Persona.objects.count()}')
            self.stdout.write(f'[INFO] Programas de Estudio: {ProgramaEstudio.objects.count()}')
            self.stdout.write(f'[INFO] Convocatorias: {Convocatoria.objects.count()}')
            self.stdout.write(f'[INFO] Postulaciones: {Postulacion.objects.count()}')

            # 3. Verificar que los Signals (post_save) del PDF estén funcionando
            # Si el signal funciona, cada User debe tener obligatoriamente un Perfil.
            usuarios_sin_perfil = User.objects.filter(perfil__isnull=True).count()
            self.stdout.write('\n--- VERIFICACION DE SIGNALS (PDF) ---')
            if usuarios_sin_perfil == 0:
                self.stdout.write(self.style.SUCCESS('[OK] Signals: Todos los usuarios tienen su Perfil (OneToOneField) creado.'))
            else:
                self.stdout.write(self.style.ERROR(f'[ERROR] Hay {usuarios_sin_perfil} usuarios sin Perfil. Revisa tu archivo apps.py o models.py.'))

            self.stdout.write(self.style.SUCCESS('\n[OK] VERIFICACION COMPLETADA. El sistema esta listo.'))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'[ERROR] ERROR CRITICO EN EL BACKEND: {e}'))