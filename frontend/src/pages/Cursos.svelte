<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, contarPor } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Curso' },
    { key: 'sigla', label: 'Sigla', align: 'center' },
    { key: 'codigo', label: 'Código', align: 'center' },
    { key: 'total_alunos', label: 'Alunos', align: 'center' }
  ];

  const fields = [
    { name: 'nome', label: 'Nome', placeholder: 'Ex.: Sistemas de Informação' },
    { name: 'sigla', label: 'Sigla', placeholder: 'Ex.: SI', hint: 'Até 10 caracteres. Deve ser única.' },
    { name: 'codigo', label: 'Código', placeholder: 'Ex.: G010', hint: 'Até 50 caracteres. Deve ser único.' }
  ];

  let alunosPorCurso = new Map();

  async function load() {
    const [cursos, alunos] = await Promise.all([listar('cursos'), listar('alunos')]);
    alunosPorCurso = contarPor(alunos, 'curso');

    return cursos.map((curso) => ({
      id: curso.id,
      nome: curso.nome,
      sigla: curso.sigla,
      codigo: curso.codigo,
      total_alunos: alunosPorCurso.get(curso.id) || 0
    }));
  }

  function detalhes(curso) {
    return [
      { label: 'Nome', value: curso.nome },
      { label: 'Sigla', value: curso.sigla },
      { label: 'Código', value: curso.codigo },
      { label: 'Alunos matriculados', value: alunosPorCurso.get(curso.id) || 0 }
    ];
  }

  function stats(rows) {
    return [
      { title: 'Total de cursos', value: rows.length, description: 'Cursos cadastrados no sistema', icon: 'menu_book' },
      {
        title: 'Alunos matriculados',
        value: rows.reduce((soma, r) => soma + r.total_alunos, 0),
        description: 'Soma dos alunos de todos os cursos',
        icon: 'school',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  eyebrow="INSTITUCIONAL"
  title="Cursos"
  entityLabel="cursos"
  description="Consulte e gerencie os cursos e a quantidade de alunos em cada um."
  endpoint="cursos"
  singular="curso"
  newLabel="Novo curso"
  deleteWarning="os alunos deste curso e os TCCs deles também serão excluídos."
  {load}
  {columns}
  {fields}
  {detalhes}
  {stats}
  searchKeys={['nome', 'sigla', 'codigo']}
  searchPlaceholder="Buscar por nome, sigla ou código..."
/>
