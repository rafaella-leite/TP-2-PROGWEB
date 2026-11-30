from django.contrib import admin
from django.contrib.admin.widgets import AdminFileWidget
from django.db.models import FileField

from .models import UnidadeAcademica, Departamento, Curso, Aluno, Professor, TCC


class LinkArquivo(str):
    url: str


class ArquivoTCCWidget(AdminFileWidget):
    def format_value(self, value):
        if not self.is_initial(value):
            return None
        link = LinkArquivo(value.name)
        link.url = value.instance.url_arquivo
        return link


@admin.register(UnidadeAcademica)
class UnidadeAcademicaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'sigla')

@admin.register(Departamento)
class DepartamentoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'sigla', 'unidade_academica')

@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'sigla', 'codigo')

@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'matricula', 'curso', 'usuario')
    search_fields = ('nome', 'matricula')

@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ('nome', 'departamento', 'usuario')
    search_fields = ('nome', 'departamento__nome')

@admin.register(TCC)
class TCCAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'aluno', 'orientador', 'status', 'tipo', 'semestre_letivo_defesa')
    list_filter = ('status', 'tipo', 'semestre_letivo_defesa', 'idioma')
    search_fields = ('titulo', 'resumo', 'palavras_chave')
    formfield_overrides = {FileField: {'widget': ArquivoTCCWidget}}
