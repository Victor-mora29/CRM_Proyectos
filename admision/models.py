from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Rol(models.Model):
    nombre = models.CharField(max_length=60, unique=True)
    descripcion = models.TextField()
    estado = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    id_rol = models.ForeignKey(Rol, on_delete=models.SET_NULL, null=True, blank=True)
    nombres = models.CharField(max_length=100, default='')
    apellidos = models.CharField(max_length=100, default='')
    telefono_corporativo = models.CharField(max_length=20, blank=True, null=True)
    cargo = models.CharField(max_length=100, blank=True, null=True)
    def __str__(self): return f"{self.nombres} {self.apellidos}"

class Persona(models.Model):
    # RF-AD05: Canales
    CANALES = [
        ('web', 'Página Web'), ('redes', 'Redes Sociales'), 
        ('ferias', 'Ferias'), ('visitas', 'Visitas')
    ]
    tipo_documento = models.CharField(max_length=20)
    numero_documento = models.CharField(max_length=20, unique=True)
    nombres = models.CharField(max_length=100)
    apellido_paterno = models.CharField(max_length=60)
    apellido_materno = models.CharField(max_length=60)
    fecha_nacimiento = models.DateField()
    sexo = models.CharField(max_length=20)
    telefono = models.CharField(max_length=20)
    correo = models.EmailField(max_length=120)
    direccion = models.CharField(max_length=200)
    
    # RF-AD05 y RF-AD07
    canal = models.CharField(max_length=20, choices=CANALES, default='web', verbose_name="Canal de Procedencia")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Asignado a")
    
    fecha_registro = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.nombres} {self.apellido_paterno}"

class ProgramaEstudio(models.Model): # RF-AD01
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField()
    duracion = models.CharField(max_length=50)
    estado = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class Convocatoria(models.Model): # RF-AD02
    nombre = models.CharField(max_length=100)
    anio = models.IntegerField()
    periodo = models.CharField(max_length=20)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    fecha_examen = models.DateField()
    estado = models.CharField(max_length=30)
    descripcion = models.TextField()
    def __str__(self): return f"{self.nombre} - {self.anio}"

class Vacante(models.Model): # RF-AD02
    id_convocatoria = models.ForeignKey(Convocatoria, on_delete=models.CASCADE)
    id_programa = models.ForeignKey(ProgramaEstudio, on_delete=models.CASCADE)
    cantidad_vacantes = models.IntegerField()
    observacion = models.TextField()
    class Meta: unique_together = ('id_convocatoria', 'id_programa')
    def __str__(self): return f"{self.id_programa.nombre}"

class ModalidadAdmision(models.Model): # RF-AD02
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    estado = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class TipoExoneracion(models.Model): # RF-AD02
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    estado = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class Postulacion(models.Model): # RF-AD11
    id_persona = models.ForeignKey(Persona, on_delete=models.CASCADE)
    id_vacante = models.ForeignKey(Vacante, on_delete=models.CASCADE)
    id_modalidad = models.ForeignKey(ModalidadAdmision, on_delete=models.CASCADE)
    id_tipo_exoneracion = models.ForeignKey(TipoExoneracion, on_delete=models.SET_NULL, null=True, blank=True)
    codigo_postulacion = models.CharField(max_length=30, unique=True)
    fecha_postulacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=30) # Pendiente, Inscrito, Observado, Admitido
    observacion = models.TextField(blank=True, null=True) # RF-AD13
    def __str__(self): return self.codigo_postulacion

class TipoDocumento(models.Model): # RF-AD12
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    obligatorio = models.BooleanField(default=True)
    estado = models.BooleanField(default=True)
    def __str__(self): return self.nombre

class DocumentoPostulante(models.Model): # RF-AD12 y AD13
    id_postulacion = models.ForeignKey(Postulacion, on_delete=models.CASCADE)
    id_tipo_documento = models.ForeignKey(TipoDocumento, on_delete=models.CASCADE)
    id_usuario_revisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    archivo = models.CharField(max_length=255)
    fecha_entrega = models.DateTimeField(auto_now_add=True)
    estado_revision = models.CharField(max_length=30) # Pendiente, Aprobado, Observado
    observacion = models.TextField()
    fecha_revision = models.DateTimeField(null=True, blank=True)
    def __str__(self): return f"Doc {self.id_tipo_documento.nombre}"

# --- AQUÍ ESTÁN LOS QUE FALTABAN ---
class Evaluacion(models.Model):
    id_postulacion = models.ForeignKey(Postulacion, on_delete=models.CASCADE)
    id_usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    tipo_evaluacion = models.CharField(max_length=100)
    fecha_evaluacion = models.DateTimeField(auto_now_add=True)
    puntaje_obtenido = models.DecimalField(max_digits=6, decimal_places=2)
    puntaje_maximo = models.DecimalField(max_digits=6, decimal_places=2)
    observacion = models.TextField()
    estado = models.CharField(max_length=30)
    def __str__(self): return f"Eval {self.id_postulacion.codigo_postulacion}"

class ResultadoAdmision(models.Model):
    id_postulacion = models.OneToOneField(Postulacion, on_delete=models.CASCADE)
    id_usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    resultado = models.CharField(max_length=30)
    puntaje_final = models.DecimalField(max_digits=6, decimal_places=2)
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    observacion = models.TextField()
    def __str__(self): return f"Resultado {self.id_postulacion.codigo_postulacion}"
# -----------------------------------

# NUEVOS MODELOS PARA RF-AD08, AD09 y AD14
class Comunicacion(models.Model):
    TIPOS = [('llamada', 'Llamada'), ('correo', 'Correo'), ('mensaje', 'Mensaje'), ('reunion', 'Reunión')]
    persona = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='comunicaciones')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    asunto = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    def __str__(self): return f"{self.tipo} con {self.persona.nombres}"

class Actividad(models.Model):
    TIPOS = [('charla', 'Charla'), ('visita', 'Visita'), ('orientacion', 'Orientación')]
    persona = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='actividades')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    descripcion = models.TextField()
    fecha_programada = models.DateTimeField()
    completada = models.BooleanField(default=False)
    def __str__(self): return f"{self.tipo} - {self.persona.nombres}"

# Signal
@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Perfil.objects.create(usuario=instance)