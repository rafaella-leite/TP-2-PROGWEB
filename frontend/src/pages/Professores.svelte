<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, porId } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Professor' },
    { key: 'departamento', label: 'Departamento' },
    { key: 'departamento_sigla', label: 'Sigla', align: 'center' },
    { key: 'unidade', label: 'Unidade acadêmica' }
  ];

  let departamentos = [];
  let deptos = new Map();
  let unis = new Map();

  $: fields = [
    { name: 'nome', label: 'Nome', placeholder: 'Nome completo do professor' },
    {
      name: 'departamento',
      label: 'Departamento',
      type: 'select',
      placeholder: 'Selecione o departamento',
      options: departamentos.map((d) => ({ value: String(d.id), label: `${d.nome} (${d.sigla})` }))
    }
  ];

  async function load() {
    const [professores, listaDepartamentos, unidades] = await Promise.all([
      listar('professores'),
      listar('departamentos'),
      listar('unidades-academicas')
    ]);
    departamentos = listaDepartamentos;
    deptos = porId(listaDepartamentos);
    unis = porId(unidades);

    return professores.map((professor) => {
      const depto = deptos.get(professor.departamento);
      return {
        id: professor.id,
        nome: professor.nome,
        departamento: depto?.nome || '',
        departamento_sigla: depto?.sigla || '',
        unidade: unis.get(depto?.unidade_academica)?.nome || ''
      };
    });
  }

  function detalhes(professor) {
    const depto = deptos.get(professor.departamento);
    const unidade = unis.get(depto?.unidade_academica);
    return [
      { label: 'Nome', value: professor.nome },
      { label: 'Departamento', value: depto ? `${depto.nome} (${depto.sigla})` : '' },
      { label: 'Unidade acadêmica', value: unidade ? `${unidade.nome} (${unidade.sigla})` : '' }
    ];
  }

  function stats(rows) {
    return [
      { title: 'Total de professores', value: rows.length, description: 'Professores cadastrados no sistema', icon: 'co_present' },
      {
        title: 'Departamentos com professores',
        value: new Set(rows.map((r) => r.departamento).filter(Boolean)).size,
        description: 'Departamentos representados na listagem',
        icon: 'apartment',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  title="Professores"
  entityLabel="professores"
  description="Consulte e gerencie os professores e seus departamentos."
  endpoint="professores"
  singular="professor"
  newLabel="Novo professor"
  deleteWarning="os TCCs em que este professor é orientador, presidente ou membro da banca também serão excluídos."
  {load}
  {columns}
  {fields}
  {detalhes}
  {stats}
  searchKeys={['nome', 'departamento', 'departamento_sigla', 'unidade']}
  searchPlaceholder="Buscar por nome, departamento ou unidade..."
  filterKey="departamento"
  filterLabel="Todos os departamentos"
/>
