<script>
  import Modal from '../Modal.svelte';
  import EntityDetails from './EntityDetails.svelte';
  import EntityForm from './EntityForm.svelte';

  export let modo = null;
  export let title = '';
  export let detailItems = [];
  export let fields = [];
  export let form = {};
  export let fieldErrors = {};
  export let formError = '';
  export let salvando = false;
  export let onClose = () => {};
  export let onEdit = () => {};
  export let onSubmit = () => {};

  const formId = 'entity-form';
</script>

<Modal open={modo !== null} {title} size="medium" closeDisabled={salvando} on:close={onClose}>
  {#if modo === 'detalhes'}
    <EntityDetails items={detailItems} />
  {:else if modo === 'criar' || modo === 'editar'}
    <EntityForm
      id={formId}
      {fields}
      bind:form
      {fieldErrors}
      {formError}
      disabled={salvando}
      {onSubmit}
    />
  {/if}

  <svelte:fragment slot="footer">
    <button type="button" class="entity-page__button" onclick={onClose} disabled={salvando}>
      {modo === 'detalhes' ? 'Fechar' : 'Cancelar'}
    </button>

    {#if modo === 'detalhes'}
      <button type="button" class="entity-page__button entity-page__button--primary" onclick={onEdit}>
        Editar
      </button>
    {:else}
      <button type="submit" form={formId} class="entity-page__button entity-page__button--primary" disabled={salvando}>
        {salvando ? 'Salvando...' : modo === 'editar' ? 'Salvar alterações' : 'Cadastrar'}
      </button>
    {/if}
  </svelte:fragment>
</Modal>
