from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import *

# Integración transparente del Perfil (Según PDF)
class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    verbose_name_plural = 'Datos del Usuario (CRM)'

class UserAdmin(BaseUserAdmin):
    inlines = [PerfilInline]
    list_display = ('username', 'email', 'get_nombres', 'get_rol', 'is_active')

    def get_nombres(self, obj):
        return f"{obj.perfil.nombres} {obj.perfil.apellidos}" if hasattr(obj, 'perfil') else "-"
    def get_rol(self, obj):
        return obj.perfil.id_rol.nombre if hasattr(obj, 'perfil') and obj.perfil.id_rol else "Sin Rol"

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

# Registrar todas las demás tablas
models_to_register = [Rol, Persona, ProgramaEstudio, Convocatoria, Vacante, ModalidadAdmision, TipoExoneracion, Postulacion, TipoDocumento, DocumentoPostulante, Evaluacion, ResultadoAdmision]
for model in models_to_register:
    admin.site.register(model)