from pathlib import Path

from django.db import transaction
from django.db.models import Count
from django.http import FileResponse, Http404
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import AllowAny, BasePermission, SAFE_METHODS
from rest_framework.response import Response

from .contas import perfil_usuario
from .models import UnidadeAcademica, Departamento, Curso, Aluno, Professor, TCC
from .serializers import (
    UnidadeAcademicaSerializer, DepartamentoSerializer, CursoSerializer,
    AlunoSerializer, ProfessorSerializer, TCCSerializer, TCCAlunoSerializer, AcaoTCCSerializer,
)


class PermissaoCadastroAcademico(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return perfil_usuario(request.user) is not None
        return request.user.is_superuser


class AcessoTCC(BasePermission):
    def has_permission(self, request, view):
        perfil = perfil_usuario(request.user)
        if perfil is None:
            return False
        papeis = ('aluno', 'orientador') if view.action == 'mudar_estado' else ('aluno', 'administrador')
        return perfil['papel'] in papeis


class CadastroAcademicoViewSet(viewsets.ModelViewSet):
    permission_classes = [PermissaoCadastroAcademico]


class UnidadeAcademicaViewSet(CadastroAcademicoViewSet):
    queryset = UnidadeAcademica.objects.all()
    serializer_class = UnidadeAcademicaSerializer

class DepartamentoViewSet(CadastroAcademicoViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer

class CursoViewSet(CadastroAcademicoViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer

    def get_permissions(self):
        if self.action == 'list':
            return [AllowAny()]
        return super().get_permissions()


class AlunoViewSet(CadastroAcademicoViewSet):
    queryset = Aluno.objects.all()
    serializer_class = AlunoSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome', 'matricula']

    def get_queryset(self):
        usuario = self.request.user
        if usuario.is_superuser:
            return self.queryset
        if hasattr(usuario, 'professor'):
            return self.queryset.filter(tccs__orientador=usuario.professor).distinct()
        return self.queryset.filter(usuario=usuario)


class ProfessorViewSet(CadastroAcademicoViewSet):
    queryset = Professor.objects.all()
    serializer_class = ProfessorSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nome']

class TCCViewSet(viewsets.ModelViewSet):
    queryset = TCC.objects.all()
    serializer_class = TCCSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['titulo', 'resumo']
    permission_classes = [PermissaoCadastroAcademico]

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'mudar_estado'):
            return [AcessoTCC()]
        return super().get_permissions()

    def get_queryset(self):
        usuario = self.request.user
        tccs = self.queryset
        if self.action in ('update', 'partial_update', 'mudar_estado'):
            tccs = tccs.select_for_update()
        if usuario.is_superuser:
            return tccs
        if hasattr(usuario, 'professor'):
            return tccs.filter(orientador=usuario.professor)
        return tccs.filter(aluno__usuario=usuario)

    def get_serializer_class(self):
        usuario = self.request.user
        if not usuario.is_superuser and hasattr(usuario, 'aluno'):
            return TCCAlunoSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        usuario = self.request.user
        if usuario.is_superuser:
            serializer.save()
        else:
            serializer.save(aluno=usuario.aluno)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        tcc = self.get_object()
        if not request.user.is_superuser and tcc.status != TCC.EM_ELABORACAO:
            return Response(
                {'detail': 'Peça ao seu orientador para reabrir o TCC antes de editar.'},
                status=status.HTTP_409_CONFLICT,
            )
        serializer = self.get_serializer(tcc, data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='fluxo')
    @transaction.atomic
    def mudar_estado(self, request, pk=None):
        tcc = self.get_object()
        dados = AcaoTCCSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        acao = dados.validated_data['acao']
        motivo = dados.validated_data.get('justificativa', '')
        papel = perfil_usuario(request.user)['papel']

        if acao == 'enviar':
            if papel != 'aluno':
                raise PermissionDenied('O envio é realizado pelo aluno responsável pelo TCC.')
            if tcc.status != TCC.EM_ELABORACAO:
                return Response(
                    {'detail': 'Somente um TCC em elaboração pode ser enviado.'}, status=status.HTTP_409_CONFLICT,
                )
            self.validar_defesa(tcc)
            novo_status = TCC.ENVIADO
            motivo = ''
        else:
            if papel != 'orientador':
                raise PermissionDenied('A avaliação é realizada pelo orientador do TCC.')
            if acao == 'reabrir':
                if tcc.status == TCC.EM_ELABORACAO:
                    return Response(
                        {'detail': 'Este TCC já está aberto para edição.'}, status=status.HTTP_409_CONFLICT,
                    )
                novo_status = TCC.EM_ELABORACAO
                motivo = motivo or tcc.justificativa
            else:
                if tcc.status != TCC.ENVIADO:
                    return Response(
                        {'detail': 'Somente um TCC enviado pode ser avaliado.'}, status=status.HTTP_409_CONFLICT,
                    )
                if acao == 'reprovar' and not motivo:
                    raise ValidationError({'justificativa': 'Informe o que precisa ser corrigido.'})
                novo_status = TCC.APROVADO if acao == 'aprovar' else TCC.REPROVADO
                motivo = motivo if acao == 'reprovar' else ''

        tcc.status = novo_status
        tcc.justificativa = motivo
        tcc.save(update_fields=['status', 'justificativa'])
        return Response(self.get_serializer(tcc).data)

    @staticmethod
    def validar_defesa(tcc):
        banca = [tcc.presidente_id, tcc.primeiro_membro_id, tcc.segundo_membro_id]
        if None in banca:
            raise ValidationError({'banca': 'Informe o presidente e os dois membros da banca antes de enviar.'})
        if len(set(banca)) != len(banca):
            raise ValidationError({'banca': 'Selecione três professores diferentes para a banca.'})
        if not (tcc.data_defesa and tcc.horario_defesa and tcc.local_defesa.strip()):
            raise ValidationError({'defesa': 'Informe a data, o horário e o local da defesa antes de enviar.'})

    @action(detail=True, methods=['get'], url_path=r'arquivo/(?P<nome>[^/]+)')
    def arquivo(self, request, pk=None, nome=None):
        tcc = self.get_object()
        if not tcc.arquivo or nome != Path(tcc.arquivo.name).name:
            raise Http404
        try:
            arquivo = tcc.arquivo.open('rb')
        except FileNotFoundError as erro:
            raise Http404 from erro
        return FileResponse(arquivo, as_attachment=True, filename=nome, content_type='application/pdf')

    @action(detail=False, methods=['get'])
    def estatisticas(self, request):
        tccs = self.get_queryset()
        total_tccs = tccs.count()
        
        # Agregações
        por_status = tccs.values('status').annotate(total=Count('id'))
        por_tipo = tccs.values('tipo').annotate(total=Count('id'))
        por_idioma = tccs.values('idioma').annotate(total=Count('id'))
        por_semestre = tccs.values('semestre_letivo_defesa').annotate(total=Count('id'))
        
        por_orientador = tccs.values('orientador__nome').annotate(total=Count('id'))
        por_coorientador = tccs.exclude(coorientador__isnull=True).values('coorientador__nome').annotate(total=Count('id'))
        por_curso = tccs.values('aluno__curso__nome').annotate(total=Count('id'))
        por_departamento = tccs.values('orientador__departamento__nome').annotate(total=Count('id'))
        por_unidade = tccs.values('orientador__departamento__unidade_academica__nome').annotate(total=Count('id'))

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
