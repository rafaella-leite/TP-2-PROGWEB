<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, porId, contarPor } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Departamento' },
    { key: 'sigla', label: 'Sigla', align: 'center' },
    { key: 'unidade', label: 'Unidade acadêmica' },
    { key: 'total_professores', label: 'Professores', align: 'center' }
  ];

  async function load() {
    const [departamentos, unidades, professores] = await Promise.all([
      listar('departamentos'),
      listar('unidades-academicas'),
      listar('professores')
    ]);
    const unis = porId(unidades);
    const professoresPorDepto = contarPor(professores, 'departamento');

    return departamentos.map((depto) => ({
      id: depto.id,
      nome: depto.nome,
      sigla: depto.sigla,
      unidade: unis.get(depto.unidade_academica)?.nome || '',
      total_professores: professoresPorDepto.get(depto.id) || 0
    }));
  }

  function stats(rows) {
    return [
      { title: 'Total de departamentos', value: rows.length, description: 'Departamentos cadastrados no sistema', icon: '▥' },
      {
        title: 'Unidades representadas',
        value: new Set(rows.map((r) => r.unidade).filter(Boolean)).size,
        description: 'Unidades acadêmicas com departamentos',
        icon: '⌂',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  eyebrow="INSTITUCIONAL"
  title="Departamentos"
  entityLabel="departamentos"
  description="Consulte os departamentos e as unidades acadêmicas às quais pertencem."
  {load}
  {columns}
  {stats}
  searchKeys={['nome', 'sigla', 'unidade']}
  searchPlaceholder="Buscar por nome, sigla ou unidade..."
  filterKey="unidade"
  filterLabel="Todas as unidades"
/>
