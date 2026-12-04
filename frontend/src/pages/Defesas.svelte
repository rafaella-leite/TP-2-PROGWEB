<script>
  import { onMount } from 'svelte';
  import Modal from '../components/Modal.svelte';
  import { listar, salvar, excluir, porId } from '../services/entidades.js';

  let tccs = [];
  let professores = new Map();
  let defesas = [];
  let avaliacoes = [];
  let loading = true;
  let saving = false;
  let error = '';
  let feedback = '';
  let modal = null;
  let selected = null;
  let busca = '';
  let defesaForm = { tcc: '', data: '', horario: '', local: '', observacoes: '' };
  let avaliacaoForm = { defesa: '', professor: '', nota: '', parecer: '' };

  $: tccPorId = porId(tccs);
  $: defesaPorTcc = new Map(defesas.map((defesa) => [Number(defesa.tcc), defesa]));
  $: defesaPorId = porId(defesas);
  $: avaliacoesPorDefesa = new Map(defesas.map((defesa) => [
    defesa.id, avaliacoes.filter((avaliacao) => Number(avaliacao.defesa) === defesa.id)
  ]));
  $: disponiveis = tccs.filter((tcc) => !defesaPorTcc.has(tcc.id));
  $: filtradas = defesas.filter((defesa) => {
    const tcc = tccPorId.get(Number(defesa.tcc));
    return `${tcc?.titulo || ''} ${defesa.local} ${defesa.data} ${defesa.horario}`
      .toLocaleLowerCase('pt-BR').includes(busca.trim().toLocaleLowerCase('pt-BR'));
  }).sort((a, b) => `${a.data} ${a.horario}`.localeCompare(`${b.data} ${b.horario}`));

  async function carregar() {
    loading = true;
    error = '';
    try {
      const [listaTccs, listaProfessores, listaDefesas, listaAvaliacoes] = await Promise.all([
        listar('tccs'), listar('professores'), listar('defesas'), listar('avaliacoes')
      ]);
      tccs = listaTccs;
      professores = porId(listaProfessores);
      defesas = listaDefesas;
      avaliacoes = listaAvaliacoes;
    } catch (e) {
      error = e instanceof Error ? e.message : 'Não foi possível carregar as defesas.';
    } finally {
      loading = false;
    }
  }

  function banca(tcc) {
    if (!tcc) return [];
    return [...new Set([tcc.presidente, tcc.primeiro_membro, tcc.segundo_membro].map(Number))]
      .map((id) => ({ id, nome: professores.get(id)?.nome || `Professor ${id}` }));
  }

  function media(defesa) {
    const notas = (avaliacoesPorDefesa.get(defesa.id) || []).map((item) => Number(item.nota));
    return notas.length ? (notas.reduce((total, nota) => total + nota, 0) / notas.length).toFixed(2) : '—';
  }

  function dataFormatada(data) {
    if (!data) return '—';
    const [ano, mes, dia] = data.split('-');
    return `${dia}/${mes}/${ano}`;
  }

  function abrirDefesa(defesa = null) {
    selected = defesa;
    error = '';
    defesaForm = defesa
      ? { tcc: defesa.tcc, data: defesa.data, horario: defesa.horario.slice(0, 5), local: defesa.local, observacoes: defesa.observacoes || '' }
      : { tcc: '', data: '', horario: '', local: '', observacoes: '' };
    modal = 'defesa';
  }

  function abrirAvaliacao(defesa, avaliacao = null) {
    selected = avaliacao;
    error = '';
    const membros = banca(tccPorId.get(Number(defesa.tcc)));
    avaliacaoForm = {
      defesa: defesa.id,
      professor: avaliacao?.professor ?? membros.find((membro) => !avaliacoes.some(
        (item) => Number(item.defesa) === defesa.id && Number(item.professor) === membro.id
      ))?.id ?? '',
      nota: avaliacao?.nota ?? '',
      parecer: avaliacao?.parecer || ''
    };
    modal = 'avaliacao';
  }

  function fechar() { if (!saving) { modal = null; selected = null; error = ''; } }

  async function gravarDefesa(event) {
    event.preventDefault();
    if (saving) return;
    saving = true;
    error = '';
    try {
      await salvar('defesas', defesaForm, selected?.id ?? null);
      feedback = selected ? 'Defesa atualizada.' : 'Defesa agendada.';
      modal = null;
      await carregar();
    } catch (e) {
      error = e instanceof Error ? e.message : 'Não foi possível salvar a defesa.';
    } finally { saving = false; }
  }

  async function gravarAvaliacao(event) {
    event.preventDefault();
    if (saving) return;
    saving = true;
    error = '';
    try {
      await salvar('avaliacoes', avaliacaoForm, selected?.id ?? null);
      feedback = selected ? 'Avaliação atualizada.' : 'Avaliação registrada.';
      modal = null;
      await carregar();
    } catch (e) {
      error = e instanceof Error ? e.message : 'Não foi possível salvar a avaliação.';
    } finally { saving = false; }
  }

  async function remover(endpoint, item, descricao) {
    if (!confirm(`Excluir ${descricao}?${endpoint === 'defesas' ? ' As avaliações desta defesa também serão excluídas.' : ''}`)) return;
    error = '';
    try {
      await excluir(endpoint, item.id);
      feedback = `${descricao} excluída.`;
      await carregar();
    } catch (e) {
      error = e instanceof Error ? e.message : 'Não foi possível excluir o registro.';
    }
  }

  onMount(carregar);
</script>

<svelte:head><title>Defesas e avaliações | Gestão de TCCs</title></svelte:head>

<div class="defesas">
  <header>
    <div><h1>Defesas e avaliações</h1><p>Agende a defesa e registre a nota e o parecer de cada membro da banca.</p></div>
    <button class="primary" onclick={() => abrirDefesa()} disabled={loading || !disponiveis.length}>+ Agendar defesa</button>
  </header>

  {#if feedback}<p class="notice success" role="status">{feedback}</p>{/if}
  {#if error && modal === null}<p class="notice failure" role="alert">{error} <button onclick={carregar}>Atualizar</button></p>{/if}

  <div class="toolbar">
    <input type="search" aria-label="Buscar defesas" placeholder="Buscar por TCC, local ou data..." bind:value={busca} />
    <button onclick={carregar} disabled={loading}>Atualizar dados</button>
  </div>

  {#if loading}
    <p>Carregando defesas...</p>
  {:else if !filtradas.length}
    <p class="empty">Nenhuma defesa encontrada.</p>
  {:else}
    <div class="cards">
      {#each filtradas as defesa (defesa.id)}
        {@const tcc = tccPorId.get(Number(defesa.tcc))}
        {@const membros = banca(tcc)}
        {@const notas = avaliacoesPorDefesa.get(defesa.id) || []}
        <article>
          <div class="card-head">
            <div><h2>{tcc?.titulo || 'TCC não encontrado'}</h2><p>{dataFormatada(defesa.data)} às {defesa.horario.slice(0, 5)} · {defesa.local}</p></div>
            <div class="actions">
              <button onclick={() => abrirDefesa(defesa)}>Editar defesa</button>
              <button class="danger" onclick={() => remover('defesas', defesa, 'defesa')}>Excluir defesa</button>
            </div>
          </div>
          {#if defesa.observacoes}<p class="observacoes">{defesa.observacoes}</p>{/if}
          <div class="result">Avaliações: {notas.length}/{membros.length} · Média das notas registradas: <strong>{media(defesa)}</strong></div>
          <div class="avaliacoes">
            {#each membros as membro (membro.id)}
              {@const avaliacao = notas.find((item) => Number(item.professor) === membro.id)}
              <div class="membro">
                <div><strong>{membro.nome}</strong><small>{avaliacao ? `Nota: ${avaliacao.nota}` : 'Aguardando avaliação'}</small>
                  {#if avaliacao?.parecer}<p>{avaliacao.parecer}</p>{/if}
                </div>
                <div class="actions">
                  <button onclick={() => abrirAvaliacao(defesa, avaliacao)}>{avaliacao ? 'Editar avaliação' : 'Avaliar'}</button>
                  {#if avaliacao}<button class="danger" onclick={() => remover('avaliacoes', avaliacao, 'avaliação')}>Excluir</button>{/if}
                </div>
              </div>
            {/each}
          </div>
        </article>
      {/each}
    </div>
  {/if}
</div>

<Modal open={modal !== null} title={modal === 'defesa' ? (selected ? 'Editar defesa' : 'Agendar defesa') : (selected ? 'Editar avaliação' : 'Registrar avaliação')} size="medium" closeDisabled={saving} on:close={fechar}>
  {#if modal === 'defesa'}
    <form id="defesa-form" class="form" onsubmit={gravarDefesa}>
      <label>TCC *
        <select bind:value={defesaForm.tcc} required disabled={saving || Boolean(selected)}>
          <option value="" disabled>Selecione um TCC</option>
          {#each selected ? [tccPorId.get(Number(selected.tcc))].filter(Boolean) : disponiveis as tcc}
            <option value={tcc.id}>{tcc.titulo}</option>
          {/each}
        </select>
      </label>
      <div class="form-row">
        <label>Data * <input type="date" required bind:value={defesaForm.data} disabled={saving} /></label>
        <label>Horário * <input type="time" required bind:value={defesaForm.horario} disabled={saving} /></label>
      </div>
      <label>Local * <input required maxlength="255" bind:value={defesaForm.local} disabled={saving} placeholder="Sala ou endereço da reunião" /></label>
      <label>Observações <textarea rows="3" bind:value={defesaForm.observacoes} disabled={saving}></textarea></label>
      {#if error}<p class="notice failure" role="alert">{error}</p>{/if}
    </form>
  {:else if modal === 'avaliacao'}
    <form id="avaliacao-form" class="form" onsubmit={gravarAvaliacao}>
      <label>Membro da banca *
        <select bind:value={avaliacaoForm.professor} required disabled={saving || Boolean(selected)}>
          {#each banca(tccPorId.get(Number(defesaPorId.get(Number(avaliacaoForm.defesa))?.tcc))) as membro}
            <option value={membro.id}>{membro.nome}</option>
          {/each}
        </select>
      </label>
      <label>Nota (0 a 10) * <input type="number" min="0" max="10" step="0.01" required bind:value={avaliacaoForm.nota} disabled={saving} /></label>
      <label>Parecer <textarea rows="4" bind:value={avaliacaoForm.parecer} disabled={saving} placeholder="Comentários sobre o trabalho e a defesa"></textarea></label>
      {#if error}<p class="notice failure" role="alert">{error}</p>{/if}
    </form>
  {/if}
  <svelte:fragment slot="footer">
    <button onclick={fechar} disabled={saving}>Cancelar</button>
    <button class="primary" type="submit" form={modal === 'defesa' ? 'defesa-form' : 'avaliacao-form'} disabled={saving}>
      {saving ? 'Salvando...' : 'Salvar'}
    </button>
  </svelte:fragment>
</Modal>

<style>
  .defesas { display: grid; gap: 20px; }
  header, .card-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; }
  h1 { font: 700 25px Manrope, sans-serif; margin: 0 0 6px; }
  h2 { font-size: 17px; margin: 0 0 5px; }
  p { margin: 0; color: var(--color-text-secondary); font-size: 13px; }
  button { background: white; border: 1px solid var(--color-border); border-radius: 8px; padding: 9px 12px; cursor: pointer; color: var(--color-primary); font: inherit; font-size: 12px; }
  button:disabled { opacity: .5; cursor: not-allowed; }
  .primary { background: var(--color-primary); color: white; }
  .danger { color: #9a4141; }
  .toolbar { display: flex; gap: 10px; }
  .toolbar input { flex: 1; }
  input, select, textarea { border: 1px solid var(--color-border); border-radius: 8px; padding: 10px; font: inherit; min-width: 0; box-sizing: border-box; }
  .cards { display: grid; gap: 16px; }
  article, .empty { padding: 22px; background: white; border: 1px solid var(--color-border); border-radius: var(--radius-lg); }
  .actions { display: flex; flex-wrap: wrap; gap: 7px; }
  .observacoes { margin: 12px 0; }
  .result { margin: 15px 0; font-size: 13px; color: var(--color-primary); font-weight: 600; }
  .avaliacoes { border-top: 1px solid var(--color-border); }
  .membro { display: flex; justify-content: space-between; gap: 12px; align-items: center; padding: 12px 0; border-bottom: 1px solid var(--color-border); font-size: 13px; }
  .membro small { display: block; color: var(--color-text-secondary); padding-top: 5px; }
  .membro p { margin-top: 6px; white-space: pre-wrap; }
  .form { display: grid; gap: 15px; }
  .form label { display: grid; gap: 6px; font-size: 13px; font-weight: 600; }
  .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .notice { padding: 10px 12px; border-radius: 8px; }
  .failure { color: #9a4141; background: #fff0f0; }
  .success { color: var(--color-primary); background: var(--color-mint); }
  @media (max-width: 700px) { header, .card-head, .membro { flex-direction: column; } .form-row { grid-template-columns: 1fr; } }
</style>
