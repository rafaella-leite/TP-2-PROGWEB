<script>
  import EntityPage from '../components/EntityPage.svelte';
  import { listar, porId, contarPor } from '../services/entidades.js';

  const columns = [
    { key: 'nome', label: 'Departamento' },
    { key: 'sigla', label: 'Sigla', align: 'center' },
    { key: 'unidade', label: 'Unidade acadêmica' },
    { key: 'total_professores', label: 'Professores', align: 'center' }
  ];

  let unidades = [];
  let unis = new Map();
  let professoresPorDepto = new Map();

  $: fields = [
    { name: 'nome', label: 'Nome', placeholder: 'Ex.: Ciência da Computação' },
    { name: 'sigla', label: 'Sigla', placeholder: 'Ex.: DCC', hint: 'Até 10 caracteres. Deve ser única.' },
    {
      name: 'unidade_academica',
      label: 'Unidade acadêmica',
      type: 'select',
      placeholder: 'Selecione a unidade',
      options: unidades.map((u) => ({ value: String(u.id), label: `${u.nome} (${u.sigla})` }))
    }
  ];

  async function load() {
    const [departamentos, listaUnidades, professores] = await Promise.all([
      listar('departamentos'),
      listar('unidades-academicas'),
      listar('professores')
    ]);
    unidades = listaUnidades;
    unis = porId(listaUnidades);
    professoresPorDepto = contarPor(professores, 'departamento');

    return departamentos.map((depto) => ({
      id: depto.id,
      nome: depto.nome,
      sigla: depto.sigla,
      unidade: unis.get(depto.unidade_academica)?.nome || '',
      total_professores: professoresPorDepto.get(depto.id) || 0
    }));
  }

  function detalhes(depto) {
    const unidade = unis.get(depto.unidade_academica);
    return [
      { label: 'Nome', value: depto.nome },
      { label: 'Sigla', value: depto.sigla },
      { label: 'Unidade acadêmica', value: unidade ? `${unidade.nome} (${unidade.sigla})` : '' },
      { label: 'Professores', value: professoresPorDepto.get(depto.id) || 0 }
    ];
  }

  function stats(rows) {
    return [
      { title: 'Total de departamentos', value: rows.length, description: 'Departamentos cadastrados no sistema', icon: 'apartment' },
      {
        title: 'Unidades representadas',
        value: new Set(rows.map((r) => r.unidade).filter(Boolean)).size,
        description: 'Unidades acadêmicas com departamentos',
        icon: 'account_balance',
        color: 'blue'
      }
    ];
  }
</script>

<EntityPage
  eyebrow="INSTITUCIONAL"
  title="Departamentos"
  entityLabel="departamentos"
  description="Consulte e gerencie os departamentos e as unidades acadêmicas às quais pertencem."
  endpoint="departamentos"
  singular="departamento"
  newLabel="Novo departamento"
  deleteWarning="os professores deste departamento e os TCCs em que eles atuam também serão excluídos."
  {load}
  {columns}
  {fields}
  {detalhes}
  {stats}
  searchKeys={['nome', 'sigla', 'unidade']}
  searchPlaceholder="Buscar por nome, sigla ou unidade..."
  filterKey="unidade"
  filterLabel="Todas as unidades"
/>
