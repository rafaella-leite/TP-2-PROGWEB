<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, contarPor } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Unidade acadêmica' },
    { key: 'sigla', label: 'Sigla', align: 'center' },
    { key: 'total_departamentos', label: 'Departamentos', align: 'center' }
  ];

  async function load() {
    const [unidades, departamentos] = await Promise.all([
      listar('unidades-academicas'),
      listar('departamentos')
    ]);
    const deptosPorUnidade = contarPor(departamentos, 'unidade_academica');

    return unidades.map((unidade) => ({
      id: unidade.id,
      nome: unidade.nome,
      sigla: unidade.sigla,
      total_departamentos: deptosPorUnidade.get(unidade.id) || 0
    }));
  }

  function stats(rows) {
    return [
      { title: 'Total de unidades', value: rows.length, description: 'Unidades acadêmicas cadastradas', icon: '⌂' },
      {
        title: 'Departamentos vinculados',
        value: rows.reduce((soma, r) => soma + r.total_departamentos, 0),
        description: 'Soma dos departamentos de todas as unidades',
        icon: '▥',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  eyebrow="INSTITUCIONAL"
  title="Unidades acadêmicas"
  entityLabel="unidades acadêmicas"
  description="Consulte as unidades acadêmicas e a quantidade de departamentos de cada uma."
  {load}
  {columns}
  {stats}
  searchKeys={['nome', 'sigla']}
  searchPlaceholder="Buscar por nome ou sigla..."
/>
