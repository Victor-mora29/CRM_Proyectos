from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from admision.models import *
from faker import Faker
import random

class Command(BaseCommand):
    help = 'Crea usuarios, roles y llena las tablas relacionales (Programas, Vacantes, etc.)'

    def handle(self, *args, **kwargs):
        fake = Faker('es_ES')
        
        # 1. Roles y Usuarios
        rol_admin, _ = Rol.objects.get_or_create(nombre='Administrador', defaults={'descripcion': 'Control total'})
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser('admin', 'admin@test.com', 'admin123')
            admin_user.perfil.nombres = "Administrador"
            admin_user.perfil.apellidos = "Sistema"
            admin_user.perfil.id_rol = rol_admin
            admin_user.perfil.save()

        # 2. Crear Programas de Estudio
        programas = ['Desarrollo de Sistemas de Información', 'Contabilidad', 'Enfermería Técnica']
        for p in programas:
            ProgramaEstudio.objects.get_or_create(
                codigo=fake.bothify(text='PROG-###'),
                defaults={'nombre': p, 'descripcion': f'Carrera de {p}', 'duracion': '3 años'}
            )

        # 3. Crear Convocatorias
        convocatoria, _ = Convocatoria.objects.get_or_create(
            nombre='Admisión 2026-I', 
            defaults={'anio': 2026, 'periodo': 'I', 'fecha_inicio': '2026-01-01', 'fecha_fin': '2026-03-01', 'fecha_examen': '2026-03-15', 'estado': 'Activa', 'descripcion': 'Proceso regular'}
        )

        # 4. Crear Vacantes (Relacionando Programas con Convocatoria)
        for prog in ProgramaEstudio.objects.all():
            Vacante.objects.get_or_create(
                id_convocatoria=convocatoria,
                id_programa=prog,
                defaults={'cantidad_vacantes': 30, 'observacion': 'Vacantes regulares'}
            )

        # 5. Crear Modalidades de Admisión
        modalidades = ['Ordinaria', 'Por exoneración', 'Ingreso extraordinario']
        for m in modalidades:
            ModalidadAdmision.objects.get_or_create(nombre=m, defaults={'descripcion': f'Ingreso {m}'})

        # 6. Crear Tipos de Exoneración
        exoneraciones = ['Deportista calificado', 'Primer puesto secundaria', 'Discapacidad']
        for e in exoneraciones:
            TipoExoneracion.objects.get_or_create(nombre=e, defaults={'descripcion': f'Exoneración por {e}'})

        # 7. Crear Postulantes (Personas)
        if Persona.objects.count() < 5:
            for _ in range(15):
                Persona.objects.create(
                    tipo_documento='DNI', 
                    numero_documento=fake.unique.random_number(digits=8), 
                    nombres=fake.first_name(), 
                    apellido_paterno=fake.last_name(), 
                    apellido_materno=fake.last_name(), 
                    fecha_nacimiento=fake.date_of_birth(minimum_age=15, maximum_age=25), 
                    sexo=random.choice(['M', 'F']), 
                    telefono=fake.phone_number()[:15], 
                    correo=fake.email(), 
                    direccion=fake.address()[:100]
                )
        
        self.stdout.write(self.style.SUCCESS('Datos generados. Ahora las vacantes y modalidades apareceran en el formulario.'))