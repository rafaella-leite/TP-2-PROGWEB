from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from django.db import transaction
from django.http import FileResponse, Http404
from pathlib import Path
from .models import UnidadeAcademica, Departamento, Curso, Aluno, Professor, TCC, Defesa, Avaliacao
from .serializers import (
    UnidadeAcademicaSerializer, DepartamentoSerializer, CursoSerializer,
    AlunoSerializer, ProfessorSerializer, TCCSerializer, DefesaSerializer, AvaliacaoSerializer
)

class UnidadeAcademicaViewSet(viewsets.ModelViewSet):
    queryset = UnidadeAcademica.objects.all()
    serializer_class = UnidadeAcademicaSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome', 'sigla']

class DepartamentoViewSet(viewsets.ModelViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome', 'sigla', 'unidade_academica__nome', 'unidade_academica__sigla']

class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome', 'sigla', 'codigo']

class AlunoViewSet(viewsets.ModelViewSet):
    queryset = Aluno.objects.all()
    serializer_class = AlunoSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome', 'matricula']

    # A interface e a API não oferecem exclusão de alunos.
    http_method_names = ['get', 'post', 'put', 'patch', 'head', 'options']

class ProfessorViewSet(viewsets.ModelViewSet):
    queryset = Professor.objects.all()
    serializer_class = ProfessorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome', 'departamento__nome', 'departamento__sigla']

class TCCViewSet(viewsets.ModelViewSet):
    queryset = TCC.objects.all()
    serializer_class = TCCSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['titulo', 'resumo']

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        # Serializa alterações concorrentes de arquivo e aprovação.
        self.queryset = TCC.objects.select_for_update()
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        tcc = self.get_object()
        if not tcc.arquivo:
            raise Http404('Este TCC não possui arquivo anexado.')
        try:
            arquivo = tcc.arquivo.open('rb')
        except FileNotFoundError as erro:
            raise Http404('Arquivo não encontrado.') from erro
        return FileResponse(
            arquivo,
            as_attachment=True,
            filename=Path(tcc.arquivo.name).name,
            content_type='application/pdf',
        )

    @action(detail=False, methods=['get'])
    def estatisticas(self, request):
        total_tccs = TCC.objects.count()
        
        # Agregações
        por_status = TCC.objects.values('status').annotate(total=Count('id'))
        por_tipo = TCC.objects.values('tipo').annotate(total=Count('id'))
        por_idioma = TCC.objects.values('idioma').annotate(total=Count('id'))
        por_semestre = TCC.objects.values('semestre_letivo_defesa').annotate(total=Count('id'))
        
        por_orientador = TCC.objects.values('orientador__nome').annotate(total=Count('id'))
        por_coorientador = TCC.objects.exclude(coorientador__isnull=True).values('coorientador__nome').annotate(total=Count('id'))
        por_curso = TCC.objects.values('aluno__curso__nome').annotate(total=Count('id'))
        por_departamento = TCC.objects.values('orientador__departamento__nome').annotate(total=Count('id'))
        por_unidade = TCC.objects.values('orientador__departamento__unidade_academica__nome').annotate(total=Count('id'))

        # Dicionários de mapeamento para os labels das escolhas (choices)
        status_map = dict(TCC.STATUS_CHOICES)
        tipo_map = dict(TCC.TIPO_CHOICES)
        idioma_map = dict(TCC.IDIOMA_CHOICES)

        return Response({
            'total_geral': total_tccs,
            'por_status': {status_map.get(item['status'], item['status']): item['total'] for item in por_status},
            'por_tipo': {tipo_map.get(item['tipo'], item['tipo']): item['total'] for item in por_tipo},
            'por_idioma': {idioma_map.get(item['idioma'], item['idioma']): item['total'] for item in por_idioma},
            'por_semestre': {item['semestre_letivo_defesa']: item['total'] for item in por_semestre if item['semestre_letivo_defesa']},
            'por_orientador': {item['orientador__nome']: item['total'] for item in por_orientador},
            'por_coorientador': {item['coorientador__nome']: item['total'] for item in por_coorientador},
            'por_curso': {item['aluno__curso__nome']: item['total'] for item in por_curso},
            'por_departamento': {item['orientador__departamento__nome']: item['total'] for item in por_departamento},
            'por_unidade_academica': {item['orientador__departamento__unidade_academica__nome']: item['total'] for item in por_unidade}
        })


class DefesaViewSet(viewsets.ModelViewSet):
    queryset = Defesa.objects.select_related('tcc').prefetch_related('avaliacoes').all()
    serializer_class = DefesaSerializer


class AvaliacaoViewSet(viewsets.ModelViewSet):
    queryset = Avaliacao.objects.select_related('defesa__tcc', 'professor').all()
    serializer_class = AvaliacaoSerializer
