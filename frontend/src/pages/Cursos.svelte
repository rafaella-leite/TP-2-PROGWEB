<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, contarPor } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Curso' },
    { key: 'sigla', label: 'Sigla', align: 'center' },
    { key: 'codigo', label: 'Código', align: 'center' },
    { key: 'total_alunos', label: 'Alunos', align: 'center' }
  ];

  async function load() {
    const [cursos, alunos] = await Promise.all([listar('cursos'), listar('alunos')]);
    const alunosPorCurso = contarPor(alunos, 'curso');

    return cursos.map((curso) => ({
      id: curso.id,
      nome: curso.nome,
      sigla: curso.sigla,
      codigo: curso.codigo,
      total_alunos: alunosPorCurso.get(curso.id) || 0
    }));
  }

  function stats(rows) {
    return [
      { title: 'Total de cursos', value: rows.length, description: 'Cursos cadastrados no sistema', icon: '▣' },
      {
        title: 'Alunos matriculados',
        value: rows.reduce((soma, r) => soma + r.total_alunos, 0),
        description: 'Soma dos alunos de todos os cursos',
        icon: '♙',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  eyebrow="INSTITUCIONAL"
  title="Cursos"
  entityLabel="cursos"
  description="Consulte os cursos cadastrados e a quantidade de alunos em cada um."
  {load}
  {columns}
  {stats}
  searchKeys={['nome', 'sigla', 'codigo']}
  searchPlaceholder="Buscar por nome, sigla ou código..."
/>
