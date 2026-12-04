export function formularioDoRegistro(campos, registro) {
  return Object.fromEntries(
    campos.map((campo) => [campo.name, registro?.[campo.name] == null ? '' : String(registro[campo.name])])
  );
}

export function detalhesPadrao(campos, registro) {
  return campos.map((campo) => {
    const valor = registro[campo.name];
    const opcao = campo.options?.find((o) => String(o.value) === String(valor));
    return { label: campo.label, value: opcao ? opcao.label : valor };
  });
}

export function mensagemDeErro(error, padrao) {
  return error instanceof Error ? error.message : padrao;
}

export function errosDoFormulario(error) {
  const campos = error?.campos || {};
  const gerais = campos.non_field_errors || campos.detail;
  return {
    campos,
    geral: gerais || mensagemDeErro(error, 'Não foi possível salvar.')
  };
}
