from datetime import date 

from django.contrib.auth.models import User 

from django.core.validators import MinLengthValidator 

from django.db import models 

from vagas.regras import validar_tamanho_da_foto 

class Area(models.Model): 

    """Uma área de atuação, como Back-end, Dados ou UX.""" 

    nome = models.CharField(max_length=60) 

    class Meta: 

        verbose_name = "área" 

        verbose_name_plural = "áreas" 

        ordering = ["nome"] 

    def __str__(self): 

        return self.nome 

class Empresa(models.Model): 

    """Uma empresa parceira, que anuncia vagas na DevElas.""" 

    nome = models.CharField(max_length=100) 

    site = models.URLField(blank=True) 

    class Meta: 

        ordering = ["nome"] 

    def __str__(self): 

        return self.nome 

class Vaga(models.Model): 

    """Uma vaga do mural: cada objeto desta classe vira uma linha no banco.""" 

    NIVEIS = [ 

        ("Estágio", "Estágio"), 

        ("Júnior", "Júnior"), 

        ("Pleno", "Pleno"), 

    ] 

    MODALIDADES = [ 

        ("Remoto", "Remoto"), 

        ("Híbrido", "Híbrido"), 

        ("Presencial", "Presencial"), 

    ] 

    titulo = models.CharField("título", max_length=100) 

    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE) 

    area = models.ForeignKey(Area, verbose_name="área", on_delete=models.PROTECT) 

    cidade = models.CharField(max_length=60) 

    nivel = models.CharField("nível", max_length=20, choices=NIVEIS) 

    modalidade = models.CharField(max_length=20, choices=MODALIDADES) 

    skills = models.CharField(max_length=200, help_text="Separadas por vírgula") 

    descricao = models.TextField("descrição", blank=True) 

    prazo = models.DateField() 

    class Meta: 

        ordering = ["prazo"] 

    def __str__(self): 

        return f"{self.titulo} ({self.empresa})" 

    def lista_de_skills(self): 

        """Devolve as skills como lista: "Python, Git" vira ["Python", "Git"].""" 

        lista = [] 

        for skill in self.skills.split(","): 

            if skill.strip(): 

                lista.append(skill.strip()) 

        return lista 

    def esta_aberta(self): 

        """Devolve True se a vaga ainda aceita candidaturas.""" 

        return self.prazo >= date.today() 

class Mentora(models.Model): 

    """Uma mentora do Coletivo, que ajuda quem está começando na área.""" 

    nome = models.CharField(max_length=100) 

    area = models.ForeignKey(Area, verbose_name="área", on_delete=models.PROTECT) 

    cargo = models.CharField(max_length=100) 

    empresa = models.CharField(max_length=100, blank=True) 

    anos_de_experiencia = models.PositiveIntegerField("anos de experiência") 

    bio = models.TextField() 

    linkedin = models.URLField("LinkedIn", blank=True) 

    disponivel = models.BooleanField("disponível para mentorar", default=True) 

    publicada = models.BooleanField("publicada no site", default=False) 

    foto = models.ImageField( 

        upload_to="mentoras/", 

        blank=True, 

        validators=[validar_tamanho_da_foto], 

    ) 

    class Meta: 

        ordering = ["nome"] 

    def __str__(self): 

        return self.nome 

    def iniciais(self): 

        """Devolve as iniciais do nome, como "BN" para Beatriz Nogueira.""" 

        partes = self.nome.split() 

        if len(partes) == 1: 

            return partes[0][0].upper() 

        return (partes[0][0] + partes[-1][0]).upper() 

    def selo(self): 

        """Devolve um selo de acordo com os anos de experiência.""" 

        if self.anos_de_experiencia >= 10: 

            return "Veterana" 

        elif self.anos_de_experiencia >= 5: 

            return "Experiente" 

        else: 

            return "Em ascensão" 

class Candidatura(models.Model): 

    """A candidatura de uma usuária a uma vaga: no máximo uma por vaga.""" 

    candidata = models.ForeignKey( 

        User, on_delete=models.CASCADE, related_name="candidaturas" 

    ) 

    vaga = models.ForeignKey( 

        Vaga, on_delete=models.CASCADE, related_name="candidaturas" 

    ) 

    mensagem = models.TextField( 

        "por que esta vaga?", 

        validators=[MinLengthValidator(30)], 

        help_text="Conte em poucas linhas por que você quer esta vaga.", 

    ) 

    portfolio = models.URLField( 

        "link do portfólio", blank=True, help_text="Seu GitHub, LinkedIn ou site." 

    ) 

    enviada_em = models.DateTimeField("enviada em", auto_now_add=True) 

    class Meta: 

        ordering = ["-enviada_em"] 

        constraints = [ 

            models.UniqueConstraint( 

                fields=["candidata", "vaga"], name="uma_candidatura_por_vaga" 

            ), 

        ] 

    def __str__(self): 

        return f"{self.candidata} para {self.vaga.titulo}" 