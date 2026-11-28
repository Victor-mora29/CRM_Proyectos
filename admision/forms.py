from django import forms
from .models import Persona, Perfil, Postulacion, Comunicacion, Actividad

class PersonaForm(forms.ModelForm):
    class Meta:
        model = Persona
        fields = '__all__'
        exclude = ['responsable'] # El responsable lo asigna el admin
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'nombres': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido_paterno': forms.TextInput(attrs={'class': 'form-control'}),
            'apellido_materno': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_documento': forms.TextInput(attrs={'class': 'form-control'}),
            'numero_documento': forms.TextInput(attrs={'class': 'form-control'}),
            'sexo': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'canal': forms.Select(attrs={'class': 'form-select'}),
        }

class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ['nombres', 'apellidos', 'telefono_corporativo', 'cargo']
        widgets = {f: forms.TextInput(attrs={'class': 'form-control'}) for f in fields}

class PostulacionForm(forms.ModelForm):
    class Meta:
        model = Postulacion
        fields = '__all__'
        widgets = {
            'id_persona': forms.Select(attrs={'class': 'form-select'}),
            'id_vacante': forms.Select(attrs={'class': 'form-select'}),
            'id_modalidad': forms.Select(attrs={'class': 'form-select'}),
            'id_tipo_exoneracion': forms.Select(attrs={'class': 'form-select'}),
            'codigo_postulacion': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.TextInput(attrs={'class': 'form-control'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ComunicacionForm(forms.ModelForm):
    class Meta:
        model = Comunicacion
        fields = ['tipo', 'asunto', 'descripcion']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'asunto': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class ActividadForm(forms.ModelForm):
    class Meta:
        model = Actividad
        fields = ['tipo', 'descripcion', 'fecha_programada']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'fecha_programada': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        }