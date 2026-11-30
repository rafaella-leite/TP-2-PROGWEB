from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from core.models import Aluno, Curso, Departamento, Professor, TCC, UnidadeAcademica


class Command(BaseCommand):
    help = 'Cria contas de aluno e orientador e um TCC de demonstração para testes locais.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--com-admin', action='store_true', help='Cria também um administrador de teste para uso local.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        conta_aluno = self.criar_conta('aluno.teste', 'AlunoDemo#2026')
        conta_orientador = self.criar_conta('orientador.teste', 'OrientadorDemo#2026')
        if options['com_admin']:
            self.criar_conta('admin.teste', 'AdministradorDemo#2026', administrador=True)

        unidade, _ = UnidadeAcademica.objects.get_or_create(
            sigla='DEMO-TCC', defaults={'nome': 'Unidade de Demonstração'},
        )
        departamento, _ = Departamento.objects.get_or_create(
            sigla='DEMO-TCC',
            defaults={'nome': 'Departamento de Demonstração', 'unidade_academica': unidade},
        )
        curso, _ = Curso.objects.get_or_create(
            codigo='DEMO-TCC', defaults={'nome': 'Curso de Demonstração', 'sigla': 'DEMO-TCC'},
        )
        aluno, _ = Aluno.objects.get_or_create(
            matricula=conta_aluno.username,
            defaults={'nome': 'Aluno de Teste', 'usuario': conta_aluno, 'curso': curso},
        )
        if aluno.usuario_id != conta_aluno.pk:
            raise CommandError('A matrícula aluno.teste já pertence a outro cadastro.')

        orientador, _ = Professor.objects.get_or_create(
            usuario=conta_orientador,
            defaults={'nome': 'Orientador de Teste', 'departamento': departamento},
        )
        if not aluno.tccs.filter(orientador=orientador).exists():
            primeiro, _ = Professor.objects.get_or_create(
                nome='Primeiro Membro de Teste', departamento=departamento,
            )
            segundo, _ = Professor.objects.get_or_create(
                nome='Segundo Membro de Teste', departamento=departamento,
            )
            TCC.objects.create(
                titulo='TCC de demonstração',
                resumo='Trabalho de exemplo para testar o envio, a avaliação e a reabertura da banca.',
                palavras_chave='TCC, banca, demonstração',
                tipo='MONOGRAFIA',
                idioma='PT',
                aluno=aluno,
                orientador=orientador,
                presidente=orientador,
                primeiro_membro=primeiro,
                segundo_membro=segundo,
                data_defesa=timezone.localdate() + timedelta(days=14),
                horario_defesa=time(14),
                local_defesa='Sala de demonstração',
                status=TCC.ENVIADO,
            )

        self.stdout.write(self.style.SUCCESS('Contas de teste e TCC de demonstração disponíveis.'))

    @staticmethod
    def criar_conta(username, senha, *, administrador=False):
        usuarios = get_user_model().objects
        email = f'{username}@tcc-demo.example.invalid'
        usuario = usuarios.filter(username__iexact=username).first()
        if usuario is None:
            criar = usuarios.create_superuser if administrador else usuarios.create_user
            return criar(username=username, email=email, password=senha)
        papel_coincide = usuario.is_staff == administrador and usuario.is_superuser == administrador
        if usuario.username != username or usuario.email != email or not papel_coincide:
            raise CommandError(f'O usuário {username} já pertence a outra conta.')
        return usuario
