<script>
  import '../../styles/feedback-message.css';

  export let type = 'error';
  export let message = '';
  export let actionLabel = 'Fechar';
  export let onAction = () => {};
</script>

{#if message}
  <div class="feedback-message feedback-message--{type}" role={type === 'error' ? 'alert' : 'status'}>
    <span>{message}</span>
    <button class="entity-page__link-button" onclick={onAction}>{actionLabel}</button>
  </div>
{/if}
