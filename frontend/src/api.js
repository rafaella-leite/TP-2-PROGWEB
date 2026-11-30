let csrfToken = '';

/** @param {string} path @param {RequestInit} [options] */
export async function requestApi(path, options = {}) {
  const headers = new Headers(options.headers);
  if (csrfToken && options.method && !['GET', 'HEAD', 'OPTIONS'].includes(options.method)) {
    headers.set('X-CSRFToken', csrfToken);
  }
  try {
    return await fetch(`/api/${path}`, { ...options, headers });
  } catch {
    throw new Error('Não foi possível conectar à API. Tente novamente.');
  }
}

/** @param {Response} response @param {string} fallback */
export async function getApiError(response, fallback) {
  const data = await response.json().catch(() => null);
  if (!data || typeof data !== 'object') return fallback;
  const messages = Object.values(data).flat().filter((message) => typeof message === 'string');
  return messages.join(' ') || fallback;
}

/** @typedef {{ papel: 'administrador' | 'aluno' | 'orientador', nome: string }} Usuario */

/** @param {string} [acao] @param {object} [dados] @returns {Promise<Usuario | null>} */
export async function sessao(acao = 'sessao', dados) {
  const response = await requestApi(`auth/${acao}/`, acao === 'sessao' ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dados || {})
  });
  if (!response.ok) throw new Error(await getApiError(response, 'Não foi possível acessar a sessão.'));
  const data = await response.json();
  csrfToken = data.csrf_token;
  return data.usuario;
}
