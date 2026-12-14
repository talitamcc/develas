from datetime import date, timedelta 

from django.contrib.auth import login 

from django.contrib.auth.decorators import login_required, permission_required 

from django.contrib.auth.forms import UserCreationForm 

from django.shortcuts import get_object_or_404, redirect, render 

from vagas.dados import MINHAS_SKILLS 

from vagas.models import Area, Empresa, Mentora, Vaga 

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

    return render(request, "vagas/detalhe.html", {"vaga": preparar(vaga)}) 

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