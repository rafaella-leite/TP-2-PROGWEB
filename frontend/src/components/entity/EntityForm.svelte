<script>
  import FormField from '../FormField.svelte';
  import '../../styles/entity-form.css';

  export let id = 'entity-form';
  export let fields = [];
  export let form = {};
  export let fieldErrors = {};
  export let formError = '';
  export let disabled = false;
  export let onSubmit = () => {};

  function enviar(event) {
    event.preventDefault();
    onSubmit();
  }
</script>

<form {id} class="entity-form" onsubmit={enviar}>
  {#each fields as field (field.name)}
    <FormField
      id={`${id}-${field.name}`}
      name={field.name}
      label={field.label}
      type={field.type || 'text'}
      placeholder={field.placeholder || ''}
      hint={field.hint || ''}
      options={field.options || []}
      required={field.required ?? true}
      {disabled}
      error={fieldErrors[field.name] || ''}
      bind:value={form[field.name]}
    />
  {/each}

  {#if formError}
    <p class="entity-form__error" role="alert">{formError}</p>
  {/if}
</form>
