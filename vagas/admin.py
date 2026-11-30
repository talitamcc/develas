from django.contrib import admin 

from vagas.models import Area, Empresa, Vaga 

# Textos do painel da coordenação 

admin.site.site_header = "Coordenação DevElas" 

admin.site.site_title = "Coordenação DevElas" 

admin.site.index_title = "Painel da coordenação" 

# As tabelas que a coordenação pode cuidar pelo painel 

admin.site.register(Area) 

admin.site.register(Empresa) 

admin.site.register(Vaga) 