<script>
  import SearchBar from '../SearchBar.svelte';
  import '../../styles/entity-filters.css';

  export let search = '';
  export let filtro = '';
  export let searchPlaceholder = 'Buscar...';
  export let filterLabel = 'Todos';
  export let filterOptions = [];
  export let showFilter = false;

  function limpar() {
    search = '';
    filtro = '';
  }
</script>

<div class="entity-filters">
  <div class="entity-filters__search">
    <SearchBar bind:value={search} placeholder={searchPlaceholder} />
  </div>

  {#if showFilter}
    <select class="entity-page__control entity-filters__select" bind:value={filtro} aria-label={filterLabel}>
      <option value="">{filterLabel}</option>
      {#each filterOptions as opcao (opcao)}
        <option value={opcao}>{opcao}</option>
      {/each}
    </select>
  {/if}

  {#if search || filtro}
    <button class="entity-page__link-button entity-page__muted" onclick={limpar}>Limpar filtros</button>
  {/if}
</div>
