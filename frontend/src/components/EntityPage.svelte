<script>
  import { onMount } from 'svelte';
  import SearchBar from './SearchBar.svelte';
  import DataTable from './DataTable.svelte';
  import Pagination from './Pagination.svelte';
  import StatCard from './StatCard.svelte';
  import { normalizar } from '../services/entidades.js';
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

  let rows = [];
  let loading = true;
  let errorMessage = '';
  let search = '';
  let filtro = '';
  let currentPage = 1;

  async function carregar() {
    loading = true;
    errorMessage = '';
    try {
      rows = await load();
    } catch (error) {
      errorMessage = error instanceof Error ? error.message : `Não foi possível carregar ${entityLabel}.`;
    } finally {
      loading = false;
    }
  }

  function limparFiltros() {
    search = '';
    filtro = '';
  }

  $: filterOptions = filterKey
    ? [...new Set(rows.map((row) => row[filterKey]).filter(Boolean))].sort((a, b) =>
        String(a).localeCompare(String(b), 'pt-BR')
      )
    : [];

  $: termo = normalizar(search);

  $: filtrados = rows.filter((row) => {
    const casaBusca = !termo || searchKeys.some((key) => normalizar(row[key]).includes(termo));
    const casaFiltro = !filtro || row[filterKey] === filtro;
    return casaBusca && casaFiltro;
  });

  $: search, filtro, (currentPage = 1);

  $: totalPages = Math.max(1, Math.ceil(filtrados.length / pageSize));
  $: if (currentPage > totalPages) currentPage = totalPages;
  $: pagina = filtrados.slice((currentPage - 1) * pageSize, currentPage * pageSize);
  $: indicadores = stats(rows);

  onMount(carregar);
</script>

<svelte:head>
  <title>{title} | Gestão de TCCs</title>
</svelte:head>

<div class="entity-page">
  <header class="entity-page__header">
    <div>
      <span class="entity-page__eyebrow">{eyebrow}</span>
      <h1 class="entity-page__title">{title}</h1>
      {#if description}<p class="entity-page__muted">{description}</p>{/if}
    </div>

    <button class="entity-page__control entity-page__refresh" onclick={carregar} disabled={loading}>
      ↻ Atualizar dados
    </button>
  </header>

  {#if errorMessage}
    <div class="entity-page__error" role="alert">
      <span>{errorMessage}</span>
      <button class="entity-page__link-button" onclick={carregar}>Tentar novamente</button>
    </div>
  {/if}

  {#if indicadores.length}
    <section class="entity-page__stats">
      {#each indicadores as stat (stat.title)}
        <StatCard
          title={stat.title}
          value={loading ? '--' : stat.value}
          description={stat.description || ''}
          icon={stat.icon || '▦'}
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

    <div class="entity-page__filters">
      <div class="entity-page__search">
        <SearchBar bind:value={search} placeholder={searchPlaceholder} />
      </div>

      {#if filterKey}
        <select class="entity-page__control entity-page__select" bind:value={filtro} aria-label={filterLabel}>
          <option value="">{filterLabel}</option>
          {#each filterOptions as opcao (opcao)}
            <option value={opcao}>{opcao}</option>
          {/each}
        </select>
      {/if}

      {#if search || filtro}
        <button class="entity-page__link-button entity-page__muted" onclick={limparFiltros}>Limpar filtros</button>
      {/if}
    </div>

    <DataTable
      {columns}
      items={pagina}
      {loading}
      emptyMessage={`Nenhum registro de ${entityLabel} encontrado.`}
    />

    <footer class="entity-page__footer entity-page__muted">
      <span>Página {currentPage} de {totalPages}</span>
      <Pagination {currentPage} {totalPages} onPageChange={(page) => (currentPage = page)} />
    </footer>
  </section>
</div>
