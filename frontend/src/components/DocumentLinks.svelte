<script>
  import '../styles/document-links.css';

  export let viewUrl = '';
  export let downloadUrl = '';
  export let label = 'documento';
</script>

{#if viewUrl || downloadUrl}
  <span class="document-links">
    {#if viewUrl}
      <a class="document-links__link" href={viewUrl} target="_blank" rel="noreferrer" aria-label={`Visualizar ${label}`}>
        <span aria-hidden="true">◉</span> Visualizar
      </a>
    {/if}

    {#if downloadUrl}
      <a class="document-links__link" href={downloadUrl} aria-label={`Baixar ${label}`}>
        <span aria-hidden="true">⤓</span> Baixar
      </a>
    {/if}
  </span>
{/if}
