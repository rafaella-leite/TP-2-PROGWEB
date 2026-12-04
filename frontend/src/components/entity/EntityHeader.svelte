<script>
  import '../../styles/entity-header.css';

  export let eyebrow = '';
  export let title = '';
  export let description = '';
</script>

<header class="entity-header">
  <div>
    <span class="entity-header__eyebrow">{eyebrow}</span>
    <h1 class="entity-header__title">{title}</h1>
    {#if description}<p class="entity-page__muted">{description}</p>{/if}
  </div>

  <div class="entity-header__actions">
    <slot />
  </div>
</header>
