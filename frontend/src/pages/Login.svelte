<script>
  import { getApiError, requestApi, sessao } from '../api.js';

  /** @type {(usuario: import('../api.js').Usuario) => void} */
  export let onLogin;

  let cadastro = false;
  let carregandoCursos = false;
  let salvando = false;
  let erro = '';
  let usuario = '';
  let matricula = '';
  let nome = '';
  let curso = '';
  let senha = '';
  /** @type {{ id: number, nome: string }[]} */
  let cursos = [];

  async function trocarFormulario() {
    cadastro = !cadastro;
    erro = '';
    senha = '';
    if (!cadastro || cursos.length) return;

    carregandoCursos = true;
    try {
      const resposta = await requestApi('cursos/');
      if (!resposta.ok) throw new Error(await getApiError(resposta, 'Não foi possível carregar os cursos.'));
      const dados = await resposta.json();
      cursos = (Array.isArray(dados) ? dados : dados.results || []).sort(
        (a, b) => a.nome.localeCompare(b.nome, 'pt-BR')
      );
      if (!cursos.length && cadastro) erro = 'O cadastro estará disponível quando houver cursos no sistema.';
    } catch (error) {
      if (cadastro) erro = error instanceof Error ? error.message : 'Não foi possível carregar os cursos.';
    } finally {
      carregandoCursos = false;
    }
  }

  /** @param {SubmitEvent} event */
  async function enviar(event) {
    event.preventDefault();
    if (salvando) return;
    salvando = true;
    erro = '';
    try {
      const perfil = cadastro
        ? await sessao('cadastro', { nome, matricula, curso, senha })
        : await sessao('login', { usuario, senha });
      if (perfil) onLogin(perfil);
    } catch (error) {
      erro = error instanceof Error ? error.message : 'Não foi possível concluir a solicitação.';
    } finally {
      salvando = false;
    }
  }
</script>

<svelte:head>
  <title>{cadastro ? 'Cadastro de aluno' : 'Entrar'} | Gestão de TCCs</title>
</svelte:head>

<main class="access">
  <div class="brand">
    <span>Gestão de TCCs</span>
    <p>Trabalhos de conclusão de curso</p>
  </div>

  <section class="access-card">
    <h1>{cadastro ? 'Cadastro de aluno' : 'Entrar'}</h1>
    <form onsubmit={enviar}>
      <fieldset disabled={salvando}>
        {#if cadastro}
          <label for="cadastro-nome">Nome completo</label>
          <input id="cadastro-nome" autocomplete="name" bind:value={nome} required maxlength="255" />

          <label for="cadastro-matricula">Matrícula</label>
          <input id="cadastro-matricula" autocomplete="username" bind:value={matricula} required maxlength="50" />

          <label for="cadastro-curso">Curso</label>
          <select id="cadastro-curso" bind:value={curso} required disabled={carregandoCursos}>
            <option value="">{carregandoCursos ? 'Carregando cursos…' : 'Selecione o curso'}</option>
            {#each cursos as item (item.id)}
              <option value={item.id}>{item.nome}</option>
            {/each}
          </select>
        {:else}
          <label for="login-usuario">Usuário ou matrícula</label>
          <input id="login-usuario" autocomplete="username" bind:value={usuario} required maxlength="150" />
        {/if}

        <label for="login-senha">Senha</label>
        <input
          id="login-senha"
          type="password"
          autocomplete={cadastro ? 'new-password' : 'current-password'}
          bind:value={senha}
          minlength={cadastro ? 8 : undefined}
          required
        />
        {#if cadastro}
          <small>Use pelo menos 8 caracteres.</small>
        {/if}

        {#if erro}
          <p class="error" role="alert">{erro}</p>
        {/if}

        <button class="submit" type="submit" disabled={cadastro && (!cursos.length || carregandoCursos)}>
          {salvando ? 'Aguarde…' : cadastro ? 'Criar conta' : 'Entrar'}
        </button>
      </fieldset>
    </form>

    {#if !cadastro}
      <p class="register">Primeiro acesso como aluno?</p>
    {/if}
    <button class="switch" type="button" onclick={trocarFormulario} disabled={salvando || carregandoCursos}>
      {cadastro ? 'Voltar para o login' : 'Cadastrar como aluno'}
    </button>
  </section>
</main>

<style>
  .access {
    display: grid;
    align-content: center;
    justify-items: center;
    gap: 24px;
    min-height: 100vh;
    padding: 28px 18px;
    background: linear-gradient(155deg, var(--color-mint), var(--color-background) 60%);
  }

  .brand {
    color: var(--color-primary);
    text-align: center;
  }

  .brand span {
    font: 800 24px Manrope, sans-serif;
  }

  .access-card {
    width: min(100%, 420px);
    padding: clamp(22px, 6vw, 34px);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    background: var(--color-surface);
    box-shadow: var(--shadow-card);
  }

  fieldset {
    display: flex;
    flex-direction: column;
    border: 0;
    margin: 18px 0;
  }

  label {
    margin-bottom: 5px;
    font-weight: 600;
  }

  input, select {
    width: 100%;
    min-height: 44px;
    margin-bottom: 13px;
    padding: 8px 11px;
    color: var(--color-text);
    background: var(--color-surface);
    border: 1px solid #aebfb7;
    border-radius: var(--radius-sm);
  }

  small {
    margin-top: -8px;
    color: #52645d;
  }

  .error {
    margin-top: 8px;
    color: #9b3434;
  }

  .submit {
    margin-top: 12px;
    min-height: 44px;
    border: 0;
    border-radius: var(--radius-sm);
    background: var(--color-primary);
    color: white;
    font-weight: 700;
  }

  .submit:hover { background: var(--color-primary-hover); }
  button:disabled { opacity: .6; cursor: wait; }

  .register { color: #52645d; }

  .switch {
    background: transparent;
    border: 0;
    padding: 6px 0;
    color: var(--color-primary);
    font-weight: 700;
    text-decoration: underline;
    text-underline-offset: 3px;
  }
</style>
