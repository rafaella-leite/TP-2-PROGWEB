from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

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

    def setUp(self):
        media_root = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=media_root))

    def cadastrar_com_pdf(self):
        arquivo = SimpleUploadedFile('trabalho.pdf', b'%PDF-1.4\n%%EOF\n', content_type='application/pdf')
        resposta = self.client.post(reverse('tcc-list'), {**self.dados, 'arquivo': arquivo}, format='multipart')
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED, resposta.data)
        self.assertTrue(resposta.data['arquivo'].endswith('/trabalho.pdf'))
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
        self.assertTrue(resposta.data['arquivo'].endswith('/revisado.pdf'))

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

    def test_pdf_fica_imutavel_apos_aprovacao_mesmo_com_status_revertido(self):
        cadastrado = self.cadastrar_com_pdf()
        url = reverse('tcc-detail', args=[cadastrado['id']])
        self.assertEqual(self.client.patch(url, {'status': '2'}, format='json').status_code, 200)
        novo = SimpleUploadedFile('novo.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
        resposta = self.client.patch(url, {'arquivo': novo}, format='multipart')
        self.assertEqual(resposta.status_code, 400)
        self.assertIn('arquivo', resposta.data)
        self.assertEqual(self.client.patch(url, {'status': '1'}, format='json').status_code, 200)
        novo = SimpleUploadedFile('novo.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
        self.assertEqual(self.client.patch(url, {'arquivo': novo}, format='multipart').status_code, 400)
        atual = self.client.get(url).data
        self.assertEqual(atual['arquivo'], cadastrado['arquivo'])
        self.assertTrue(atual['arquivo_bloqueado'])

    def test_aprovacao_inicial_bloqueia_substituicao_do_pdf(self):
        arquivo = SimpleUploadedFile('final.pdf', b'%PDF-1.4\n%%EOF', content_type='application/pdf')
        resposta = self.client.post(reverse('tcc-list'), {**self.dados, 'status': '2', 'arquivo': arquivo}, format='multipart')
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertTrue(resposta.data['arquivo_bloqueado'])
        self.assertEqual(self.client.patch(reverse('tcc-detail', args=[resposta.data['id']]), {
            'titulo': 'Título corrigido'
        }, format='json').status_code, 200)

    def test_aluno_pode_ser_cadastrado_e_editado_sem_exclusao(self):
        curso = Curso.objects.first()
        resposta = self.client.post(reverse('aluno-list'), {'nome': 'Nova Aluna', 'matricula': '20260002', 'curso': curso.pk}, format='json')
        self.assertEqual(resposta.status_code, 201, resposta.data)
        url = reverse('aluno-detail', args=[resposta.data['id']])
        self.assertEqual(self.client.patch(url, {'nome': 'Nome Corrigido'}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 405)
        self.assertEqual(Aluno.objects.get(pk=resposta.data['id']).nome, 'Nome Corrigido')

    def test_defesa_e_avaliacoes_da_banca(self):
        tcc = TCC.objects.create(**{
            **{k: (Aluno.objects.get(pk=v) if k == 'aluno' else Professor.objects.get(pk=v)) if k in {
                'aluno', 'orientador', 'coorientador', 'presidente', 'primeiro_membro', 'segundo_membro'
            } else v for k, v in self.dados.items()}
        })
        resposta = self.client.post(reverse('defesa-list'), {
            'tcc': tcc.pk, 'data': '2027-07-15', 'horario': '14:00', 'local': 'Sala 101'
        }, format='json')
        self.assertEqual(resposta.status_code, 201, resposta.data)
        defesa_id = resposta.data['id']
        self.assertEqual(self.client.post(reverse('defesa-list'), {
            'tcc': tcc.pk, 'data': '2027-07-16', 'horario': '14:00', 'local': 'Sala 102'
        }, format='json').status_code, 400)

        avaliacao = {'defesa': defesa_id, 'professor': tcc.presidente_id, 'nota': '8.50', 'parecer': 'Bom trabalho.'}
        resposta = self.client.post(reverse('avaliacao-list'), avaliacao, format='json')
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual(self.client.post(reverse('avaliacao-list'), avaliacao, format='json').status_code, 400)
        self.assertEqual(self.client.post(reverse('avaliacao-list'), {**avaliacao, 'professor': tcc.orientador_id}, format='json').status_code, 400)
        self.assertEqual(self.client.patch(reverse('avaliacao-detail', args=[resposta.data['id']]), {
            'nota': '10.01'
        }, format='json').status_code, 400)
        self.assertEqual(self.client.patch(reverse('avaliacao-detail', args=[resposta.data['id']]), {
            'nota': '9.00'
        }, format='json').status_code, 200)
