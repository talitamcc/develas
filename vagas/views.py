from datetime import date 

from django.shortcuts import get_object_or_404, render 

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