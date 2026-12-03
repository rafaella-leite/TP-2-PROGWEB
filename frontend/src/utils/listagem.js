import { normalizar } from '../services/entidades.js';

export function opcoesDeFiltro(linhas, campo) {
  if (!campo) return [];
  return [...new Set(linhas.map((linha) => linha[campo]).filter(Boolean))].sort((a, b) =>
    String(a).localeCompare(String(b), 'pt-BR')
  );
}

export function filtrarLinhas(linhas, { busca, camposBusca, campoFiltro, filtro }) {
  const termo = normalizar(busca);
  return linhas.filter((linha) => {
    const casaBusca = !termo || camposBusca.some((campo) => normalizar(linha[campo]).includes(termo));
    const casaFiltro = !filtro || linha[campoFiltro] === filtro;
    return casaBusca && casaFiltro;
  });
}

export function totalDePaginas(quantidade, tamanhoPagina) {
  return Math.max(1, Math.ceil(quantidade / tamanhoPagina));
}

export function paginar(linhas, pagina, tamanhoPagina) {
  return linhas.slice((pagina - 1) * tamanhoPagina, pagina * tamanhoPagina);
}
