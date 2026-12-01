from pathlib import Path

from rest_framework import serializers
from .models import UnidadeAcademica, Departamento, Curso, Aluno, Professor, TCC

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
