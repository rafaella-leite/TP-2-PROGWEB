from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UnidadeAcademicaViewSet, DepartamentoViewSet, CursoViewSet, 
    AlunoViewSet, ProfessorViewSet, TCCViewSet, DefesaViewSet, AvaliacaoViewSet
)

router = DefaultRouter()
router.register(r'unidades-academicas', UnidadeAcademicaViewSet)
router.register(r'departamentos', DepartamentoViewSet)
router.register(r'cursos', CursoViewSet)
router.register(r'alunos', AlunoViewSet)
router.register(r'professores', ProfessorViewSet)
router.register(r'tccs', TCCViewSet)
router.register(r'defesas', DefesaViewSet)
router.register(r'avaliacoes', AvaliacaoViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
