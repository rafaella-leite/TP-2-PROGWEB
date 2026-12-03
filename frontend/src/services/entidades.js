export const API = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api').replace(/\/+$/, '');

async function requisitar(caminho, opcoes = {}) {
  try {
    return await fetch(`${API}/${caminho}`, opcoes);
  } catch {
    throw new Error('Não foi possível conectar à API. Tente novamente.');
  }
}

async function erroDaResposta(response, mensagemPadrao) {
  let dados = null;
  try {
    dados = await response.json();
  } catch {
    dados = null;
  }

  const mensagem = response.status === 404
    ? 'Registro não encontrado. Ele pode ter sido excluído.'
    : dados?.detail || mensagemPadrao;
  const erro = new Error(mensagem);
  if (response.status === 400 && dados && typeof dados === 'object') {
    erro.campos = Object.fromEntries(
      Object.entries(dados).map(([campo, mensagens]) => [
        campo,
        Array.isArray(mensagens) ? mensagens.join(' ') : String(mensagens)
      ])
    );
  }
  return erro;
}

export async function listar(endpoint) {
  const response = await requisitar(`${endpoint}/`);

  if (!response.ok) {
    throw new Error(`Erro ao carregar ${endpoint.replace(/-/g, ' ')}.`);
  }

  const data = await response.json();
  return Array.isArray(data) ? data : data.results || [];
}

export async function buscar(endpoint, id) {
  const response = await requisitar(`${endpoint}/${id}/`);
  if (!response.ok) {
    throw await erroDaResposta(response, 'Não foi possível carregar o registro.');
  }
  return response.json();
}

export async function salvar(endpoint, dados, id = null) {
  const response = await requisitar(id == null ? `${endpoint}/` : `${endpoint}/${id}/`, {
    method: id == null ? 'POST' : 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dados)
  });
  if (!response.ok) {
    throw await erroDaResposta(response, 'Não foi possível salvar. Revise os campos destacados.');
  }
  return response.json();
}

export async function excluir(endpoint, id) {
  const response = await requisitar(`${endpoint}/${id}/`, { method: 'DELETE' });
  if (!response.ok) {
    throw await erroDaResposta(response, 'Não foi possível excluir o registro.');
  }
}

export function porId(lista) {
  return new Map(lista.map((item) => [item.id, item]));
}

export function contarPor(lista, campo) {
  const contagem = new Map();
  for (const item of lista) {
    const id = item[campo];
    if (id == null) continue;
    contagem.set(id, (contagem.get(id) || 0) + 1);
  }
  return contagem;
}

// Normaliza texto para busca: minúsculas e sem acentos.
export function normalizar(valor) {
  return String(valor ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .trim();
}
