<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, porId } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Professor' },
    { key: 'departamento', label: 'Departamento' },
    { key: 'departamento_sigla', label: 'Sigla', align: 'center' },
    { key: 'unidade', label: 'Unidade acadêmica' }
  ];

  async function load() {
    const [professores, departamentos, unidades] = await Promise.all([
      listar('professores'),
      listar('departamentos'),
      listar('unidades-academicas')
    ]);
    const deptos = porId(departamentos);
    const unis = porId(unidades);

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

  function stats(rows) {
    return [
      { title: 'Total de professores', value: rows.length, description: 'Professores cadastrados no sistema', icon: '♧' },
      {
        title: 'Departamentos com professores',
        value: new Set(rows.map((r) => r.departamento).filter(Boolean)).size,
        description: 'Departamentos representados na listagem',
        icon: '▥',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  title="Professores"
  entityLabel="professores"
  description="Consulte os professores cadastrados e seus departamentos."
  {load}
  {columns}
  {stats}
  searchKeys={['nome', 'departamento', 'departamento_sigla', 'unidade']}
  searchPlaceholder="Buscar por nome, departamento ou unidade..."
  filterKey="departamento"
  filterLabel="Todos os departamentos"
/>
