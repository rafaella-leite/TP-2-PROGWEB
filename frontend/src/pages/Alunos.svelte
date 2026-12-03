<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, porId } from '../services/entidades.js';

  let cursos = [];
  let cursosPorId = new Map();

  $: fields = [
    { name: 'nome', label: 'Nome completo', placeholder: 'Nome do aluno' },
    { name: 'matricula', label: 'Matrícula', placeholder: 'Número de matrícula' },
    {
      name: 'curso', label: 'Curso', type: 'select',
      options: cursos.map((curso) => ({ value: String(curso.id), label: `${curso.nome} (${curso.sigla})` }))
    }
  ];

  async function load() {
    const [alunos, listaCursos] = await Promise.all([listar('alunos'), listar('cursos')]);
    cursos = listaCursos;
    cursosPorId = porId(listaCursos);
    return alunos.map((aluno) => ({
      ...aluno,
      curso_nome: cursosPorId.get(Number(aluno.curso))?.nome || 'Não informado',
      curso_codigo: cursosPorId.get(Number(aluno.curso))?.codigo || 'Não informado'
    }));
  }

  function detalhes(aluno) {
    return [
      { label: 'Nome', value: aluno.nome },
      { label: 'Matrícula', value: aluno.matricula },
      { label: 'Curso', value: cursosPorId.get(Number(aluno.curso))?.nome || 'Não informado' },
      { label: 'Código do curso', value: cursosPorId.get(Number(aluno.curso))?.codigo || 'Não informado' }
    ];
  }

  function stats(rows) {
    return [
      { title: 'Total de alunos', value: rows.length, description: 'Alunos cadastrados', icon: 'school' },
      { title: 'Cursos com alunos', value: new Set(rows.map((aluno) => aluno.curso)).size, icon: 'menu_book', color: 'blue' }
    ];
  }

  const columns = [
    { key: 'nome', label: 'Aluno' },
    { key: 'matricula', label: 'Matrícula' },
    { key: 'curso_nome', label: 'Curso' },
    { key: 'curso_codigo', label: 'Código do curso' }
  ];
</script>

<EntityPage
  title="Alunos"
  description="Cadastre, consulte e edite os alunos e seus cursos."
  entityLabel="alunos"
  endpoint="alunos"
  singular="aluno"
  newLabel="Novo aluno"
  showDelete={false}
  {load}
  {columns}
  {fields}
  {detalhes}
  {stats}
  searchKeys={['nome', 'matricula', 'curso_nome', 'curso_codigo']}
  searchPlaceholder="Buscar por nome, matrícula ou curso..."
  filterKey="curso_nome"
  filterLabel="Todos os cursos"
/>
