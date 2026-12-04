<script>
  import DocumentLinks from './DocumentLinks.svelte';

  /** @type {File | null} */
  export let file = null;
  export let error = '';
  export let disabled = false;
  export let id = 'arquivo';
  export let name = 'arquivo';
  export let label = 'Arquivo PDF do TCC';
  export let hint = 'Anexo opcional. Formato aceito: PDF.';
  export let maxSizeMb = 20;
  /** URL para visualizar o arquivo já enviado. */
  export let existingUrl = '';
  /** URL para baixar o arquivo já enviado. */
  export let existingDownloadUrl = '';

  /** @type {HTMLInputElement} */
  let input;

  /** @param {number} bytes */
  function formatSize(bytes) {
    if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1).replace('.', ',')} MB`;
  }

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

    if (maxSizeMb && selected.size > maxSizeMb * 1024 * 1024) {
      input.value = '';
      error = `O arquivo deve ter no máximo ${maxSizeMb} MB.`;
      return;
    }

    file = selected;
  }
</script>

<div class="pdf-upload">
  <label for={id}>{label}</label>
  <input
    {id}
    {name}
    type="file"
    accept=".pdf,application/pdf"
    bind:this={input}
    onchange={selectFile}
    {disabled}
    aria-invalid={Boolean(error)}
    aria-describedby={`${id}-hint${error ? ` ${id}-error` : ''}`}
  />

  <small id={`${id}-hint`}>
    {#if file}
      Selecionado: <strong>{file.name}</strong> ({formatSize(file.size)}).
    {:else if existingUrl || existingDownloadUrl}
      Já existe um arquivo enviado. Selecione um PDF para substituí-lo.
    {:else}
      {hint}
    {/if}
    {#if maxSizeMb}Tamanho máximo: {maxSizeMb} MB.{/if}
  </small>

  {#if !file && (existingUrl || existingDownloadUrl)}
    <DocumentLinks viewUrl={existingUrl} downloadUrl={existingDownloadUrl} label="arquivo atual" />
  {/if}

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

  button {
    justify-self: start;
    background: transparent;
    border: none;
    color: var(--color-primary);
    text-decoration: underline;
    font-size: 12px;
    cursor: pointer;
  }

  .error {
    margin: 0;
    color: #9a4141;
    font-size: 12px;
  }
</style>
