export const API = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api').replace(/\/+$/, '');

export async function listar(endpoint) {
  let response;

  try {
    response = await fetch(`${API}/${endpoint}/`);
  } catch {
    throw new Error('Não foi possível conectar à API. Tente novamente.');
  }

  if (!response.ok) {
    throw new Error(`Erro ao carregar ${endpoint.replace(/-/g, ' ')}.`);
  }

  const data = await response.json();
  return Array.isArray(data) ? data : data.results || [];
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
