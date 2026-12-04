# 🎓 Projeto de Gestão de TCCs

Sistema web para gerenciamento de Trabalhos de Conclusão de Curso (TCC), desenvolvido como trabalho prático da disciplina GAC116 - Programação Web.

O projeto consiste no desenvolvimento de uma aplicação Front-end utilizando Svelte, integrada a uma API REST desenvolvida em Django REST Framework (DRF).

A aplicação permite consultar e gerenciar informações acadêmicas, cadastrar trabalhos, acompanhar seus status, realizar upload de documentos PDF e visualizar estatísticas por meio de um dashboard.

## 👥 Equipe

Projeto desenvolvido por:

Rafaella Maciel Pereira Leite
Jhuan Carlos Sabaini Dassie
Vitor Gabriel Firmino

Disciplina: GAC116 - Programação Web
Instituição: Universidade Federal de Lavras (UFLA)

## 🛠️ Tecnologias utilizadas

Backend:

- Python
- Django
- Django REST Framework (DRF)
- SQLite

Frontend:

- Svelte
- JavaScript
- Vite
- HTML5
- CSS3

## ⚙️ Como rodar o projeto

O projeto tem duas partes que rodam ao mesmo tempo, cada uma em um terminal: o **backend** (Django, porta 8000) e o **frontend** (Svelte + Vite, porta 5173).

### Pré-requisitos

- [Python 3.12 ou superior](https://www.python.org/downloads/) (o Django 6 exige 3.12+)
- [Node.js 20.19+ ou 22.12+](https://nodejs.org/) (exigido pelo Vite 8)
- Git

### 1. Clonar o repositório

```bash
git clone https://github.com/rafaella-leite/TP-2-PROGWEB.git
cd TP-2-PROGWEB
git checkout develop
```

### 2. Backend (Django)

Na raiz do projeto, crie e ative um ambiente virtual:

```bash
# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate

# Windows (PowerShell)
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências e crie o banco de dados (SQLite, arquivo `db.sqlite3`):

```bash
pip install -r requirements.txt
python manage.py migrate
```

**(Opcional) Popular o banco com dados de exemplo.** Escolha um dos scripts:

```bash
python load.py       # apaga os dados existentes e cadastra unidades, departamentos, cursos, alunos, professores e TCCs
python populate.py   # acrescenta dados de demonstração sem apagar o que já existe
```

Inicie o servidor:

```bash
python manage.py runserver
```

- API: <http://127.0.0.1:8000/api/>
- Painel administrativo: <http://127.0.0.1:8000/admin/> (crie um usuário com `python manage.py createsuperuser`)

### 3. Frontend (Svelte + Vite)

Em **outro terminal**, a partir da raiz do projeto:

```bash
cd frontend
npm install
npm run dev
```

Acesse o endereço mostrado pelo Vite, normalmente <http://localhost:5173/>.

O frontend consome a API em `http://127.0.0.1:8000/api`, por isso o backend deve rodar nesse endereço.

### Observações

- O backend precisa estar rodando para que as páginas carreguem os dados.
- Os PDFs enviados ficam em `media/tccs/`. Eles são servidos pelo Django apenas com `DEBUG = True`, que é o padrão em desenvolvimento.
- Para gerar a versão de produção do frontend: `npm run build` (o resultado fica em `frontend/dist/`).
- Comandos úteis: `python manage.py test core` (testes do backend) e `python manage.py check` (verificação da configuração).
