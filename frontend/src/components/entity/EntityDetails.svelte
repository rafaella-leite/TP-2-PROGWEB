<script>
  import '../../styles/entity-details.css';

  export let items = [];
</script>

<dl class="entity-details">
  {#each items as item (item.label)}
    <div>
      <dt>{item.label}</dt>
      <dd>{item.value === '' || item.value == null ? 'Não informado' : item.value}</dd>
    </div>
  {/each}
</dl>
