🎓 Projeto de Gestão de TCCs

Sistema web para gerenciamento de Trabalhos de Conclusão de Curso (TCC), desenvolvido como trabalho prático da disciplina GAC116 - Programação Web.

O projeto consiste no desenvolvimento de uma aplicação Front-end utilizando Svelte, integrada a uma API REST desenvolvida em Django REST Framework (DRF).

A aplicação permite consultar e gerenciar informações acadêmicas, cadastrar trabalhos, acompanhar seus status, realizar upload de documentos PDF e visualizar estatísticas por meio de um dashboard.

👥 Equipe

Projeto desenvolvido por:

Rafaella Maciel Pereira Leite
Juan
Vitor

Disciplina: GAC116 - Programação Web
Instituição: Universidade Federal de Lavras (UFLA)

🛠️ Tecnologias utilizadas

Backend:
Python
Django
Django REST Framework (DRF)
SQLite

Frontend:
Svelte
JavaScript
Vite
HTML5
CSS3

## Executar o projeto

Na raiz do projeto:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Em outro terminal, no diretório `frontend`:

```powershell
npm install
npm run dev
```

Abra o endereço mostrado pelo Vite. Em desenvolvimento, o Vite encaminha `/api/` ao Django na porta 8000. Ao publicar o frontend, sirva `/api/` pelo mesmo domínio para que o navegador envie a sessão.

## Contas de teste

Após a migração, rode na raiz do projeto para criar as contas e os dados de demonstração no banco local:

```powershell
python manage.py criar_dados_teste --com-admin
```

| Perfil | Usuário ou matrícula | Senha |
| --- | --- | --- |
| Aluno | `aluno.teste` | `AlunoDemo#2026` |
| Orientador | `orientador.teste` | `OrientadorDemo#2026` |
| Administrador | `admin.teste` | `AdministradorDemo#2026` |

As três contas entram pela tela inicial. O administrador também pode acessar o painel do Django em `http://127.0.0.1:8000/admin/`.

O aluno e o orientador compartilham o **TCC de demonstração**, criado com o status **Enviado**. Entre como orientador e clique em **Reabrir para correção**. Depois, entre como aluno, edite os dados da banca ou da defesa e envie o trabalho novamente para avaliação. Rodar o comando outra vez preserva o andamento do TCC.

## Contas e fluxo da banca

- **Aluno** — na tela inicial, use **Cadastrar como aluno** e entre com matrícula e senha. A lista de cursos usa os registros do Django. Para um aluno já cadastrado na base, crie uma conta no painel administrativo e vincule-a ao registro de **Aluno** pelo campo **Usuário**.
- **Orientador** — com `python manage.py createsuperuser`, crie a conta de administração caso ainda precise de uma. Em `http://127.0.0.1:8000/admin/`, crie um usuário comum com senha e vincule-o ao registro de **Professor** pelo campo **Usuário**. O professor entra pela mesma tela inicial usando seu nome de usuário.
- **Envio** — o aluno cria o TCC, seleciona o orientador e pode salvar o rascunho. Para enviar à avaliação, precisa informar três professores distintos para a banca, data, horário e local da defesa.
- **Avaliação e correção** — o orientador vê os TCCs atribuídos a ele, pode aprovar ou reprovar com justificativa e pode usar **Reabrir para correção** em um trabalho enviado ou avaliado. O aluno recebe o trabalho em elaboração com os dados já cadastrados e pode corrigir e enviar novamente.
