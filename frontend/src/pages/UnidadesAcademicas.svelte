<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, contarPor } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Unidade acadêmica' },
    { key: 'sigla', label: 'Sigla', align: 'center' },
    { key: 'total_departamentos', label: 'Departamentos', align: 'center' }
  ];

  const fields = [
    { name: 'nome', label: 'Nome', placeholder: 'Ex.: Instituto de Ciências Exatas e Tecnológicas' },
    { name: 'sigla', label: 'Sigla', placeholder: 'Ex.: ICET', hint: 'Até 10 caracteres. Deve ser única.' }
  ];

  let deptosPorUnidade = new Map();

  async function load() {
    const [unidades, departamentos] = await Promise.all([
      listar('unidades-academicas'),
      listar('departamentos')
    ]);
    deptosPorUnidade = contarPor(departamentos, 'unidade_academica');

    return unidades.map((unidade) => ({
      id: unidade.id,
      nome: unidade.nome,
      sigla: unidade.sigla,
      total_departamentos: deptosPorUnidade.get(unidade.id) || 0
    }));
  }

  function detalhes(unidade) {
    return [
      { label: 'Nome', value: unidade.nome },
      { label: 'Sigla', value: unidade.sigla },
      { label: 'Departamentos vinculados', value: deptosPorUnidade.get(unidade.id) || 0 }
    ];
  }

  function stats(rows) {
    return [
      { title: 'Total de unidades', value: rows.length, description: 'Unidades acadêmicas cadastradas', icon: 'account_balance' },
      {
        title: 'Departamentos vinculados',
        value: rows.reduce((soma, r) => soma + r.total_departamentos, 0),
        description: 'Soma dos departamentos de todas as unidades',
        icon: 'apartment',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  eyebrow="INSTITUCIONAL"
  title="Unidades acadêmicas"
  entityLabel="unidades acadêmicas"
  description="Consulte e gerencie as unidades acadêmicas e seus departamentos."
  endpoint="unidades-academicas"
  singular="unidade acadêmica"
  newLabel="Nova unidade"
  detailsTitle="Detalhes da unidade acadêmica"
  deleteWarning="os departamentos desta unidade, os professores desses departamentos e os TCCs em que eles atuam também serão excluídos."
  {load}
  {columns}
  {fields}
  {detalhes}
  {stats}
  searchKeys={['nome', 'sigla']}
  searchPlaceholder="Buscar por nome ou sigla..."
/>
