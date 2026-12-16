"""Os formulários da DevElas.""" 

from django import forms 

from vagas.models import Candidatura 

class CandidaturaForm(forms.ModelForm): 

    class Meta: 

        model = Candidatura 

        fields = ["mensagem", "portfolio"] 