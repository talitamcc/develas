from datetime import date, timedelta 

from django.contrib import messages 

from django.contrib.auth import login 

from django.contrib.auth.decorators import login_required, permission_required 

from django.contrib.auth.forms import UserCreationForm 

from django.shortcuts import get_object_or_404, redirect, render 

from vagas.dados import MINHAS_SKILLS 

from vagas.forms import CandidaturaForm 

from vagas.models import Area, Candidatura, Empresa, Mentora, Vaga 

from vagas.regras import compatibilidade, skills_que_faltam 

def preparar(vaga): 

    """Anota na vaga o resultado das regras, para o template mostrar.""" 

    vaga.aberta = vaga.esta_aberta() 

    vaga.compatibilidade = compatibilidade(vaga.lista_de_skills(), MINHAS_SKILLS) 

    vaga.faltam = skills_que_faltam(vaga.lista_de_skills(), MINHAS_SKILLS) 

    return vaga 

def home(request): 

    abertas = Vaga.objects.filter(prazo__gte=date.today()) 

    destaques = [] 

    for vaga in abertas[:3]: 

        destaques.append(preparar(vaga)) 

    contexto = { 

        "total": abertas.count(), 

        "destaques": destaques, 

    } 

    return render(request, "vagas/home.html", contexto) 

def mural(request): 

    area = request.GET.get("area", "") 

    nivel = request.GET.get("nivel", "") 

    modalidade = request.GET.get("modalidade", "") 

    vagas = Vaga.objects.filter(prazo__gte=date.today()) 

    if area: 

        vagas = vagas.filter(area__nome=area) 

    if nivel: 

        vagas = vagas.filter(nivel=nivel) 

    if modalidade: 

        vagas = vagas.filter(modalidade=modalidade) 

    lista = [] 

    for vaga in vagas: 

        lista.append(preparar(vaga)) 

    contexto = { 

        "vagas": lista, 

        "total": len(lista), 

        "filtrando": area or nivel or modalidade, 

        "area": area, 

        "nivel": nivel, 

        "modalidade": modalidade, 

        "areas": Area.objects.all(), 

        "niveis": Vaga.NIVEIS, 

        "modalidades": Vaga.MODALIDADES, 

    } 

    return render(request, "vagas/mural.html", contexto) 

def detalhe(request, vaga_id): 

    vaga = get_object_or_404(Vaga, id=vaga_id) 

    candidatura = None 

    if request.user.is_authenticated: 

        candidatura = vaga.candidaturas.filter(candidata=request.user).first() 

    contexto = { 

        "vaga": preparar(vaga), 

        "candidatura": candidatura, 

    } 

    return render(request, "vagas/detalhe.html", contexto) 

@login_required 

def candidatar(request, vaga_id): 

    vaga = get_object_or_404(Vaga, id=vaga_id) 

    if not vaga.esta_aberta(): 

        messages.error(request, "Esta vaga já encerrou as inscrições.") 

        return redirect("detalhe", vaga_id=vaga.id) 

    if vaga.candidaturas.filter(candidata=request.user).exists(): 

        messages.info(request, "Você já se candidatou a esta vaga.") 

        return redirect("detalhe", vaga_id=vaga.id) 

    if request.method == "POST": 

        formulario = CandidaturaForm(request.POST) 

        if formulario.is_valid(): 

            candidatura = formulario.save(commit=False) 

            candidatura.candidata = request.user 

            candidatura.vaga = vaga 

            candidatura.save() 

            aviso = f"Candidatura enviada para {vaga.titulo}. Boa sorte!" 

            messages.success(request, aviso) 

            return redirect("minha_area") 

    else: 

        formulario = CandidaturaForm() 

    contexto = {"vaga": vaga, "form": formulario} 

    return render(request, "vagas/candidatar.html", contexto) 

def mentoras(request): 

    lista = Mentora.objects.filter(publicada=True) 

    so_disponiveis = request.GET.get("disponiveis") == "1" 

    if so_disponiveis: 

        lista = lista.filter(disponivel=True) 

    contexto = { 

        "mentoras": lista, 

        "total": lista.count(), 

        "so_disponiveis": so_disponiveis, 

    } 

    return render(request, "vagas/mentoras.html", contexto) 

def sobre(request): 

    contexto = { 

        "total": Vaga.objects.count(), 

        "empresas": Empresa.objects.count(), 

    } 

    return render(request, "vagas/sobre.html", contexto) 

def contato(request): 

    return render(request, "vagas/contato.html") 

def cadastro(request): 

    if request.method == "POST": 

        formulario = UserCreationForm(request.POST) 

        if formulario.is_valid(): 

            usuaria = formulario.save() 

            login(request, usuaria) 

            return redirect("minha_area") 

    else: 

        formulario = UserCreationForm() 

    return render(request, "registration/cadastro.html", {"form": formulario}) 

def nivel_de_acesso(usuaria): 

    """Devolve o nível de acesso da usuária, para mostrar na Minha área.""" 

    if usuaria.is_superuser: 

        return "Coordenação" 

    elif usuaria.is_staff: 

        return "Equipe" 

    else: 

        return "Candidata" 

@login_required 

def minha_area(request): 

    abertas = Vaga.objects.filter(prazo__gte=date.today()) 

    destaques = [] 

    for vaga in abertas[:3]: 

        destaques.append(preparar(vaga)) 

    contexto = { 

        "nivel": nivel_de_acesso(request.user), 

        "destaques": destaques, 

        "candidaturas": request.user.candidaturas.all(), 

    } 

    return render(request, "vagas/minha_area.html", contexto) 

@login_required 

@permission_required("vagas.change_vaga", raise_exception=True) 

def equipe(request): 

    hoje = date.today() 

    daqui_a_90_dias = hoje + timedelta(days=90) 

    contexto = { 

        "abertas": Vaga.objects.filter(prazo__gte=hoje).count(), 

        "fechando": Vaga.objects.filter(prazo__gte=hoje, prazo__lte=daqui_a_90_dias), 

        "sem_publicar": Mentora.objects.filter(publicada=False), 

    } 

    return render(request, "vagas/equipe.html", contexto) 