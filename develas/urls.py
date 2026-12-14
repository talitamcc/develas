from django.conf import settings 

from django.conf.urls.static import static 

from django.contrib import admin 

from django.contrib.auth import views as auth_views 

from django.urls import path 

from vagas import views 

urlpatterns = [ 

    path("admin/", admin.site.urls), 

    path("", views.home, name="home"), 

    path("sobre/", views.sobre, name="sobre"), 

    path("vagas/", views.mural, name="mural"), 

    path("vagas/<int:vaga_id>/", views.detalhe, name="detalhe"), 

    path("mentoras/", views.mentoras, name="mentoras"), 

    path("contato/", views.contato, name="contato"), 

    path("entrar/", auth_views.LoginView.as_view(), name="entrar"), 

    path("sair/", auth_views.LogoutView.as_view(), name="sair"), 

    path("cadastro/", views.cadastro, name="cadastro"), 

    path("minha-area/", views.minha_area, name="minha_area"), 

    path("equipe/", views.equipe, name="equipe"), 

] 
