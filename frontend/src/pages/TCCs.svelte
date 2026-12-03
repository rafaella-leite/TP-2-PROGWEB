
<script>
  import { onMount } from 'svelte';
  import Modal from '../components/Modal.svelte';
  import PdfUpload from '../components/PdfUpload.svelte';
  import DocumentLinks from '../components/DocumentLinks.svelte';
  import SearchableSelect from '../components/SearchableSelect.svelte';
  import StatusBadge from '../components/StatusBadge.svelte';

  /** @typedef {{ id: number; nome: string; matricula?: string }} Registro */
  /** @typedef {{
   * id: number;
   * titulo: string;
   * resumo: string;
   * palavras_chave: string;
   * tipo: string;
   * idioma: string;
   * aluno: number | string;
   * orientador: number | string;
   * coorientador: number | string | null;
   * presidente: number | string;
   * primeiro_membro: number | string;
   * segundo_membro: number | string;
   * semestre_letivo_defesa: string | null;
   * status: '0' | '1' | '2' | '3';
   * tipo_display?: string;
   * idioma_display?: string;
   * arquivo?: string | null;
   * arquivo_bloqueado?: boolean;
   * }} TCC */
  /** @typedef {{
   * titulo: string; resumo: string; palavras_chave: string; tipo: string;
   * idioma: string; aluno: string | number; orientador: string | number;
   * coorientador: string | number; presidente: string | number;
   * primeiro_membro: string | number; segundo_membro: string | number;
   * semestre_letivo_defesa: string; status: string;
   * }} FormularioTCC */
  /** @typedef {{ nome?: string }} RegistroRelacionado */

  const API = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api').replace(/\/+$/, '');

  const STATUS_OPTIONS = [
    { value: '0', label: 'Em Elaboração' },
    { value: '1', label: 'Enviado' },
    { value: '2', label: 'Aprovado' },
    { value: '3', label: 'Reprovado' }
  ];

  const TIPO_OPTIONS = [
    { value: 'MONOGRAFIA', label: 'Monografia' },
    { value: 'RELATORIO_ESTAGIO', label: 'Relatório de Estágio' },
    { value: 'RELATORIO_TECNICO', label: 'Relatório Técnico' },
    { value: 'ARTIGO', label: 'Artigo' }
  ];

  const IDIOMA_OPTIONS = [
    { value: 'PT', label: 'Português' },
    { value: 'EN', label: 'Inglês' }
  ];

  const SEMESTRES = [
    '2020/1', '2020/2', '2021/1', '2021/2', '2022/1', '2022/2',
    '2023/1', '2023/2', '2024/1', '2024/2', '2025/1', '2025/2', '2026/1'
  ];

  /** @type {TCC[]} */
  let tccs = [];
  /** @type {Registro[]} */
  let alunos = [];
  /** @type {Registro[]} */
  let professores = [];

  let loading = true;
  let saving = false;
  /** @type {number | null} */
  let deletingId = null;
  let loadError = '';
  let actionError = '';
  let formError = '';
  let fileError = '';
  let successMessage = '';
  let search = '';
  let filtroStatus = '';
  let filtroTipo = '';
  let filtroIdioma = '';
  let currentPage = 1;
  const pageSize = 10;
  /** @type {'create' | 'edit' | 'details' | 'status' | null} */
  let modal = null;
  /** @type {TCC | null} */
  let selectedTcc = null;
  /** @type {File | null} */
  let arquivo = null;
  let novoStatus = '';

  /** @returns {FormularioTCC} */
  function createEmptyForm() {
    return {
      titulo: '', resumo: '', palavras_chave: '', tipo: 'MONOGRAFIA', idioma: 'PT',
      aluno: '', orientador: '', coorientador: '', presidente: '',
      primeiro_membro: '', segundo_membro: '', semestre_letivo_defesa: '', status: '0'
    };
  }

  /** @type {FormularioTCC} */
  let form = createEmptyForm();

  /** @param {string} path @param {RequestInit} [options] */
  async function requestApi(path, options) {
    try {
      return await fetch(`${API}/${path}`, options);
    } catch {
      throw new Error('Não foi possível conectar à API. Tente novamente.');
    }
  }

  /** @param {string} endpoint @returns {Promise<any[]>} */
  async function getData(endpoint) {
    const response = await requestApi(`${endpoint}/`);
    if (!response.ok) throw new Error(`Erro ao carregar ${endpoint}.`);
    const data = await response.json();
    return Array.isArray(data) ? data : (data.results || []);
  }

  async function loadData() {
    loading = true;
    loadError = '';
    try {
      const [tccData, alunoData, professorData] = await Promise.all([
        getData('tccs'), getData('alunos'), getData('professores')
      ]);
      tccs = /** @type {TCC[]} */ (tccData).sort((a, b) => b.id - a.id);
      alunos = /** @type {Registro[]} */ (alunoData).sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'));
      professores = /** @type {Registro[]} */ (professorData).sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'));
    } catch (error) {
      loadError = error instanceof Error ? error.message : 'Não foi possível carregar os dados.';
    } finally {
      loading = false;
    }
  }

  $: opcoesAlunos = alunos.map((aluno) => ({
    value: aluno.id,
    label: aluno.matricula ? `${aluno.nome} (${aluno.matricula})` : aluno.nome
  }));
  $: opcoesProfessores = professores.map((professor) => ({ value: professor.id, label: professor.nome }));

  /** @param {Registro[]} collection @param {number | string | RegistroRelacionado | null | undefined} id */
  function getName(collection, id, fallback = 'Não informado') {
    if (id === null || id === undefined || id === '') return fallback;
    if (typeof id === 'object') return id.nome || fallback;
    const item = collection.find((registro) => String(registro.id) === String(id));
    return item?.nome || fallback;
  }

  /** @param {TCC} tcc */
  function getTipoLabel(tcc) {
    return tcc.tipo_display || TIPO_OPTIONS.find((option) => option.value === tcc.tipo)?.label || tcc.tipo || 'Não informado';
  }

  /** @param {TCC} tcc */
  function getIdiomaLabel(tcc) {
    return tcc.idioma_display || IDIOMA_OPTIONS.find((option) => option.value === tcc.idioma)?.label || tcc.idioma || 'Não informado';
  }

  /** @param {string} value */
  function normalizeSearch(value) {
    return value.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();
  }

  $: term = normalizeSearch(search.trim());
  $: filteredTccs = tccs.filter((tcc) => {
    const matchesStatus = !filtroStatus || String(tcc.status) === filtroStatus;
    const matchesTipo = !filtroTipo || tcc.tipo === filtroTipo;
    const matchesIdioma = !filtroIdioma || tcc.idioma === filtroIdioma;
    if (!(matchesStatus && matchesTipo && matchesIdioma)) return false;
    if (!term) return true;

    return [
      tcc.titulo, tcc.resumo, tcc.palavras_chave,
      getName(alunos, tcc.aluno, ''), getName(professores, tcc.orientador, '')
    ].some((field) => normalizeSearch(field).includes(term));
  });

  $: totalPages = Math.max(1, Math.ceil(filteredTccs.length / pageSize));
  $: paginatedTccs = filteredTccs.slice((currentPage - 1) * pageSize, currentPage * pageSize);
  $: totalTccs = tccs.length;
  $: totalEmElaboracao = tccs.filter((tcc) => String(tcc.status) === '0').length;
  $: totalEnviados = tccs.filter((tcc) => String(tcc.status) === '1').length;
  $: totalAprovados = tccs.filter((tcc) => String(tcc.status) === '2').length;
  $: totalReprovados = tccs.filter((tcc) => String(tcc.status) === '3').length;
  $: if (currentPage > totalPages) currentPage = totalPages;

  $: missingReferences = alunos.length === 0 || professores.length === 0;

  function resetPage() {
    currentPage = 1;
  }

  function clearFilters() {
    search = '';
    filtroStatus = '';
    filtroTipo = '';
    filtroIdioma = '';
    resetPage();
  }

  function resetFormFeedback() {
    formError = '';
    fileError = '';
    arquivo = null;
  }

  function openCreateModal() {
    selectedTcc = null;
    form = createEmptyForm();
    resetFormFeedback();
    modal = 'create';
  }

  /** @param {TCC} tcc */
  function openEditModal(tcc) {
    selectedTcc = tcc;
    form = {
      titulo: tcc.titulo || '', resumo: tcc.resumo || '', palavras_chave: tcc.palavras_chave || '',
      tipo: tcc.tipo || 'MONOGRAFIA', idioma: tcc.idioma || 'PT',
      aluno: tcc.aluno ?? '', orientador: tcc.orientador ?? '', coorientador: tcc.coorientador ?? '',
      presidente: tcc.presidente ?? '', primeiro_membro: tcc.primeiro_membro ?? '',
      segundo_membro: tcc.segundo_membro ?? '', semestre_letivo_defesa: tcc.semestre_letivo_defesa || '',
      status: String(tcc.status ?? '0')
    };
    resetFormFeedback();
    modal = 'edit';
  }

  /** @param {TCC} tcc */
  function openDetails(tcc) {
    selectedTcc = tcc;
    modal = 'details';
  }

  /** @param {TCC} tcc */
  function openStatusModal(tcc) {
    selectedTcc = tcc;
    novoStatus = String(tcc.status);
    formError = '';
    modal = 'status';
  }

  function closeModal() {
    modal = null;
    selectedTcc = null;
    resetFormFeedback();
  }

  /** @param {Response} response @param {string} fallback */
  async function getApiError(response, fallback) {
    const data = await response.json().catch(() => null);
    if (!data || typeof data !== 'object') return fallback;

    const messages = Object.values(data).flat().filter((message) => typeof message === 'string');
    return messages.join(' ') || fallback;
  }

  function buildPayload() {
    const { status, ...dados } = form;
    const fields = {
      ...dados,
      coorientador: dados.coorientador || null,
      semestre_letivo_defesa: dados.semestre_letivo_defesa || null,
      ...(modal === 'create' ? { status } : {})
    };

    if (!arquivo) return fields;

    const payload = new FormData();
    for (const [key, value] of Object.entries(fields)) {
      payload.append(key, String(value ?? ''));
    }
    payload.append('arquivo', arquivo);
    return payload;
  }

  function validateForm() {
    /** @type {[keyof FormularioTCC, string][]} */
    const requiredFields = [
      ['titulo', 'Título'], ['resumo', 'Resumo'], ['palavras_chave', 'Palavras-chave'],
      ['aluno', 'Aluno'], ['orientador', 'Orientador'], ['presidente', 'Presidente da banca'],
      ['primeiro_membro', 'Primeiro membro'], ['segundo_membro', 'Segundo membro']
    ];
    for (const [field, label] of requiredFields) {
      if (!String(form[field] ?? '').trim()) {
        formError = `Preencha o campo obrigatório ${label}.`;
        return false;
      }
    }
    return true;
  }

  /** @param {SubmitEvent} event */
  async function saveTcc(event) {
    event.preventDefault();
    formError = '';
    if (saving || fileError || missingReferences || !validateForm()) return;
    const id = modal === 'edit' ? selectedTcc?.id ?? null : null;
    await persistTcc(id, buildPayload(), id === null ? 'TCC cadastrado com sucesso.' : 'TCC atualizado com sucesso.');
  }

  /** @param {SubmitEvent} event */
  async function saveStatus(event) {
    event.preventDefault();
    if (!selectedTcc || saving || novoStatus === String(selectedTcc.status)) return;
    await persistTcc(selectedTcc.id, { status: novoStatus }, 'Status atualizado com sucesso.');
  }

  /** @param {number | null} id @param {FormData | object} payload @param {string} message */
  async function persistTcc(id, payload, message) {
    saving = true;
    formError = '';
    successMessage = '';
    actionError = '';
    try {
      const multipart = payload instanceof FormData;
      const response = await requestApi(id === null ? 'tccs/' : `tccs/${id}/`, {
        method: id === null ? 'POST' : 'PATCH',
        headers: multipart ? undefined : { 'Content-Type': 'application/json' },
        body: multipart ? payload : JSON.stringify(payload)
      });
      if (!response.ok) throw new Error(await getApiError(response, 'Não foi possível salvar o TCC.'));

      /** @type {TCC} */
      const saved = await response.json();
      tccs = id === null ? [saved, ...tccs] : tccs.map((tcc) => tcc.id === id ? saved : tcc);
      if (id === null) resetPage();
      successMessage = message;
      closeModal();
    } catch (error) {
      formError = error instanceof Error ? error.message : 'Não foi possível salvar o TCC.';
    } finally {
      saving = false;
    }
  }

  /** @param {TCC} tcc */
  async function deleteTcc(tcc) {
    if (deletingId !== null) return;
    const confirmed = confirm(`Deseja realmente excluir o TCC "${tcc.titulo}"?`);
    if (!confirmed) return;
    deletingId = tcc.id;
    actionError = '';
    successMessage = '';
    try {
      const response = await requestApi(`tccs/${tcc.id}/`, { method: 'DELETE' });
      if (!response.ok) throw new Error('Não foi possível excluir o TCC.');
      tccs = tccs.filter((item) => item.id !== tcc.id);
      successMessage = 'TCC excluído com sucesso.';
    } catch (error) {
      actionError = error instanceof Error ? error.message : 'Não foi possível excluir o TCC.';
    } finally {
      deletingId = null;
    }
  }

  function previousPage() { if (currentPage > 1) currentPage--; }
  function nextPage() { if (currentPage < totalPages) currentPage++; }

  /** @param {string | null | undefined} path */
  function getFileUrl(path) {
    if (!path) return '';
    const apiUrl = new URL(API, window.location.href);
    return new URL(path, apiUrl.origin).href;
  }

  /** @param {{ id: number, arquivo?: string | null } | null | undefined} tcc */
  function getDownloadUrl(tcc) {
    return tcc?.id && tcc.arquivo ? `${API}/tccs/${tcc.id}/download/` : '';
  }

  onMount(() => { void loadData(); });
</script>

<svelte:head>
  <title>TCCs | Gestão de TCCs</title>
</svelte:head>

<div class="tcc-page">
  <header class="page-header">
    <div>
      <h1>Gestão de TCCs</h1>
      <p>Gerencie os trabalhos de conclusão de curso cadastrados.</p>
    </div>

    <button class="primary-button" onclick={openCreateModal} disabled={loading || Boolean(loadError)}>
      + Novo TCC
    </button>
  </header>

  {#if loadError}
    <div class="feedback error" role="alert">
      <span>{loadError}</span>
      <button class="retry-button" onclick={loadData}>Tentar novamente</button>
    </div>
  {/if}

  {#if actionError}
    <div class="feedback error" role="alert">
      {actionError}
      <button aria-label="Dispensar mensagem" onclick={() => actionError = ''}>×</button>
    </div>
  {/if}

  {#if successMessage}
    <div class="feedback success" role="status">
      {successMessage}
      <button aria-label="Dispensar mensagem" onclick={() => successMessage = ''}>×</button>
    </div>
  {/if}

  <section class="summary-grid">
    <article class="summary-card">
      <span>Total de TCCs</span>
      <strong>{totalTccs}</strong>
      <small>Trabalhos cadastrados</small>
    </article>

    <article class="summary-card">
      <span>Em elaboração</span>
      <strong>{totalEmElaboracao}</strong>
      <small>Em desenvolvimento</small>
    </article>

    <article class="summary-card">
      <span>Enviados</span>
      <strong>{totalEnviados}</strong>
      <small>Aguardando avaliação</small>
    </article>

    <article class="summary-card">
      <span>Aprovados</span>
      <strong>{totalAprovados}</strong>
      <small>Trabalhos aprovados</small>
    </article>

    <article class="summary-card">
      <span>Reprovados</span>
      <strong>{totalReprovados}</strong>
      <small>Trabalhos reprovados</small>
    </article>
  </section>

  <section class="list-section">
    <div class="filters">
      <input
        class="search-input"
        type="search"
        bind:value={search}
        oninput={resetPage}
        aria-label="Buscar TCCs"
        placeholder="Buscar por título, aluno ou orientador..."
      />

      <select bind:value={filtroStatus} onchange={resetPage} aria-label="Filtrar por status">
        <option value="">Todos os status</option>
        {#each STATUS_OPTIONS as option}
          <option value={option.value}>{option.label}</option>
        {/each}
      </select>

      <select bind:value={filtroTipo} onchange={resetPage} aria-label="Filtrar por tipo">
        <option value="">Todos os tipos</option>
        {#each TIPO_OPTIONS as option}
          <option value={option.value}>{option.label}</option>
        {/each}
      </select>

      <select bind:value={filtroIdioma} onchange={resetPage} aria-label="Filtrar por idioma">
        <option value="">Todos os idiomas</option>
        {#each IDIOMA_OPTIONS as option}
          <option value={option.value}>{option.label}</option>
        {/each}
      </select>

      <button class="clear-button" onclick={clearFilters}>
        Limpar filtros
      </button>
    </div>

    <div class="table-heading">
      <div>
        <h2>Trabalhos cadastrados</h2>
        {#if !loading && !loadError}
          <p>{filteredTccs.length} {filteredTccs.length === 1 ? 'registro encontrado' : 'registros encontrados'}</p>
        {/if}
      </div>
    </div>

    <div class="table-container">
      <table>
        <thead>
          <tr>
            <th>Título</th>
            <th>Aluno</th>
            <th>Orientador</th>
            <th>Tipo</th>
            <th>Idioma</th>
            <th>Status</th>
            <th>Ações</th>
          </tr>
        </thead>

        <tbody>
          {#if loading}
            <tr>
              <td colspan="7" class="table-message">
                Carregando registros...
              </td>
            </tr>
          {:else if loadError || paginatedTccs.length === 0}
            <tr>
              <td colspan="7" class="table-message">
                {loadError ? 'Listagem indisponível.' : 'Nenhum TCC encontrado.'}
              </td>
            </tr>
          {:else}
            {#each paginatedTccs as tcc (tcc.id)}
              <tr>
                <td class="title-cell">{tcc.titulo}</td>
                <td>{getName(alunos, tcc.aluno)}</td>
                <td>{getName(professores, tcc.orientador)}</td>
                <td>{getTipoLabel(tcc)}</td>
                <td>{getIdiomaLabel(tcc)}</td>
                <td>
                  <StatusBadge status={tcc.status} />
                </td>
                <td>
                  <div class="row-actions">
                    <button class="action-button" onclick={() => openDetails(tcc)} disabled={deletingId === tcc.id}>
                      Ver
                    </button>
                    <button class="action-button" onclick={() => openEditModal(tcc)} disabled={deletingId === tcc.id}>
                      Editar
                    </button>
                    <button class="action-button" onclick={() => openStatusModal(tcc)} disabled={deletingId === tcc.id}>
                      Alterar status
                    </button>
                    <button class="action-button delete-action" onclick={() => deleteTcc(tcc)} disabled={deletingId !== null}>
                      Excluir
                    </button>
                  </div>
                </td>
              </tr>
            {/each}
          {/if}
        </tbody>
      </table>
    </div>

    <footer class="table-footer">
      <span>Página {currentPage} de {totalPages}</span>

      <div class="pagination">
        <button onclick={previousPage} disabled={currentPage <= 1}>
          Anterior
        </button>
        <button onclick={nextPage} disabled={currentPage >= totalPages}>
          Próxima
        </button>
      </div>
    </footer>
  </section>
</div>

<Modal
  open={modal !== null}
  title={modal === 'details' ? 'Detalhes do TCC' : modal === 'edit' ? 'Editar TCC' : modal === 'status' ? 'Alterar status' : 'Novo TCC'}
  size={modal === 'status' ? 'small' : 'large'}
  closeDisabled={saving}
  on:close={closeModal}
>
  {#if modal === 'details' && selectedTcc}
        <div class="details-grid">
          <div class="detail-item full">
            <span>Título</span>
            <strong>{selectedTcc.titulo}</strong>
          </div>

          <div class="detail-item full">
            <span>Resumo</span>
            <p>{selectedTcc.resumo || 'Não informado'}</p>
          </div>

          <div class="detail-item full">
            <span>Palavras-chave</span>
            <strong>{selectedTcc.palavras_chave || 'Não informado'}</strong>
          </div>

          <div class="detail-item">
            <span>Aluno</span>
            <strong>{getName(alunos, selectedTcc.aluno)}</strong>
          </div>

          <div class="detail-item">
            <span>Orientador</span>
            <strong>{getName(professores, selectedTcc.orientador)}</strong>
          </div>

          <div class="detail-item">
            <span>Coorientador</span>
            <strong>{getName(professores, selectedTcc.coorientador)}</strong>
          </div>

          <div class="detail-item">
            <span>Tipo</span>
            <strong>{getTipoLabel(selectedTcc)}</strong>
          </div>

          <div class="detail-item">
            <span>Idioma</span>
            <strong>{getIdiomaLabel(selectedTcc)}</strong>
          </div>

          <div class="detail-item">
            <span>Presidente da banca</span>
            <strong>{getName(professores, selectedTcc.presidente)}</strong>
          </div>

          <div class="detail-item">
            <span>Primeiro membro</span>
            <strong>{getName(professores, selectedTcc.primeiro_membro)}</strong>
          </div>

          <div class="detail-item">
            <span>Segundo membro</span>
            <strong>{getName(professores, selectedTcc.segundo_membro)}</strong>
          </div>

          <div class="detail-item">
            <span>Semestre de defesa</span>
            <strong>{selectedTcc.semestre_letivo_defesa || 'Não informado'}</strong>
          </div>

          <div class="detail-item">
            <span>Status</span>
            <StatusBadge status={selectedTcc.status} />
          </div>

          <div class="detail-item full">
            <span>Arquivo</span>
            {#if selectedTcc.arquivo}
              <DocumentLinks
                viewUrl={getFileUrl(selectedTcc.arquivo)}
                downloadUrl={getDownloadUrl(selectedTcc)}
                label="arquivo do TCC"
              />
            {:else}
              <p>Sem arquivo anexado.</p>
            {/if}
          </div>
        </div>

  {:else if modal === 'status' && selectedTcc}
    <form id="status-form" class="status-form" onsubmit={saveStatus}>
      <p class="status-title">{selectedTcc.titulo}</p>

      <div class="detail-item">
        <span>Status atual</span>
        <div><StatusBadge status={selectedTcc.status} /></div>
      </div>

      <div class="form-group">
        <label for="novo-status">Novo status</label>
        <select id="novo-status" bind:value={novoStatus} disabled={saving}>
          {#each STATUS_OPTIONS as option}
            <option value={option.value}>{option.label}</option>
          {/each}
        </select>
      </div>

      {#if formError}
        <p class="form-error" role="alert">{formError}</p>
      {/if}
    </form>
  {:else if modal === 'create' || modal === 'edit'}
    <form id="tcc-form" onsubmit={saveTcc}>
      <fieldset class="tcc-form" disabled={saving}>
        {#if missingReferences}
          <p class="form-error full" role="alert">O cadastro exige pelo menos um aluno e um professor cadastrados.</p>
        {/if}

          <div class="form-group full">
            <label for="titulo">Título do TCC *</label>
            <input id="titulo" bind:value={form.titulo} required maxlength="255" />
          </div>

          <div class="form-group full">
            <label for="resumo">Resumo *</label>
            <textarea id="resumo" bind:value={form.resumo} required rows="4"></textarea>
          </div>

          <div class="form-group full">
            <label for="palavras_chave">Palavras-chave *</label>
            <input id="palavras_chave" bind:value={form.palavras_chave} required maxlength="255" />
          </div>

          <div class="form-group">
            <label for="aluno">Aluno *</label>
            <SearchableSelect
              id="aluno"
              bind:value={form.aluno}
              options={opcoesAlunos}
              placeholder="Buscar aluno por nome ou matrícula..."
              required
            />
          </div>

          <div class="form-group">
            <label for="orientador">Orientador *</label>
            <SearchableSelect
              id="orientador"
              bind:value={form.orientador}
              options={opcoesProfessores}
              placeholder="Buscar orientador..."
              required
            />
          </div>

          <div class="form-group">
            <label for="coorientador">Coorientador</label>
            <SearchableSelect
              id="coorientador"
              bind:value={form.coorientador}
              options={opcoesProfessores}
              placeholder="Buscar coorientador..."
              emptyLabel="Nenhum"
            />
          </div>

          <div class="form-group">
            <label for="tipo">Tipo de trabalho *</label>
            <select id="tipo" bind:value={form.tipo} required>
              {#each TIPO_OPTIONS as option}
                <option value={option.value}>{option.label}</option>
              {/each}
            </select>
          </div>

          <div class="form-group">
            <label for="idioma">Idioma *</label>
            <select id="idioma" bind:value={form.idioma} required>
              {#each IDIOMA_OPTIONS as option}
                <option value={option.value}>{option.label}</option>
              {/each}
            </select>
          </div>

          <div class="form-group">
            <label for="semestre">Semestre de defesa</label>
            <select id="semestre" bind:value={form.semestre_letivo_defesa}>
              <option value="">Selecione</option>
              {#each SEMESTRES as semestre}
                <option value={semestre}>{semestre}</option>
              {/each}
            </select>
          </div>

          {#if modal === 'create'}
            <div class="form-group">
              <label for="status">Status</label>
              <select id="status" bind:value={form.status}>
                {#each STATUS_OPTIONS as option}
                  <option value={option.value}>{option.label}</option>
                {/each}
              </select>
            </div>
          {/if}

          <div class="form-group">
            <label for="presidente">Presidente da banca *</label>
            <SearchableSelect
              id="presidente"
              bind:value={form.presidente}
              options={opcoesProfessores}
              placeholder="Buscar professor..."
              required
            />
          </div>

          <div class="form-group">
            <label for="primeiro_membro">Primeiro membro *</label>
            <SearchableSelect
              id="primeiro_membro"
              bind:value={form.primeiro_membro}
              options={opcoesProfessores}
              placeholder="Buscar professor..."
              required
            />
          </div>

          <div class="form-group">
            <label for="segundo_membro">Segundo membro *</label>
            <SearchableSelect
              id="segundo_membro"
              bind:value={form.segundo_membro}
              options={opcoesProfessores}
              placeholder="Buscar professor..."
              required
            />
          </div>

          <div class="form-group full">
            {#if modal === 'edit' && (selectedTcc?.arquivo_bloqueado || selectedTcc?.status === '2')}
              <p>O TCC já foi aprovado. O arquivo está bloqueado para alterações.</p>
              {#if selectedTcc?.arquivo}
                <DocumentLinks viewUrl={getFileUrl(selectedTcc.arquivo)} downloadUrl={getDownloadUrl(selectedTcc)} label="arquivo do TCC" />
              {/if}
            {:else}
              <PdfUpload
                bind:file={arquivo}
                bind:error={fileError}
                existingUrl={getFileUrl(selectedTcc?.arquivo)}
                existingDownloadUrl={getDownloadUrl(selectedTcc)}
                disabled={saving}
              />
            {/if}
          </div>

          {#if formError}
            <p class="form-error full" role="alert">{formError}</p>
          {/if}
      </fieldset>
    </form>
  {/if}

  <svelte:fragment slot="footer">
    <button type="button" class="secondary-button" onclick={closeModal} disabled={saving}>
      {modal === 'details' ? 'Fechar' : 'Cancelar'}
    </button>

    {#if modal === 'details' && selectedTcc}
      <button class="primary-button" onclick={() => selectedTcc && openEditModal(selectedTcc)}>Editar TCC</button>
    {:else if modal === 'status' && selectedTcc}
      <button type="submit" form="status-form" class="primary-button" disabled={saving || novoStatus === String(selectedTcc.status)}>
        {saving ? 'Salvando...' : 'Salvar status'}
      </button>
    {:else}
      <button type="submit" form="tcc-form" class="primary-button" disabled={saving || missingReferences || Boolean(fileError)}>
        {saving ? 'Salvando...' : modal === 'edit' ? 'Salvar alterações' : 'Cadastrar TCC'}
      </button>
    {/if}
  </svelte:fragment>
</Modal>

<style>
  .tcc-page {
    width: 100%;
  }

  .page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    margin-bottom: 26px;
  }

  .page-header h1 {
    margin: 0;
    color: var(--color-text);
    font-family: 'Manrope', sans-serif;
    font-size: 25px;
  }

  .page-header p {
    margin: 7px 0 0;
    color: var(--color-text-secondary);
    font-size: 13px;
  }

  .summary-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 24px;
  }

  .summary-card {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 20px;
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-card);
  }

  .summary-card span {
    color: var(--color-text-secondary);
    font-size: 12px;
    font-weight: 600;
  }

  .summary-card strong {
    color: var(--color-text);
    font-family: 'Manrope', sans-serif;
    font-size: 27px;
  }

  .summary-card small {
    color: var(--color-text-light);
    font-size: 11px;
  }

  .list-section {
    padding: 22px;
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    box-shadow: var(--shadow-card);
  }

  .filters {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin-bottom: 26px;
  }

  .search-input {
    flex: 1 1 250px;
  }

  .filters input,
  .filters select {
    min-width: 140px;
    height: 42px;
    padding: 0 12px;
    border: 1px solid var(--color-border);
    border-radius: var(--radius-md);
    background: var(--color-surface);
    color: var(--color-text);
    font-family: inherit;
    font-size: 12px;
  }

  .filters input:focus,
  .filters select:focus {
    outline: none;
    border-color: var(--color-secondary);
  }

  .clear-button {
    height: 42px;
    padding: 0 12px;
    border: none;
    background: transparent;
    color: var(--color-text-secondary);
    font-family: inherit;
    font-size: 12px;
    cursor: pointer;
  }

  .table-heading {
    margin-bottom: 16px;
  }

  .table-heading h2 {
    margin: 0;
    color: var(--color-text);
    font-family: 'Manrope', sans-serif;
    font-size: 16px;
  }

  .table-heading p {
    margin: 5px 0 0;
    color: var(--color-text-secondary);
    font-size: 12px;
  }

  .table-container {
    width: 100%;
    overflow-x: auto;
    border: 1px solid var(--color-border);
    border-radius: var(--radius-md);
  }

  table {
    width: 100%;
    border-collapse: collapse;
    text-align: left;
    font-size: 12px;
  }

  thead {
    background: var(--color-background);
  }

  th {
    padding: 14px;
    color: var(--color-text-secondary);
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    white-space: nowrap;
  }

  td {
    padding: 14px;
    color: var(--color-text);
    border-top: 1px solid var(--color-border);
    vertical-align: middle;
  }

  tbody tr:hover {
    background: rgba(210, 232, 223, 0.18);
  }

  .title-cell {
    min-width: 180px;
    font-weight: 600;
  }

  .table-message {
    padding: 35px;
    text-align: center;
    color: var(--color-text-secondary);
  }

  .row-actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 4px;
    min-width: 140px;
    white-space: nowrap;
  }

  .action-button {
    padding: 6px;
    border: none;
    border-radius: 5px;
    background: transparent;
    color: var(--color-primary);
    font-family: inherit;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }

  .action-button:hover:not(:disabled) {
    background: var(--color-background);
  }

  .delete-action {
    color: var(--color-danger);
  }

  .table-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-top: 18px;
    color: var(--color-text-secondary);
    font-size: 12px;
  }

  .pagination {
    display: flex;
    gap: 8px;
  }

  .pagination button {
    padding: 8px 12px;
    border: 1px solid var(--color-border);
    border-radius: 7px;
    background: var(--color-surface);
    color: var(--color-text);
    cursor: pointer;
  }

  .pagination button:disabled {
    opacity: 0.45;
    cursor: not-allowed;
  }

  .primary-button,
  .secondary-button {
    min-height: 40px;
    padding: 0 17px;
    border-radius: var(--radius-md);
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }

  .primary-button {
    border: 1px solid var(--color-primary);
    background: var(--color-primary);
    color: white;
  }

  .primary-button:hover:not(:disabled) {
    background: var(--color-primary-hover);
  }

  .primary-button:disabled,
  .secondary-button:disabled,
  .action-button:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }

  .secondary-button {
    border: 1px solid var(--color-border);
    background: var(--color-surface);
    color: var(--color-text-secondary);
  }

  .feedback {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 16px;
    margin-bottom: 16px;
    border-radius: var(--radius-md);
    font-size: 13px;
  }

  .feedback button {
    border: none;
    background: transparent;
    font-size: 18px;
    cursor: pointer;
  }

  .feedback .retry-button {
    color: inherit;
    font-size: inherit;
    text-decoration: underline;
  }

  .feedback.error,
  .form-error {
    background: rgba(201, 107, 107, 0.1);
    color: var(--color-danger);
  }

  .feedback.success {
    background: rgba(57, 117, 104, 0.1);
    color: var(--color-success);
  }

  .tcc-form,
  .details-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 17px;
  }

  .tcc-form {
    min-width: 0;
    border: 0;
  }

  .status-form {
    display: grid;
    gap: 16px;
  }

  .status-title {
    font-weight: 600;
    overflow-wrap: anywhere;
  }

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 7px;
    min-width: 0;
  }

  .form-group.full,
  .detail-item.full,
  .form-error.full {
    grid-column: 1 / -1;
  }

  .form-group label {
    color: var(--color-text);
    font-size: 12px;
    font-weight: 600;
  }

  .form-group input,
  .form-group select,
  .form-group textarea {
    width: 100%;
    box-sizing: border-box;
    min-height: 42px;
    padding: 10px 12px;
    border: 1px solid var(--color-border);
    border-radius: var(--radius-md);
    outline: none;
    background: var(--color-surface);
    color: var(--color-text);
    font-family: inherit;
    font-size: 13px;
  }

  .form-group textarea {
    min-height: 100px;
    resize: vertical;
  }

  .form-group input:focus,
  .form-group select:focus,
  .form-group textarea:focus {
    border-color: var(--color-secondary);
  }

  .form-error {
    padding: 11px;
    border-radius: var(--radius-sm);
    font-size: 12px;
  }

  .detail-item {
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
  }

  .detail-item > span:first-child {
    color: var(--color-text-secondary);
    font-size: 11px;
  }

  .detail-item strong,
  .detail-item p {
    margin: 0;
    color: var(--color-text);
    font-size: 13px;
    line-height: 1.6;
    overflow-wrap: anywhere;
  }

  @media (max-width: 1100px) {
    .summary-grid {
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }
  }

  
  @media (max-width: 700px) {
    .page-header {
      align-items: flex-start;
      flex-direction: column;
      gap: 16px;
    }

    .page-header h1 {
      font-size: 23px;
    }

    .page-header p {
      font-size: 12px;
      line-height: 1.5;
    }

    .page-header .primary-button {
      width: 100%;
    }

    /* Cards de indicadores */
    .summary-grid {
      grid-template-columns: 1fr;
      gap: 12px;
    }

    .summary-card {
      padding: 18px;
    }

    .summary-card strong {
      font-size: 25px;
    }

    /* Área de filtros */
    .list-section {
      padding: 14px;
    }

    .filters {
      align-items: stretch;
      flex-direction: column;
      gap: 10px;
    }

    .filters input,
    .filters select {
      width: 100%;
      min-width: 0;
      flex: 1 1 auto;
      box-sizing: border-box;
    }

    .clear-button {
      align-self: flex-start;
    }

    /* Tabela com rolagem horizontal */
    .table-container {
      width: 100%;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
    }

    table {
      min-width: 850px;
    }

    .table-footer {
      align-items: flex-start;
      flex-direction: column;
      gap: 14px;
    }

    .pagination {
      width: 100%;
    }

    .pagination button {
      flex: 1;
    }

    /* Formulários e detalhes */
    .tcc-form,
    .details-grid {
      grid-template-columns: 1fr;
    }

    .form-group.full,
    .detail-item.full,
    .form-error.full {
      grid-column: auto;
    }

    .feedback {
      flex-direction: column;
    }
  }

  @media (max-width: 400px) {
    .page-header h1 {
      font-size: 21px;
    }

    .summary-card {
      padding: 16px;
    }

    .list-section {
      padding: 11px;
    }

    .table-heading h2 {
      font-size: 15px;
    }
  }

</style>
