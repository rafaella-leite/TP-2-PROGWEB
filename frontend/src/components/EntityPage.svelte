<script>
  import { onMount } from 'svelte';
  import DataTable from './DataTable.svelte';
  import Pagination from './Pagination.svelte';
  import StatCard from './StatCard.svelte';
  import EntityHeader from './entity/EntityHeader.svelte';
  import FeedbackMessage from './entity/FeedbackMessage.svelte';
  import EntityFilters from './entity/EntityFilters.svelte';
  import RowActions from './entity/RowActions.svelte';
  import EntityModal from './entity/EntityModal.svelte';
  import { buscar, salvar, excluir } from '../services/entidades.js';
  import { opcoesDeFiltro, filtrarLinhas, totalDePaginas, paginar } from '../utils/listagem.js';
  import { formularioDoRegistro, detalhesPadrao, mensagemDeErro, errosDoFormulario } from '../utils/formulario.js';
  import '../styles/entity-page.css';

  export let eyebrow = 'GERENCIAMENTO';
  export let title = '';
  export let description = '';
  export let entityLabel = 'registros';
  export let load;
  export let columns = [];
  export let searchKeys = [];
  export let searchPlaceholder = 'Buscar...';
  export let filterKey = '';
  export let filterLabel = 'Todos';
  export let stats = () => [];
  export let pageSize = 10;

  export let endpoint = '';
  export let singular = 'registro';
  export let newLabel = 'Novo registro';
  export let detailsTitle = '';
  export let fields = [];
  export let detalhes = null;
  export let deleteWarning = '';
  export let showDelete = true;

  let rows = [];
  let loading = true;
  let errorMessage = '';
  let search = '';
  let filtro = '';
  let currentPage = 1;

  let modo = null;
  let registro = null;
  let form = {};
  let errosCampos = {};
  let erroForm = '';
  let salvando = false;
  let abrindoId = null;
  let excluindoId = null;
  let mensagemSucesso = '';
  let erroAcao = '';

  $: filterOptions = opcoesDeFiltro(rows, filterKey);
  $: filtrados = filtrarLinhas(rows, { busca: search, camposBusca: searchKeys, campoFiltro: filterKey, filtro });
  $: search, filtro, (currentPage = 1);
  $: totalPages = totalDePaginas(filtrados.length, pageSize);
  $: if (currentPage > totalPages) currentPage = totalPages;
  $: pagina = paginar(filtrados, currentPage, pageSize);
  $: indicadores = stats(rows);

  $: podeEditar = Boolean(endpoint && fields.length);
  $: ocupado = abrindoId !== null || excluindoId !== null;
  $: tituloModal =
    modo === 'criar' ? newLabel : modo === 'editar' ? `Editar ${singular}` : detailsTitle || `Detalhes do ${singular}`;
  $: itensDetalhe = registro ? (detalhes ? detalhes(registro) : detalhesPadrao(fields, registro)) : [];

  async function carregar() {
    loading = true;
    errorMessage = '';
    try {
      rows = await load();
    } catch (error) {
      errorMessage = mensagemDeErro(error, `Não foi possível carregar ${entityLabel}.`);
    } finally {
      loading = false;
    }
  }

  function limparAvisos() {
    mensagemSucesso = '';
    erroAcao = '';
  }

  function abrirFormulario(dados) {
    form = formularioDoRegistro(fields, dados);
    errosCampos = {};
    erroForm = '';
    modo = dados ? 'editar' : 'criar';
  }

  function abrirCriacao() {
    limparAvisos();
    registro = null;
    abrirFormulario(null);
  }

  async function abrirRegistro(item, proximoModo) {
    limparAvisos();
    abrindoId = item.id;
    try {
      registro = await buscar(endpoint, item.id);
      if (proximoModo === 'editar') abrirFormulario(registro);
      else modo = 'detalhes';
    } catch (error) {
      erroAcao = mensagemDeErro(error, 'Não foi possível carregar o registro.');
    } finally {
      abrindoId = null;
    }
  }

  function fecharModal() {
    if (salvando) return;
    modo = null;
    registro = null;
  }

  async function enviarForm() {
    const editando = modo === 'editar';
    salvando = true;
    errosCampos = {};
    erroForm = '';
    try {
      await salvar(endpoint, form, editando ? registro.id : null);
      salvando = false;
      fecharModal();
      mensagemSucesso = editando ? 'Alterações salvas com sucesso.' : 'Cadastro realizado com sucesso.';
      await carregar();
    } catch (error) {
      const erros = errosDoFormulario(error);
      errosCampos = erros.campos;
      erroForm = erros.geral;
    } finally {
      salvando = false;
    }
  }

  async function removerRegistro(item) {
    limparAvisos();
    const aviso = deleteWarning ? `\n\nAtenção: ${deleteWarning}` : '';
    if (!confirm(`Deseja realmente excluir "${item.nome}"?${aviso}`)) return;

    excluindoId = item.id;
    try {
      await excluir(endpoint, item.id);
      mensagemSucesso = 'Registro excluído com sucesso.';
      await carregar();
    } catch (error) {
      erroAcao = mensagemDeErro(error, 'Não foi possível excluir o registro.');
    } finally {
      excluindoId = null;
    }
  }

  onMount(carregar);
</script>

<svelte:head>
  <title>{title} | Gestão de TCCs</title>
</svelte:head>

<div class="entity-page">
  <EntityHeader {eyebrow} {title} {description}>
    <button class="entity-page__control entity-page__refresh" onclick={carregar} disabled={loading}>
      ↻ Atualizar dados
    </button>

    {#if podeEditar}
      <button class="entity-page__button entity-page__button--primary" onclick={abrirCriacao}>
        + {newLabel}
      </button>
    {/if}
  </EntityHeader>

  <FeedbackMessage type="success" message={mensagemSucesso} onAction={() => (mensagemSucesso = '')} />
  <FeedbackMessage message={erroAcao} onAction={() => (erroAcao = '')} />
  <FeedbackMessage message={errorMessage} actionLabel="Tentar novamente" onAction={carregar} />

  {#if indicadores.length}
    <section class="entity-page__stats">
      {#each indicadores as stat (stat.title)}
        <StatCard
          title={stat.title}
          value={loading ? '--' : stat.value}
          description={stat.description || ''}
          icon={stat.icon || 'grid_view'}
          color={stat.color || 'green'}
        />
      {/each}
    </section>
  {/if}

  <section class="entity-page__card">
    <div class="entity-page__heading">
      <h2>Registros cadastrados</h2>
      <p class="entity-page__muted">{filtrados.length} registro(s) encontrado(s)</p>
    </div>

    <EntityFilters
      bind:search
      bind:filtro
      {searchPlaceholder}
      {filterLabel}
      {filterOptions}
      showFilter={Boolean(filterKey)}
    />

    <DataTable
      {columns}
      items={pagina}
      {loading}
      emptyMessage={`Nenhum registro de ${entityLabel} encontrado.`}
      showActions={podeEditar}
    >
      <svelte:fragment slot="actions" let:item>
        <RowActions
          {showDelete}
          disabled={ocupado}
          opening={abrindoId === item.id}
          deleting={excluindoId === item.id}
          onView={() => abrirRegistro(item, 'detalhes')}
          onEdit={() => abrirRegistro(item, 'editar')}
          onDelete={() => removerRegistro(item)}
        />
      </svelte:fragment>
    </DataTable>

    <footer class="entity-page__footer entity-page__muted">
      <span>Página {currentPage} de {totalPages}</span>
      <Pagination {currentPage} {totalPages} onPageChange={(page) => (currentPage = page)} />
    </footer>
  </section>
</div>

{#if podeEditar}
  <EntityModal
    {modo}
    title={tituloModal}
    detailItems={itensDetalhe}
    {fields}
    bind:form
    fieldErrors={errosCampos}
    formError={erroForm}
    {salvando}
    onClose={fecharModal}
    onEdit={() => abrirFormulario(registro)}
    onSubmit={enviarForm}
  />
{/if}
