<script>
  import { normalizar } from '../services/entidades.js';
  import '../styles/searchable-select.css';

  export let id;
  export let value = '';
  export let options = [];
  export let placeholder = 'Digite para buscar...';
  export let emptyLabel = '';
  export let required = false;
  export let disabled = false;
  export let noResultsText = 'Nenhum resultado encontrado.';

  let texto = '';
  let aberto = false;
  let ativo = 0;
  let lista;

  $: selecionada = options.find((opcao) => String(opcao.value) === String(value));
  $: if (!aberto) texto = selecionada?.label || '';

  $: termo = normalizar(texto);
  $: filtradas = (aberto && termo && termo !== normalizar(selecionada?.label)
    ? options.filter((opcao) => normalizar(opcao.label).includes(termo))
    : options);
  $: itens = emptyLabel ? [{ value: '', label: emptyLabel }, ...filtradas] : filtradas;
  $: if (ativo >= itens.length) ativo = Math.max(0, itens.length - 1);

  function abrir() {
    if (disabled) return;
    aberto = true;
    const indice = itens.findIndex((item) => String(item.value) === String(value));
    ativo = indice >= 0 ? indice : 0;
  }

  function fechar() {
    aberto = false;
    texto = selecionada?.label || '';
  }

  function escolher(item) {
    value = item.value;
    aberto = false;
  }

  function digitar(event) {
    texto = event.currentTarget.value;
    aberto = true;
    ativo = 0;
    if (!texto && !required) value = '';
  }

  function moverDestaque(passo) {
    if (!aberto) return abrir();
    ativo = (ativo + passo + itens.length) % itens.length;
    lista?.children[ativo]?.scrollIntoView({ block: 'nearest' });
  }

  function teclar(event) {
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      moverDestaque(1);
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      moverDestaque(-1);
    } else if (event.key === 'Enter' && aberto) {
      event.preventDefault();
      if (itens[ativo]) escolher(itens[ativo]);
    } else if (event.key === 'Escape' && aberto) {
      event.preventDefault();
      event.stopPropagation();
      fechar();
    }
  }
</script>

<div class="searchable-select" class:searchable-select--open={aberto}>
  <input
    {id}
    type="text"
    role="combobox"
    autocomplete="off"
    aria-expanded={aberto}
    aria-controls={`${id}-lista`}
    aria-activedescendant={aberto && itens[ativo] ? `${id}-opcao-${ativo}` : undefined}
    value={texto}
    {placeholder}
    {required}
    {disabled}
    onfocus={abrir}
    onclick={abrir}
    oninput={digitar}
    onkeydown={teclar}
    onblur={fechar}
  />
  <span class="searchable-select__arrow" aria-hidden="true">▾</span>

  {#if aberto}
    <ul class="searchable-select__list" id={`${id}-lista`} role="listbox" bind:this={lista}>
      {#each itens as item, indice (item.value)}
        <li
          id={`${id}-opcao-${indice}`}
          role="option"
          aria-selected={String(item.value) === String(value)}
          class:searchable-select__option--active={indice === ativo}
          class:searchable-select__option--selected={String(item.value) === String(value)}
          class:searchable-select__option--empty={item.value === ''}
          onmousedown={(event) => { event.preventDefault(); escolher(item); }}
          onmouseenter={() => (ativo = indice)}
        >
          {item.label}
        </li>
      {/each}

      {#if filtradas.length === 0}
        <li class="searchable-select__no-results" role="presentation">{noResultsText}</li>
      {/if}
    </ul>
  {/if}
</div>
