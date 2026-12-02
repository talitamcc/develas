from datetime import date 

from django.shortcuts import get_object_or_404, render 

from vagas.dados import MINHAS_SKILLS 

from vagas.models import Empresa, Vaga 

from vagas.regras import compatibilidade, skills_que_faltam 
 
def preparar(vaga): 

    """Anota na vaga o resultado das regras, para o template mostrar.""" 

    vaga.aberta = vaga.esta_aberta() 

    vaga.compatibilidade = compatibilidade(vaga.lista_de_skills(), MINHAS_SKILLS) 

    vaga.faltam = skills_que_faltam(vaga.lista_de_skills(), MINHAS_SKILLS) 

    return vaga 

def home(request): 

    total = Vaga.objects.filter(prazo__gte=date.today()).count() 

    return render(request, "vagas/home.html", {"total": total}) 

def mural(request): 

    modalidade = request.GET.get("modalidade", "") 

    vagas = Vaga.objects.all() 

    if modalidade: 

        vagas = vagas.filter(modalidade=modalidade) 

    lista = [] 

    for vaga in vagas: 

        lista.append(preparar(vaga)) 

    contexto = { 

        "vagas": lista, 

        "total": len(lista), 

        "modalidade": modalidade, 

    } 

    return render(request, "vagas/mural.html", contexto) 

def detalhe(request, vaga_id): 

    vaga = get_object_or_404(Vaga, id=vaga_id) 

    return render(request, "vagas/detalhe.html", {"vaga": preparar(vaga)}) 

def sobre(request): 

    contexto = { 

        "total": Vaga.objects.count(), 

        "empresas": Empresa.objects.count(), 

    } 

    return render(request, "vagas/sobre.html", contexto) 

def contato(request): 

    return render(request, "vagas/contato.html") 