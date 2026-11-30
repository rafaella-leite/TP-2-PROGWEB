from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Aluno, Curso


def perfil_usuario(usuario):
    if not usuario.is_authenticated:
        return None
    if usuario.is_superuser:
        return {'papel': 'administrador', 'nome': usuario.get_full_name() or usuario.get_username()}
    if hasattr(usuario, 'professor'):
        return {'papel': 'orientador', 'nome': usuario.professor.nome}
    if hasattr(usuario, 'aluno'):
        return {'papel': 'aluno', 'nome': usuario.aluno.nome}
    return None


class LoginSerializer(serializers.Serializer):
    usuario = serializers.CharField(max_length=150)
    senha = serializers.CharField(write_only=True, trim_whitespace=False)


class CadastroAlunoSerializer(serializers.Serializer):
    nome = serializers.CharField(max_length=255)
    matricula = serializers.RegexField(r'\A[0-9A-Za-z._+-]+\Z', max_length=50)
    curso = serializers.PrimaryKeyRelatedField(queryset=Curso.objects.all())
    senha = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)

    def validate(self, dados):
        usuario = get_user_model()(username=dados['matricula'], first_name=dados['nome'][:150])
        try:
            validate_password(dados['senha'], usuario)
        except DjangoValidationError as erro:
            raise serializers.ValidationError({'senha': erro.messages}) from erro
        return dados

    def create(self, dados):
        matricula = dados['matricula']
        try:
            with transaction.atomic():
                if Aluno.objects.filter(matricula__iexact=matricula).exists() or get_user_model().objects.filter(
                    username__iexact=matricula,
                ).exists():
                    raise serializers.ValidationError({'matricula': 'Esta matrícula já está cadastrada.'})
                usuario = get_user_model().objects.create_user(username=matricula, password=dados['senha'])
                Aluno.objects.create(
                    usuario=usuario, nome=dados['nome'], matricula=matricula, curso=dados['curso'],
                )
        except IntegrityError as erro:
            raise serializers.ValidationError({'matricula': 'Não foi possível cadastrar a matrícula.'}) from erro
        return usuario


def resposta_sessao(request, usuario, codigo=status.HTTP_200_OK):
    return Response({'usuario': perfil_usuario(usuario), 'csrf_token': get_token(request)}, status=codigo)


@never_cache
@api_view(['GET'])
@permission_classes([AllowAny])
def sessao(request):
    return resposta_sessao(request, request.user)


@never_cache
@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_protect
def entrar(request):
    dados = LoginSerializer(data=request.data)
    dados.is_valid(raise_exception=True)
    usuario = authenticate(request, username=dados.validated_data['usuario'], password=dados.validated_data['senha'])
    if usuario is None or perfil_usuario(usuario) is None:
        return Response(
            {'detail': 'Usuário ou senha inválidos, ou conta sem vínculo acadêmico.'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    login(request, usuario)
    return resposta_sessao(request, usuario)


@never_cache
@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_protect
def cadastrar_aluno(request):
    dados = CadastroAlunoSerializer(data=request.data)
    dados.is_valid(raise_exception=True)
    usuario = dados.save()
    login(request, usuario)
    return resposta_sessao(request, usuario, status.HTTP_201_CREATED)


@never_cache
@api_view(['POST'])
@csrf_protect
def sair(request):
    logout(request)
    return resposta_sessao(request, request.user)
