from contextlib import closing
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from .models import Aluno, Curso, Departamento, Professor, TCC, UnidadeAcademica
from .serializers import TCCSerializer


class TCCAPITest(APITestCase):
    @classmethod
    def setUpTestData(cls):
        unidade = UnidadeAcademica.objects.create(nome='Faculdade de Tecnologia', sigla='FT')
        departamento = Departamento.objects.create(nome='Computação', sigla='DCC', unidade_academica=unidade)
        curso = Curso.objects.create(nome='Sistemas de Informação', sigla='SI', codigo='001')
        aluno = Aluno.objects.create(nome='Ana Lima', matricula='20260001', curso=curso)
        professores = [
            Professor.objects.create(nome=nome, departamento=departamento)
            for nome in ['Mariana Costa', 'João Alves', 'Ana Gomes', 'Carlos Lima']
        ]
        cls.dados = {
            'titulo': 'Gestão de documentos acadêmicos',
            'resumo': 'Estudo sobre organização de documentos.',
            'palavras_chave': 'gestão, documentos',
            'tipo': 'MONOGRAFIA',
            'idioma': 'PT',
            'aluno': aluno.pk,
            'orientador': professores[0].pk,
            'coorientador': professores[1].pk,
            'presidente': professores[1].pk,
            'primeiro_membro': professores[2].pk,
            'segundo_membro': professores[3].pk,
            'semestre_letivo_defesa': '2026/1',
        }
        cls.admin = get_user_model().objects.create_superuser(username='gestao')
        cls.aluno = get_user_model().objects.create_user(username='ana')
        cls.orientador = get_user_model().objects.create_user(username='mariana')
        cls.outro_professor = get_user_model().objects.create_user(username='joao')
        aluno.usuario = cls.aluno
        aluno.save(update_fields=['usuario'])
        for professor, usuario in zip(professores, [cls.orientador, cls.outro_professor]):
            professor.usuario = usuario
            professor.save(update_fields=['usuario'])

    def setUp(self):
        media_root = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=media_root))
        self.client.force_authenticate(self.admin)

    def cadastrar_com_pdf(self):
        arquivo = SimpleUploadedFile('trabalho.pdf', b'%PDF-1.4\n%%EOF\n', content_type='application/pdf')
        resposta = self.client.post(reverse('tcc-list'), {**self.dados, 'arquivo': arquivo}, format='multipart')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED, resposta.data)
        self.assertEqual(resposta.data['arquivo'], reverse('tcc-arquivo', args=[resposta.data['id'], 'trabalho.pdf']))
        return resposta.data

    def test_edicao_limpa_campos_opcionais_e_preserva_pdf(self):
        cadastrado = self.cadastrar_com_pdf()
        url = reverse('tcc-detail', args=[cadastrado['id']])

        resposta = self.client.patch(url, {
            'titulo': 'Título revisado',
            'coorientador': None,
            'semestre_letivo_defesa': None,
        }, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK, resposta.data)

        detalhe = self.client.get(url).data
        self.assertEqual(detalhe['titulo'], 'Título revisado')
        self.assertIsNone(detalhe['coorientador'])
        self.assertIsNone(detalhe['semestre_letivo_defesa'])
        self.assertEqual(detalhe['arquivo'], cadastrado['arquivo'])
        self.client.force_login(self.admin)
        pagina_admin = self.client.get(reverse('admin:core_tcc_change', args=[cadastrado['id']]))
        self.assertContains(pagina_admin, f'href="{cadastrado["arquivo"]}"')

    def test_patch_de_status_preserva_dados_do_trabalho(self):
        cadastrado = self.cadastrar_com_pdf()
        url = reverse('tcc-detail', args=[cadastrado['id']])

        invalido = self.client.patch(url, {'status': '4'}, format='json')
        self.assertEqual(invalido.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(TCC.objects.get(pk=cadastrado['id']).status, '0')

        resposta = self.client.patch(url, {'status': '2'}, format='json')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK, resposta.data)
        self.assertEqual(resposta.data['status_display'], 'Aprovado')
        self.assertEqual(resposta.data['titulo'], cadastrado['titulo'])
        self.assertEqual(resposta.data['arquivo'], cadastrado['arquivo'])

    def test_pdf_novo_permite_limpar_campos_opcionais_em_multipart(self):
        cadastrado = self.cadastrar_com_pdf()
        url = reverse('tcc-detail', args=[cadastrado['id']])
        arquivo = SimpleUploadedFile('revisado.pdf', b'%PDF-1.7\n%%EOF\n', content_type='application/pdf')

        resposta = self.client.patch(url, {
            'coorientador': '',
            'semestre_letivo_defesa': '',
            'arquivo': arquivo,
        }, format='multipart')
        self.assertEqual(resposta.status_code, status.HTTP_200_OK, resposta.data)
        self.assertIsNone(resposta.data['coorientador'])
        self.assertIsNone(resposta.data['semestre_letivo_defesa'])
        self.assertEqual(resposta.data['arquivo'], reverse('tcc-arquivo', args=[cadastrado['id'], 'revisado.pdf']))

    def test_edicao_preserva_status_atualizado_apos_leitura_do_trabalho(self):
        tcc = TCC.objects.get(pk=self.cadastrar_com_pdf()['id'])
        edicao = TCCSerializer(tcc, data={'titulo': 'Título revisado'}, partial=True)
        self.assertTrue(edicao.is_valid(), edicao.errors)

        TCC.objects.filter(pk=tcc.pk).update(status='2')
        editado = edicao.save()

        self.assertEqual(editado.status, '2')
        self.assertEqual(TCC.objects.get(pk=tcc.pk).titulo, 'Título revisado')

    def test_rejeita_substituicao_por_arquivo_que_nao_e_pdf(self):
        cadastrado = self.cadastrar_com_pdf()
        url = reverse('tcc-detail', args=[cadastrado['id']])

        for nome, conteudo in [('trabalho.docx', b'%PDF-1.4\n'), ('trabalho.pdf', b'Texto comum')]:
            with self.subTest(nome=nome):
                arquivo = SimpleUploadedFile(nome, conteudo, content_type='application/pdf')
                resposta = self.client.patch(url, {'arquivo': arquivo}, format='multipart')
                self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST, resposta.data)
                self.assertIn('arquivo', resposta.data)
                self.assertEqual(self.client.get(url).data['arquivo'], cadastrado['arquivo'])

    def test_somente_orientador_responsavel_pode_reabrir_para_o_aluno(self):
        cadastrado = self.cadastrar_com_pdf()
        url = reverse('tcc-detail', args=[cadastrado['id']])
        fluxo = reverse('tcc-mudar-estado', args=[cadastrado['id']])

        self.client.force_authenticate(self.aluno)
        self.assertEqual(self.client.post(fluxo, {'acao': 'enviar'}).status_code, 400)
        defesa = {'data_defesa': '2026-12-11', 'horario_defesa': '14:00', 'local_defesa': 'Sala 12'}
        resposta = self.client.patch(url, {
            **defesa, 'orientador': self.outro_professor.professor.pk, 'status': TCC.APROVADO,
        }, format='json')
        self.assertEqual(resposta.status_code, 200, resposta.data)
        self.assertEqual(resposta.data['orientador'], cadastrado['orientador'])
        self.assertEqual(resposta.data['status'], TCC.EM_ELABORACAO)
        self.assertEqual(self.client.post(fluxo, {'acao': 'enviar'}).data['status'], TCC.ENVIADO)
        self.assertEqual(self.client.patch(url, {'local_defesa': 'Sala 20'}).status_code, 409)
        self.assertEqual(self.client.post(fluxo, {'acao': 'reabrir'}).status_code, 403)

        self.client.force_authenticate(self.outro_professor)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(cadastrado['arquivo']).status_code, 404)
        self.assertEqual(self.client.post(fluxo, {'acao': 'reabrir'}).status_code, 404)
        self.assertEqual(self.client.get(reverse('tcc-estatisticas')).data['total_geral'], 0)

        self.client.force_authenticate(self.orientador)
        self.assertEqual(self.client.patch(url, {'local_defesa': 'Sala 20'}).status_code, 403)
        self.assertEqual(self.client.post(fluxo, {'acao': 'reprovar'}).status_code, 400)
        self.assertEqual(self.client.post(fluxo, {
            'acao': 'reprovar', 'justificativa': 'Corrija o local da defesa.',
        }).data['status'], TCC.REPROVADO)
        resposta = self.client.post(fluxo, {'acao': 'reabrir'})
        self.assertEqual(resposta.data['status'], TCC.EM_ELABORACAO)
        self.assertEqual(resposta.data['local_defesa'], defesa['local_defesa'])
        self.assertEqual(resposta.data['arquivo'], cadastrado['arquivo'])
        self.assertEqual(resposta.data['justificativa'], 'Corrija o local da defesa.')
        self.assertEqual(self.client.post(fluxo, {'acao': 'reabrir'}).status_code, 409)

        self.client.force_authenticate(self.aluno)
        self.assertEqual(self.client.patch(url, {'local_defesa': 'Sala 20'}).status_code, 200)
        self.assertEqual(self.client.post(fluxo, {'acao': 'enviar'}).data['justificativa'], '')
        with closing(self.client.get(cadastrado['arquivo'])) as arquivo:
            self.assertEqual(b''.join(arquivo.streaming_content), b'%PDF-1.4\n%%EOF\n')

        self.client.force_authenticate(self.orientador)
        self.assertEqual(self.client.post(fluxo, {'acao': 'aprovar'}).data['status'], TCC.APROVADO)
        self.assertEqual(self.client.post(fluxo, {'acao': 'reabrir'}).data['status'], TCC.EM_ELABORACAO)

    def test_cadastro_publico_com_csrf_e_tcc_vinculado_ao_novo_aluno(self):
        outro_tcc = self.cadastrar_com_pdf()
        client = APIClient(enforce_csrf_checks=True)
        sessao = '/api/auth/sessao/'
        cadastro = '/api/auth/cadastro/'
        dados = {
            'nome': 'Joana Lopes', 'matricula': '20261234',
            'curso': Curso.objects.get().pk, 'senha': 'Forte#55xQz', 'papel': 'orientador',
        }
        self.assertEqual(client.get(reverse('tcc-list')).status_code, 403)
        self.assertEqual(client.get(reverse('curso-list')).status_code, 200)
        self.assertEqual(client.post(cadastro, dados).status_code, 403)

        token = client.get(sessao).data['csrf_token']
        resposta = client.post(cadastro, dados, HTTP_X_CSRFTOKEN=token)
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual(resposta.data['usuario']['papel'], 'aluno')
        aluno = Aluno.objects.get(matricula=dados['matricula'])
        self.assertTrue(aluno.usuario.check_password(dados['senha']))

        token = resposta.data['csrf_token']
        resposta = client.post(reverse('tcc-list'), {
            **self.dados, 'presidente': None, 'status': TCC.APROVADO,
        }, format='json', HTTP_X_CSRFTOKEN=token)
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual(resposta.data['aluno'], aluno.pk)
        self.assertEqual(resposta.data['status'], TCC.EM_ELABORACAO)
        self.assertIsNone(resposta.data['presidente'])
        self.assertEqual([tcc['id'] for tcc in client.get(reverse('tcc-list')).data], [resposta.data['id']])
        self.assertEqual(client.get(outro_tcc['arquivo']).status_code, 404)
        self.assertEqual(client.post('/api/auth/logout/', HTTP_X_CSRFTOKEN=token).status_code, 200)
        self.assertIsNone(client.get(sessao).data['usuario'])

        token = client.get(sessao).data['csrf_token']
        self.assertEqual(client.post(cadastro, {**dados, 'matricula': '20260001'}, HTTP_X_CSRFTOKEN=token).status_code, 400)
        resposta = client.post('/api/auth/login/', {
            'usuario': dados['matricula'], 'senha': dados['senha'],
        }, HTTP_X_CSRFTOKEN=token)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(client.get(sessao).data['usuario']['nome'], dados['nome'])
