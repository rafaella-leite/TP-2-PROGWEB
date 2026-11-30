
<script>
  import { onMount } from 'svelte';
  import Modal from '../components/Modal.svelte';
  import PdfUpload from '../components/PdfUpload.svelte';
  import StatusBadge from '../components/StatusBadge.svelte';
  import { getApiError, requestApi } from '../api.js';

  /** @type {import('../api.js').Usuario['papel']} */
  export let papel;

  $: alunoLogado = papel === 'aluno';
  $: administrador = papel === 'administrador';
  $: orientadorLogado = papel === 'orientador';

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
   * presidente: number | string | null;
   * primeiro_membro: number | string | null;
   * segundo_membro: number | string | null;
   * semestre_letivo_defesa: string | null;
   * data_defesa: string | null;
   * horario_defesa: string | null;
   * local_defesa: string;
   * justificativa: string;
   * status: '0' | '1' | '2' | '3';
   * tipo_display?: string;
   * idioma_display?: string;
   * arquivo?: string | null;
   * }} TCC */
  /** @typedef {{
   * titulo: string; resumo: string; palavras_chave: string; tipo: string;
   * idioma: string; aluno: string | number; orientador: string | number;
   * coorientador: string | number; presidente: string | number;
   * primeiro_membro: string | number; segundo_membro: string | number;
   * semestre_letivo_defesa: string; data_defesa: string; horario_defesa: string;
   * local_defesa: string; status: string;
   * }} FormularioTCC */
  /** @typedef {{ nome?: string }} RegistroRelacionado */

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
    '2023/1', '2023/2', '2024/1', '2024/2', '2025/1', '2025/2', '2026/1', '2026/2'
  ];

  const titulosFluxo = {
    enviar: 'Enviar para avaliação',
    aprovar: 'Avaliar envio',
    reprovar: 'Avaliar envio',
    reabrir: 'Reabrir para correção'
  };

  const resultadoFluxo = {
    enviar: 'TCC enviado ao orientador. A edição fica bloqueada até uma reabertura.',
    aprovar: 'TCC aprovado.',
    reprovar: 'TCC reprovado. Você pode reabri-lo para o aluno fazer as correções.',
    reabrir: 'TCC reaberto. O aluno já pode editar os dados da banca e da defesa.'
  };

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
  /** @type {'create' | 'edit' | 'details' | 'status' | 'fluxo' | null} */
  let modal = null;
  /** @type {TCC | null} */
  let selectedTcc = null;
  /** @type {File | null} */
  let arquivo = null;
  let novoStatus = '';
  /** @type {keyof typeof titulosFluxo} */
  let acaoFluxo = 'enviar';
  let justificativa = '';

  /** @returns {FormularioTCC} */
  function createEmptyForm() {
    return {
      titulo: '', resumo: '', palavras_chave: '', tipo: 'MONOGRAFIA', idioma: 'PT',
      aluno: '', orientador: '', coorientador: '', presidente: '',
      primeiro_membro: '', segundo_membro: '', semestre_letivo_defesa: '',
      data_defesa: '', horario_defesa: '', local_defesa: '', status: '0'
    };
  }

  /** @type {FormularioTCC} */
  let form = createEmptyForm();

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

  $: missingReferences = (administrador && alunos.length === 0) || professores.length === 0;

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
      data_defesa: tcc.data_defesa || '', horario_defesa: tcc.horario_defesa?.slice(0, 5) || '',
      local_defesa: tcc.local_defesa || '',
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

  /** @param {TCC} tcc @param {keyof typeof titulosFluxo} acao */
  function abrirFluxo(tcc, acao) {
    selectedTcc = tcc;
    acaoFluxo = acao;
    justificativa = '';
    formError = '';
    modal = 'fluxo';
  }

  function closeModal() {
    modal = null;
    selectedTcc = null;
    resetFormFeedback();
  }

  function buildPayload() {
    const { status, aluno, orientador, ...dados } = form;
    const fields = {
      ...dados,
      coorientador: dados.coorientador || null,
      presidente: dados.presidente || null,
      primeiro_membro: dados.primeiro_membro || null,
      segundo_membro: dados.segundo_membro || null,
      semestre_letivo_defesa: dados.semestre_letivo_defesa || null,
      data_defesa: dados.data_defesa || null,
      horario_defesa: dados.horario_defesa || null,
      ...(administrador ? { aluno } : {}),
      ...(administrador || modal === 'create' ? { orientador } : {}),
      ...(administrador && modal === 'create' ? { status } : {})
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
      ['orientador', 'Orientador']
    ];
    if (administrador) requiredFields.push(['aluno', 'Aluno']);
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

  /** @param {SubmitEvent} event */
  async function salvarFluxo(event) {
    event.preventDefault();
    if (!selectedTcc || saving) return;
    await persistTcc(
      selectedTcc.id, { acao: acaoFluxo, justificativa }, resultadoFluxo[acaoFluxo], true
    );
  }

  /** @param {number | null} id @param {FormData | object} payload @param {string} message */
  async function persistTcc(id, payload, message, fluxo = false) {
    saving = true;
    formError = '';
    successMessage = '';
    actionError = '';
    try {
      const multipart = payload instanceof FormData;
      const endpoint = id === null ? 'tccs/' : `tccs/${id}/${fluxo ? 'fluxo/' : ''}`;
      const response = await requestApi(endpoint, {
        method: id === null || fluxo ? 'POST' : 'PATCH',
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

  onMount(() => { void loadData(); });
</script>

<svelte:head>
  <title>TCCs | Gestão de TCCs</title>
</svelte:head>

<div class="tcc-page">
  <header class="page-header">
    <div>
      <h1>{alunoLogado ? 'Meus TCCs' : orientadorLogado ? 'TCCs sob minha orientação' : 'Gestão de TCCs'}</h1>
      <p>{alunoLogado
        ? 'Cadastre seu trabalho, preencha os dados da defesa e acompanhe a avaliação.'
        : orientadorLogado
          ? 'Avalie os envios dos seus alunos e reabra trabalhos para correção.'
          : 'Gerencie os trabalhos de conclusão de curso cadastrados.'}</p>
    </div>

    <div class="row-actions">
      <button class="secondary-button" onclick={loadData} disabled={loading}>Atualizar</button>
      {#if !orientadorLogado}
        <button class="primary-button" onclick={openCreateModal} disabled={loading || Boolean(loadError)}>
          + Novo TCC
        </button>
      {/if}
    </div>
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
                    {#if administrador || (alunoLogado && tcc.status === '0')}
                      <button class="action-button" onclick={() => openEditModal(tcc)} disabled={deletingId === tcc.id}>
                        Editar
                      </button>
                    {/if}
                    {#if alunoLogado && tcc.status === '0'}
                      <button class="action-button" onclick={() => abrirFluxo(tcc, 'enviar')}>Enviar para avaliação</button>
                    {:else if orientadorLogado && tcc.status !== '0'}
                      {#if tcc.status === '1'}
                        <button class="action-button" onclick={() => abrirFluxo(tcc, 'aprovar')}>Avaliar envio</button>
                      {/if}
                      <button class="action-button" onclick={() => abrirFluxo(tcc, 'reabrir')}>Reabrir para correção</button>
                    {:else if administrador}
                      <button class="action-button" onclick={() => openStatusModal(tcc)} disabled={deletingId === tcc.id}>
                        Alterar status
                      </button>
                      <button class="action-button delete-action" onclick={() => deleteTcc(tcc)} disabled={deletingId !== null}>
                        Excluir
                      </button>
                    {/if}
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
  title={modal === 'fluxo' ? titulosFluxo[acaoFluxo] : modal === 'details' ? 'Detalhes do TCC' : modal === 'edit' ? 'Editar TCC' : modal === 'status' ? 'Alterar status' : 'Novo TCC'}
  size={modal === 'status' || modal === 'fluxo' ? 'small' : 'large'}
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
        <span>Data da defesa</span>
        <strong>{selectedTcc.data_defesa?.split('-').reverse().join('/') || 'Não informada'}</strong>
      </div>

      <div class="detail-item">
        <span>Horário da defesa</span>
        <strong>{selectedTcc.horario_defesa?.slice(0, 5) || 'Não informado'}</strong>
      </div>

      <div class="detail-item">
        <span>Local da defesa</span>
        <strong>{selectedTcc.local_defesa || 'Não informado'}</strong>
      </div>

      <div class="detail-item">
        <span>Status</span>
        <StatusBadge status={selectedTcc.status} />
      </div>

      {#if selectedTcc.justificativa}
        <div class="detail-item full">
          <span>Orientações para correção</span>
          <p>{selectedTcc.justificativa}</p>
        </div>
      {/if}

      <div class="detail-item full">
        <span>Arquivo</span>
        {#if selectedTcc.arquivo}
          <a href={selectedTcc.arquivo}>
            Baixar PDF do TCC
          </a>
        {:else}
          <p>Sem arquivo anexado.</p>
        {/if}
      </div>
    </div>

  {:else if modal === 'fluxo' && selectedTcc}
    <form id="fluxo-form" class="status-form" onsubmit={salvarFluxo}>
      <p class="status-title">{selectedTcc.titulo}</p>
      {#if acaoFluxo === 'enviar'}
        <p>Confira os dados da banca e da defesa antes de enviar. Após o envio, seu orientador poderá liberar a edição novamente.</p>
      {:else if acaoFluxo === 'reabrir'}
        <p>O trabalho voltará para Em elaboração e o aluno poderá corrigir os dados já cadastrados.</p>
      {:else}
        <div class="form-group">
          <label for="decisao">Resultado da avaliação</label>
          <select id="decisao" bind:value={acaoFluxo} disabled={saving}>
            <option value="aprovar">Aprovar</option>
            <option value="reprovar">Reprovar</option>
          </select>
        </div>
      {/if}
      {#if acaoFluxo === 'reabrir' || acaoFluxo === 'reprovar'}
        <div class="form-group">
          <label for="justificativa">{acaoFluxo === 'reprovar' ? 'Justificativa da reprovação' : 'Orientações para correção (opcional)'}</label>
          <textarea
            id="justificativa"
            rows="3"
            maxlength="2000"
            bind:value={justificativa}
            required={acaoFluxo === 'reprovar'}
            disabled={saving}
          ></textarea>
        </div>
      {/if}
      {#if formError}
        <p class="form-error" role="alert">{formError}</p>
      {/if}
    </form>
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
          <p class="form-error full" role="alert">
            {administrador ? 'O cadastro exige pelo menos um aluno e um professor cadastrados.' : 'O cadastro exige pelo menos um professor cadastrado.'}
          </p>
        {/if}
        {#if selectedTcc?.justificativa}
          <div class="detail-item full">
            <span>Orientações para correção</span>
            <p>{selectedTcc.justificativa}</p>
          </div>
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

        {#if administrador}
          <div class="form-group">
            <label for="aluno">Aluno *</label>
            <select id="aluno" bind:value={form.aluno} required>
              <option value="">Selecione o aluno</option>
              {#each alunos as aluno}
                <option value={aluno.id}>{aluno.nome}{aluno.matricula ? ` (${aluno.matricula})` : ''}</option>
              {/each}
            </select>
          </div>
        {/if}

        <div class="form-group">
          <label for="orientador">Orientador *</label>
          <select id="orientador" bind:value={form.orientador} required disabled={alunoLogado && modal === 'edit'}>
            <option value="">Selecione o orientador</option>
            {#each professores as professor}
              <option value={professor.id}>{professor.nome}</option>
            {/each}
          </select>
        </div>

        <div class="form-group">
          <label for="coorientador">Coorientador</label>
          <select id="coorientador" bind:value={form.coorientador}>
            <option value="">Nenhum</option>
            {#each professores as professor}
              <option value={professor.id}>{professor.nome}</option>
            {/each}
          </select>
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

        {#if administrador && modal === 'create'}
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
          <label for="presidente">Presidente da banca</label>
          <select id="presidente" bind:value={form.presidente}>
            <option value="">Selecione</option>
            {#each professores as professor}
              <option value={professor.id}>{professor.nome}</option>
            {/each}
          </select>
        </div>

        <div class="form-group">
          <label for="primeiro_membro">Primeiro membro da banca</label>
          <select id="primeiro_membro" bind:value={form.primeiro_membro}>
            <option value="">Selecione</option>
            {#each professores as professor}
              <option value={professor.id}>{professor.nome}</option>
            {/each}
          </select>
        </div>

        <div class="form-group">
          <label for="segundo_membro">Segundo membro da banca</label>
          <select id="segundo_membro" bind:value={form.segundo_membro}>
            <option value="">Selecione</option>
            {#each professores as professor}
              <option value={professor.id}>{professor.nome}</option>
            {/each}
          </select>
        </div>

        <div class="form-group">
          <label for="data-defesa">Data da defesa</label>
          <input id="data-defesa" type="date" bind:value={form.data_defesa} />
        </div>

        <div class="form-group">
          <label for="horario-defesa">Horário da defesa</label>
          <input id="horario-defesa" type="time" bind:value={form.horario_defesa} />
        </div>

        <div class="form-group full">
          <label for="local-defesa">Local da defesa</label>
          <input id="local-defesa" bind:value={form.local_defesa} maxlength="255" />
        </div>

        <div class="form-group full">
          <PdfUpload
            bind:file={arquivo}
            bind:error={fileError}
            existingUrl={selectedTcc?.arquivo || ''}
            disabled={saving}
          />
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
      {#if administrador || (alunoLogado && selectedTcc.status === '0')}
        <button class="primary-button" onclick={() => selectedTcc && openEditModal(selectedTcc)}>Editar TCC</button>
      {:else if orientadorLogado && selectedTcc.status !== '0'}
        {#if selectedTcc.status === '1'}
          <button class="secondary-button" onclick={() => selectedTcc && abrirFluxo(selectedTcc, 'aprovar')}>Avaliar envio</button>
        {/if}
        <button class="primary-button" onclick={() => selectedTcc && abrirFluxo(selectedTcc, 'reabrir')}>Reabrir para correção</button>
      {/if}
    {:else if modal === 'fluxo'}
      <button type="submit" form="fluxo-form" class="primary-button" disabled={saving}>
        {saving ? 'Salvando…' : acaoFluxo === 'enviar' ? 'Confirmar envio' : acaoFluxo === 'reabrir' ? 'Reabrir TCC' : 'Salvar avaliação'}
      </button>
    {:else if modal === 'status' && selectedTcc}
      <button type="submit" form="status-form" class="primary-button" disabled={saving || novoStatus === String(selectedTcc.status)}>
        {saving ? 'Salvando...' : 'Salvar status'}
      </button>
    {:else if modal === 'create' || modal === 'edit'}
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

  .detail-item a {
    color: var(--color-primary);
    font-size: 13px;
    text-decoration: underline;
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
    }

    .summary-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .filters {
      align-items: stretch;
    }

    .filters input,
    .filters select {
      flex: 1 1 100%;
    }

    .tcc-form,
    .details-grid {
      grid-template-columns: 1fr;
    }

    .form-group.full,
    .detail-item.full,
    .form-error.full {
      grid-column: auto;
    }

    .table-footer {
      align-items: flex-start;
      flex-direction: column;
    }
  }
</style>
