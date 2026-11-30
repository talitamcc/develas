"""Comando que copia as vagas do vagas.csv para o banco de dados. 
 
Rode com:  python manage.py importar_vagas 

Pode rodar mais de uma vez: vagas que já estão no banco não são repetidas. 

""" 

from django.core.management.base import BaseCommand 

from vagas.dados import ler_vagas_csv 

from vagas.models import Area, Empresa, Vaga 

class Command(BaseCommand): 

    help = "Copia as vagas do vagas.csv para o banco de dados." 

    def handle(self, *args, **options): 

        novas = 0 

        for linha in ler_vagas_csv(): 

            area, _ = Area.objects.get_or_create(nome=linha["area"]) 

            empresa, _ = Empresa.objects.get_or_create(nome=linha["empresa"]) 

            vaga, criada = Vaga.objects.get_or_create( 

                titulo=linha["titulo"], 

                empresa=empresa, 

                defaults={ 

                    "area": area, 

                    "cidade": linha["cidade"], 

                    "nivel": linha["nivel"], 

                    "modalidade": linha["modalidade"], 

                    "skills": ", ".join(linha["skills"]), 

                    "descricao": linha["descricao"], 

                    "prazo": linha["prazo"], 

                }, 

            ) 

            if criada: 

                novas += 1 

                print(f"  + {vaga}") 

        print(f"Pronto: {novas} vaga(s) nova(s) no banco.") 