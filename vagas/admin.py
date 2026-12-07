from django.contrib import admin 

from vagas.models import Area, Empresa, Mentora, Vaga 

# Textos do painel da coordenação 

admin.site.site_header = "Coordenação DevElas" 

admin.site.site_title = "Coordenação DevElas" 

admin.site.index_title = "Painel da coordenação" 

@admin.register(Area) 

class AreaAdmin(admin.ModelAdmin): 

    search_fields = ["nome"] 

@admin.register(Empresa) 

class EmpresaAdmin(admin.ModelAdmin): 

    list_display = ["nome", "site"] 

    search_fields = ["nome"] 

@admin.register(Vaga) 

class VagaAdmin(admin.ModelAdmin): 

    list_display = ["titulo", "empresa", "modalidade", "nivel", "prazo", "aberta"] 

    list_filter = ["modalidade", "nivel", "area"] 

    search_fields = ["titulo", "empresa__nome", "skills"] 

    date_hierarchy = "prazo" 

    @admin.display(boolean=True, description="aberta") 

    def aberta(self, vaga): 

        return vaga.esta_aberta() 

@admin.register(Mentora) 

class MentoraAdmin(admin.ModelAdmin): 

    list_display = ["nome", "area", "cargo", "anos_de_experiencia", "disponivel"] 

    list_filter = ["disponivel", "area"] 

    search_fields = ["nome", "cargo", "empresa"] 