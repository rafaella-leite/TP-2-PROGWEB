<script>
  /** @type {File | null} */
  export let file = null;
  export let error = '';
  export let existingUrl = '';
  export let disabled = false;
  export let id = 'arquivo';

  /** @type {HTMLInputElement} */
  let input;

  function clearFile() {
    input.value = '';
    file = null;
    error = '';
  }

  function selectFile() {
    const selected = input.files?.[0];
    file = null;
    error = '';

    if (!selected) return;

    if (!/\.pdf$/i.test(selected.name) || selected.size === 0) {
      input.value = '';
      error = 'Selecione um arquivo PDF com conteúdo.';
      return;
    }

    file = selected;
  }
</script>

<div class="pdf-upload">
  <label for={id}>Arquivo PDF do TCC</label>
  <input
    {id}
    name="arquivo"
    type="file"
    accept=".pdf,application/pdf"
    bind:this={input}
    onchange={selectFile}
    {disabled}
    aria-invalid={Boolean(error)}
    aria-describedby={`${id}-hint${error ? ` ${id}-error` : ''}`}
  />

  <small id={`${id}-hint`}>
    {#if existingUrl}
      <a href={existingUrl} target="_blank" rel="noreferrer">Abrir arquivo atual</a>.
      Selecione um PDF para substituí-lo.
    {:else}
      Anexo opcional. Formato aceito: PDF.
    {/if}
  </small>

  {#if error}
    <p id={`${id}-error`} class="error" role="alert">{error}</p>
  {/if}

  {#if file || error}
    <button type="button" onclick={clearFile} {disabled}>Limpar seleção</button>
  {/if}
</div>

<style>
  .pdf-upload {
    display: grid;
    gap: 7px;
    min-width: 0;
  }

  label {
    font-size: 12px;
    font-weight: 600;
  }

  input {
    width: 100%;
    min-height: 42px;
    padding: 7px 12px;
    border: 1px solid var(--color-border);
    border-radius: var(--radius-md);
    background: var(--color-surface);
    font-size: 13px;
  }

  input::file-selector-button {
    margin-right: 8px;
  }

  small {
    color: var(--color-text-secondary);
    font-size: 12px;
  }

  a, button {
    color: var(--color-primary);
    text-decoration: underline;
  }

  button {
    justify-self: start;
    background: transparent;
    border: none;
    font-size: 12px;
  }

  .error {
    color: #9a4141;
    font-size: 12px;
  }
</style>
