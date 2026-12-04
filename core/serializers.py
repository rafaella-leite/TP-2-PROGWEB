from pathlib import Path

from rest_framework import serializers
from .models import UnidadeAcademica, Departamento, Curso, Aluno, Professor, TCC, Defesa, Avaliacao

class UnidadeAcademicaSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnidadeAcademica
        fields = '__all__'

class DepartamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamento
        fields = '__all__'

class CursoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curso
        fields = '__all__'

class AlunoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Aluno
        fields = '__all__'

class ProfessorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Professor
        fields = '__all__'

class TCCSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    idioma_display = serializers.CharField(source='get_idioma_display', read_only=True)

    def validate(self, attrs):
        if self.instance and 'arquivo' in attrs and (self.instance.arquivo_bloqueado or self.instance.status == '2'):
            raise serializers.ValidationError({'arquivo': 'O arquivo de um TCC aprovado não pode ser alterado.'})
        if self.instance and any(campo in attrs for campo in ('presidente', 'primeiro_membro', 'segundo_membro')):
            membros = {
                attrs[campo].pk if campo in attrs else getattr(self.instance, f'{campo}_id')
                for campo in ('presidente', 'primeiro_membro', 'segundo_membro')
            }
            if Avaliacao.objects.filter(defesa__tcc=self.instance).exclude(professor_id__in=membros).exists():
                raise serializers.ValidationError({'presidente': 'A banca não pode remover um membro que já avaliou a defesa.'})
        return attrs

    def validate_semestre_letivo_defesa(self, semestre):
        return semestre or None

    def validate_arquivo(self, arquivo):
        if arquivo is None:
            return arquivo

        if Path(arquivo.name).suffix.lower() != '.pdf':
            raise serializers.ValidationError('Envie um arquivo no formato PDF.')

        assinatura = arquivo.read(5)
        arquivo.seek(0)
        if assinatura != b'%PDF-':
            raise serializers.ValidationError('O arquivo selecionado não é um PDF válido.')

        return arquivo

    def update(self, instance, validated_data):
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)

        if validated_data:
            instance.save(update_fields=validated_data)
            instance.refresh_from_db()

        return instance

    class Meta:
        model = TCC
        fields = '__all__'
        read_only_fields = ['arquivo_bloqueado']


class DefesaSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        if self.instance and 'tcc' in attrs and attrs['tcc'].pk != self.instance.tcc_id:
            raise serializers.ValidationError({'tcc': 'O TCC da defesa não pode ser alterado.'})
        return attrs

    class Meta:
        model = Defesa
        fields = '__all__'


class AvaliacaoSerializer(serializers.ModelSerializer):
    def validate_nota(self, nota):
        if not 0 <= nota <= 10:
            raise serializers.ValidationError('A nota deve estar entre 0 e 10.')
        return nota

    def validate(self, attrs):
        defesa = attrs.get('defesa', self.instance.defesa if self.instance else None)
        professor = attrs.get('professor', self.instance.professor if self.instance else None)
        if defesa and professor and professor.pk not in {
            defesa.tcc.presidente_id, defesa.tcc.primeiro_membro_id, defesa.tcc.segundo_membro_id
        }:
            raise serializers.ValidationError({'professor': 'O avaliador deve pertencer à banca do TCC.'})
        if defesa and professor and Avaliacao.objects.filter(defesa=defesa, professor=professor).exclude(
            pk=self.instance.pk if self.instance else None
        ).exists():
            raise serializers.ValidationError({'professor': 'Este membro já avaliou a defesa.'})
        return attrs

    class Meta:
        model = Avaliacao
        fields = '__all__'
