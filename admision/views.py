from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Persona, Postulacion, ProgramaEstudio, Convocatoria, Comunicacion, Actividad
from .forms import PersonaForm, PerfilForm, PostulacionForm, ComunicacionForm, ActividadForm

@login_required
def dashboard(request):
    context = {
        'total_personas': Persona.objects.count(),
        'total_postulaciones': Postulacion.objects.count(),
        'total_admitidos': Postulacion.objects.filter(estado__iexact='admitido').count(),
        'total_pendientes': Postulacion.objects.filter(estado__iexact='pendiente').count(),
        'ultimos_postulantes': Persona.objects.order_by('-fecha_registro')[:5],
        'ultimas_postulaciones': Postulacion.objects.order_by('-fecha_postulacion')[:5],
    }
    return render(request, 'admision/dashboard.html', context)

@login_required
def perfil_usuario(request):
    perfil = request.user.perfil
    if request.method == 'POST':
        form = PerfilForm(request.POST, instance=perfil)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil actualizado correctamente.")
            return redirect('perfil')
    else:
        form = PerfilForm(instance=perfil)
    return render(request, 'admision/perfil.html', {'form': form})

# --- RF-AD03, AD06: LISTA DE INTERESADOS CON SEGMENTACIÓN ---
@login_required
def lista_postulantes(request):
    query = request.GET.get('q', '')
    canal_filtro = request.GET.get('canal', '')
    
    lista = Persona.objects.all().order_by('-fecha_registro')
    
    if query:
        lista = lista.filter(Q(numero_documento__icontains=query) | Q(nombres__icontains=query) | Q(apellido_paterno__icontains=query))
    if canal_filtro:
        lista = lista.filter(canal=canal_filtro)
        
    paginator = Paginator(lista, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'admision/persona_list.html', {'page_obj': page_obj, 'query': query, 'canal_filtro': canal_filtro})

@login_required
def persona_create(request):
    form = PersonaForm(request.POST or None)
    if form.is_valid():
        postulante = form.save()
        messages.success(request, f"El interesado {postulante.nombres} fue registrado.")
        return redirect('lista_postulantes')
    return render(request, 'admision/persona_form.html', {'form': form, 'titulo': 'Registrar Interesado'})

# --- RF-AD08, AD09, AD14: FICHA DEL INTERESADO ---
@login_required
def persona_detail(request, pk):
    persona = get_object_or_404(Persona, pk=pk)
    comunicaciones = persona.comunicaciones.all().order_by('-fecha')
    actividades = persona.actividades.all().order_by('fecha_programada')
    
    form_comunicacion = ComunicacionForm()
    form_actividad = ActividadForm()

    if request.method == 'POST':
        if 'guardar_comunicacion' in request.POST:
            form_comunicacion = ComunicacionForm(request.POST)
            if form_comunicacion.is_valid():
                com = form_comunicacion.save(commit=False)
                com.persona = persona
                com.usuario = request.user
                com.save()
                messages.success(request, "Comunicación registrada.")
                return redirect('persona_detail', pk=pk)
        
        elif 'guardar_actividad' in request.POST:
            form_actividad = ActividadForm(request.POST)
            if form_actividad.is_valid():
                act = form_actividad.save(commit=False)
                act.persona = persona
                act.save()
                messages.success(request, "Actividad programada.")
                return redirect('persona_detail', pk=pk)

    return render(request, 'admision/persona_detail.html', {
        'persona': persona, 'comunicaciones': comunicaciones, 'actividades': actividades,
        'form_comunicacion': form_comunicacion, 'form_actividad': form_actividad
    })

@login_required
def persona_update(request, pk):
    persona = get_object_or_404(Persona, pk=pk)
    form = PersonaForm(request.POST or None, instance=persona)
    if form.is_valid():
        form.save()
        messages.success(request, f"Datos actualizados.")
        return redirect('lista_postulantes')
    return render(request, 'admision/persona_form.html', {'form': form, 'titulo': 'Editar Interesado'})

@login_required
def persona_delete(request, pk):
    persona = get_object_or_404(Persona, pk=pk)
    if request.method == 'POST':
        persona.delete()
        messages.success(request, "Interesado eliminado.")
        return redirect('lista_postulantes')
    return render(request, 'admision/persona_confirm_delete.html', {'persona': persona})

# --- RF-AD04: FORMULARIO PÚBLICO ---
def formulario_publico(request):
    if request.method == 'POST':
        form = PersonaForm(request.POST)
        if form.is_valid():
            interesado = form.save(commit=False)
            interesado.canal = 'web'
            interesado.save()
            return render(request, 'admision/publico_exito.html')
    else:
        form = PersonaForm()
    return render(request, 'admision/publico_form.html', {'form': form})

# --- RF-AD10: TABLERO KANBAN ---
@login_required
def tablero_kanban(request):
    return render(request, 'admision/kanban.html', {
        'pendientes': Postulacion.objects.filter(estado__iexact='pendiente'),
        'inscritos': Postulacion.objects.filter(estado__iexact='inscrito'),
        'observados': Postulacion.objects.filter(estado__iexact='observado'),
        'admitidos': Postulacion.objects.filter(estado__iexact='admitido'),
    })

# --- CRUD POSTULACIONES (RF-AD11) ---
@login_required
def postulacion_create(request):
    form = PostulacionForm(request.POST or None)
    if form.is_valid():
        postulacion = form.save()
        messages.success(request, f"Postulación {postulacion.codigo_postulacion} registrada.")
        return redirect('lista_postulaciones')
    return render(request, 'admision/postulacion_form.html', {'form': form, 'titulo': 'Nueva Postulación'})

@login_required
def lista_postulaciones(request):
    query = request.GET.get('q', '')
    lista = Postulacion.objects.all().order_by('-fecha_postulacion')
    if query:
        lista = lista.filter(Q(codigo_postulacion__icontains=query) | Q(id_persona__nombres__icontains=query))
    
    paginator = Paginator(lista, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'admision/postulacion_list.html', {'page_obj': page_obj, 'query': query})

@login_required
def postulacion_update(request, pk):
    postulacion = get_object_or_404(Postulacion, pk=pk)
    form = PostulacionForm(request.POST or None, instance=postulacion)
    if form.is_valid():
        form.save()
        messages.success(request, f"Postulación actualizada.")
        return redirect('lista_postulaciones')
    return render(request, 'admision/postulacion_form.html', {'form': form, 'titulo': 'Editar Postulación'})