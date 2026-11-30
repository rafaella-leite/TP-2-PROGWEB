
<script>
  import { createEventDispatcher } from 'svelte';

  const dispatch = createEventDispatcher();

  export let open = false;
  export let title = '';
  export let description = '';
  export let size = 'medium';
  export let closeOnBackdrop = true;
  export let closeDisabled = false;

  /** @type {HTMLDialogElement} */
  let dialog;

  $: if (dialog) {
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
  }

  function closeModal() {
    if (!closeDisabled) dispatch('close');
  }

  /**
   * @param {MouseEvent} event
   */
  function handleBackdropClick(event) {
    if (
      closeOnBackdrop &&
      event.target === event.currentTarget
    ) {
      closeModal();
    }
  }

  /** @param {Event} event */
  function handleCancel(event) {
    event.preventDefault();
    closeModal();
  }
</script>

<dialog
  bind:this={dialog}
  class="modal"
  class:small={size === 'small'}
  class:large={size === 'large'}
  aria-labelledby="modal-title"
  on:click={handleBackdropClick}
  on:cancel={handleCancel}
>
  {#if open}
    <header class="modal-header">
      <div class="header-content">
        <h2 id="modal-title">{title}</h2>

        {#if description}
          <p>{description}</p>
        {/if}
      </div>

      <button
        type="button"
        class="close-button"
        on:click={closeModal}
        disabled={closeDisabled}
        aria-label="Fechar janela"
      >
        ×
      </button>
    </header>

    <div class="modal-body">
      <slot />
    </div>

    <footer class="modal-footer">
      <slot name="footer" />
    </footer>
  {/if}
</dialog>

<style>
  .modal::backdrop {
    background: rgba(20, 35, 30, 0.48);
    backdrop-filter: blur(3px);
  }

  .modal {
    width: calc(100% - 48px);
    max-width: 560px;
    max-height: calc(100vh - 48px);
    margin: auto;
    flex-direction: column;
    color: var(--color-text);
    background: var(--color-surface);
    border: 0;
    border-radius: var(--radius-lg);
    box-shadow: 0 12px 40px rgba(20, 35, 30, 0.16);
    overflow: hidden;
  }

  .modal[open] {
    display: flex;
    animation: modal-enter 0.2s ease;
  }

  .modal.small {
    max-width: 400px;
  }

  .modal.large {
    max-width: 760px;
  }

  .modal-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 20px;
    padding: 24px;
    border-bottom: 1px solid var(--color-border);
  }

  .header-content {
    min-width: 0;
  }

  h2 {
    margin: 0;
    color: var(--color-text);
    font-family: 'Manrope', sans-serif;
    font-size: 19px;
    font-weight: 700;
  }

  .header-content p {
    margin: 6px 0 0;
    color: var(--color-text-secondary);
    font-size: 13px;
    line-height: 1.5;
  }

  .close-button {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 30px;
    height: 30px;
    flex-shrink: 0;
    border: none;
    border-radius: var(--radius-sm);
    background: transparent;
    color: var(--color-text-secondary);
    font-size: 25px;
    cursor: pointer;
  }

  .close-button:hover {
    background: var(--color-background);
    color: var(--color-text);
  }

  .modal-body {
    padding: 24px;
    overflow-y: auto;
  }

  .modal-footer {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 10px;
    padding: 18px 24px;
    border-top: 1px solid var(--color-border);
    background: var(--color-background);
  }

  @keyframes modal-enter {
    from {
      opacity: 0;
      transform: translateY(8px);
    }

    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @media (max-width: 600px) {
    .modal,
    .modal.small,
    .modal.large {
      width: calc(100% - 24px);
      max-height: 90vh;
    }

    .modal-header,
    .modal-body {
      padding: 20px;
    }
  }
</style>
