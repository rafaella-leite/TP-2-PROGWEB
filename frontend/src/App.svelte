
<script>
  import Dashboard from "./pages/Dashboard.svelte";
  import TCCs from "./pages/TCCs.svelte";
  import Defesas from "./pages/Defesas.svelte";
  import Alunos from "./pages/Alunos.svelte";
  import Professores from "./pages/Professores.svelte";
  import Cursos from "./pages/Cursos.svelte";
  import Departamentos from "./pages/Departamentos.svelte";
  import UnidadesAcademicas from "./pages/UnidadesAcademicas.svelte";

  let paginaAtual = "Dashboard";

  const menu = [
    {
      grupo: "GERENCIAMENTO",
      itens: [
        { nome: "Dashboard", icone: "dashboard" },
        { nome: "TCCs", icone: "description" },
        { nome: "Defesas e avaliações", icone: "event_available" },
        { nome: "Alunos", icone: "school" },
        { nome: "Professores", icone: "co_present" },
      ],
    },
    {
      grupo: "INSTITUCIONAL",
      itens: [
        { nome: "Cursos", icone: "menu_book" },
        { nome: "Departamentos", icone: "apartment" },
        { nome: "Unidades acadêmicas", icone: "account_balance" },
      ],
    },
  ];
</script>

<svelte:head>
  <title>Gestão de TCCs</title>
  <meta
    name="description"
    content="Sistema de gerenciamento de Trabalhos de Conclusão de Curso"
  />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
</svelte:head>

<div class="app-layout">
  <aside class="sidebar">
    <div class="sidebar-top">
      <div class="sidebar-heading">GESTÃO ACADÊMICA</div>

      <nav>
        {#each menu as grupo}
          <div class="menu-group">
            <span class="group-title">{grupo.grupo}</span>

            {#each grupo.itens as item}
              <button
                class:active={paginaAtual === item.nome}
                class="menu-item"
                aria-label={item.nome}
                title={item.nome}
                onclick={() => (paginaAtual = item.nome)}
              >
                <span class="menu-icon material-symbols-rounded" aria-hidden="true">
                  {item.icone}
                </span>
                <span class="menu-label">{item.nome}</span>
              </button>
            {/each}
          </div>
        {/each}
      </nav>
    </div>

    <div class="sidebar-bottom">
      <div class="sidebar-footer">
        <span class="footer-dot"></span>
        Sistema acadêmico
      </div>
    </div>
  </aside>

  <main class="main-area">
    <header class="header">
      <div class="breadcrumb">
        <span>Início</span>
        <span class="breadcrumb-separator">/</span>
        <strong>{paginaAtual}</strong>
      </div>

      <div class="header-actions">
        <span class="header-date">Painel de gerenciamento</span>

        <div class="profile">
          <div class="profile-avatar">A</div>
          <div class="profile-info">
            <strong>Administrador</strong>
            <span>Gestão acadêmica</span>
          </div>
        </div>
      </div>
    </header>

    <section class="page-content">
      {#if paginaAtual === "Dashboard"}
        <Dashboard />
      {:else if paginaAtual === "TCCs"}
        <TCCs />
      {:else if paginaAtual === "Defesas e avaliações"}
        <Defesas />
      {:else if paginaAtual === "Alunos"}
        <Alunos />
      {:else if paginaAtual === "Professores"}
        <Professores />
      {:else if paginaAtual === "Cursos"}
        <Cursos />
      {:else if paginaAtual === "Departamentos"}
        <Departamentos />
      {:else if paginaAtual === "Unidades acadêmicas"}
        <UnidadesAcademicas />
      {:else}
        <div class="page-heading">
          <div>
            <span class="eyebrow">GERENCIAMENTO</span>
            <h1>{paginaAtual}</h1>
            <p>Área reservada para o módulo {paginaAtual}.</p>
          </div>
        </div>
      {/if}
    </section>
  </main>
</div>

<style>
  .app-layout {
    display: flex;
    min-height: 100vh;
    width: 100%;
  }

  /* SIDEBAR */

  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    width: 250px;
    min-width: 250px;
    height: 100vh;
    background: var(--color-primary);
    color: white;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 30px 18px 20px;
    box-sizing: border-box;
    overflow-y: auto;
    z-index: 100;
  }

  .sidebar-heading {
    font-family: "Manrope", sans-serif;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.2px;
    padding: 0 12px;
    margin-bottom: 42px;
    color: #d2e8df;
  }

  .menu-group {
    margin-bottom: 30px;
  }

  .group-title {
    display: block;
    font-size: 10px;
    letter-spacing: 1px;
    font-weight: 600;
    color: #a9c5ba;
    padding: 0 12px;
    margin-bottom: 12px;
  }

  .menu-item {
    display: flex;
    align-items: center;
    gap: 13px;
    width: 100%;
    padding: 12px;
    border: 0;
    border-radius: 9px;
    color: #d5e4dd;
    background: transparent;
    text-align: left;
    font-size: 13px;
    margin-bottom: 5px;
    transition: background 0.2s, color 0.2s;
    cursor: pointer;
  }

  .menu-item:hover,
  .menu-item.active {
    background: #397568;
    color: white;
  }

  .menu-icon {
    width: 20px;
    min-width: 20px;
    font-size: 20px;
    text-align: center;
    line-height: 1;
  }

  .sidebar-footer {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 12px;
    color: #d2e8df;
    font-size: 11px;
    border-top: 1px solid #397568;
  }

  .footer-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #75a99a;
  }

  /* ÁREA PRINCIPAL */

  .main-area {
    flex: 1;
    min-width: 0;
    width: calc(100% - 250px);
    margin-left: 250px;
    box-sizing: border-box;
  }

  /* HEADER */

  .header {
    height: 76px;
    background: white;
    border-bottom: 1px solid var(--color-border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 38px;
    box-sizing: border-box;
  }

  .breadcrumb {
    display: flex;
    gap: 10px;
    align-items: center;
    font-size: 12px;
    color: var(--color-text-secondary);
    min-width: 0;
  }

  .breadcrumb strong {
    color: var(--color-text);
  }

  .breadcrumb-separator {
    color: #c4cec8;
  }

  .header-actions,
  .profile {
    display: flex;
    align-items: center;
  }

  .header-actions {
    gap: 25px;
  }

  .header-date {
    font-size: 12px;
    color: var(--color-text-secondary);
  }

  .profile {
    gap: 10px;
  }

  .profile-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: var(--color-mint);
    color: var(--color-primary);
    display: grid;
    place-items: center;
    font-weight: 700;
    flex-shrink: 0;
  }

  .profile-info {
    display: flex;
    flex-direction: column;
    font-size: 11px;
    gap: 2px;
  }

  .profile-info span {
    color: var(--color-text-secondary);
  }

  /* CONTEÚDO */

  .page-content {
    width: 100%;
    min-width: 0;
    padding: 38px;
    box-sizing: border-box;
  }

  .page-heading {
    margin-bottom: 30px;
  }

  .eyebrow {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: var(--color-secondary);
  }

  .page-heading h1 {
    font-size: 28px;
    margin: 7px 0;
  }

  .page-heading p {
    color: var(--color-text-secondary);
    font-size: 13px;
  }

  /* TABLETS E CELULARES */

  @media (max-width: 760px) {
    .sidebar {
      width: 65px;
      min-width: 65px;
      max-width: 65px;
      padding: 20px 7px;
      align-items: center;
    }

    .sidebar-heading,
    .group-title,
    .menu-label,
    .sidebar-footer {
      display: none;
    }

    .menu-group {
      width: 100%;
      margin-bottom: 22px;
    }

    .menu-item {
      width: 51px;
      height: 48px;
      padding: 0;
      margin: 0 auto 8px;
      justify-content: center;
      border-radius: 11px;
    }

    .menu-icon {
      display: block;
      width: 24px;
      min-width: 24px;
      font-size: 23px;
    }

    .main-area {
      width: calc(100% - 65px);
      margin-left: 65px;
    }

    .header {
      height: 64px;
      padding: 0 16px;
    }

    .header-date,
    .profile-info {
      display: none;
    }

    .header-actions {
      gap: 0;
    }

    .page-content {
      width: 100%;
      padding: 24px 16px;
    }
  }

  /* CELULARES PEQUENOS */

  @media (max-width: 400px) {
    .sidebar {
      width: 58px;
      min-width: 58px;
      max-width: 58px;
      padding: 18px 4px;
    }

    .menu-item {
      width: 48px;
      height: 46px;
    }

    .main-area {
      width: calc(100% - 58px);
      margin-left: 58px;
    }

    .header {
      padding: 0 12px;
    }

    .breadcrumb {
      gap: 7px;
      font-size: 11px;
    }

    .profile-avatar {
      width: 33px;
      height: 33px;
    }

    .page-content {
      padding: 20px 12px;
    }
  }
</style>
