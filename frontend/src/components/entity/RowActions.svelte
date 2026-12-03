<script>
  import '../../styles/row-actions.css';

  export let disabled = false;
  export let opening = false;
  export let deleting = false;
  export let showDelete = true;
  export let onView = () => {};
  export let onEdit = () => {};
  export let onDelete = () => {};
</script>

<div class="row-actions">
  <button class="row-actions__button" onclick={onView} {disabled}>
    {opening ? 'Abrindo...' : 'Ver'}
  </button>
  <button class="row-actions__button" onclick={onEdit} {disabled}>
    Editar
  </button>
  {#if showDelete}
    <button class="row-actions__button row-actions__button--danger" onclick={onDelete} {disabled}>
      {deleting ? 'Excluindo...' : 'Excluir'}
    </button>
  {/if}
</div>
