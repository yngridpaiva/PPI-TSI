# Backend — Central da Estampa

API RESTful responsável pelo gerenciamento de produtos, categorias, clientes, portfólio e solicitações de orçamento do projeto **Central da Estampa** (PI1 — Grupo 8).

## 🛠️ Tecnologias Utilizadas
* **Python 3** & **Django 6.1**
* **Django REST Framework (DRF)** & **Token Authentication**
* **drf-spectacular** (documentação interativa com Swagger UI e Redoc)
* **Django CORS Headers** (integração com o front-end)
* **PostgreSQL** (`psycopg` + `dj-database-url`) / **SQLite** (desenvolvimento local)
* **Gunicorn** & **WhiteNoise** (servidor WSGI e arquivos estáticos em produção no **Render**)

---

## 🚀 Como rodar o projeto localmente

### 1. Acesse a pasta do backend
```bash
cd backend_raiz
```

### 2. Crie e ative o ambiente virtual
**No Windows (PowerShell):**
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**No Linux/macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente (opcional localmente)
Em produção (Render), o sistema utiliza `DATABASE_URL` para conectar ao PostgreSQL. Localmente, caso não haja um arquivo `.env` configurado, o Django utilizará o banco SQLite padrão (verifique `settings.py` para detalhes de `SECRET_KEY` e `DEBUG`).

### 5. Aplique as migrações e crie um superusuário
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Inicie o servidor de desenvolvimento
```bash
python manage.py runserver
```
O servidor estará disponível em: ``${import.meta.env.VITE_API_URL}/produtos/`
`

---

## 📖 Documentação Interativa e Administração
Com o servidor rodando, você pode testar e explorar todos os endpoints diretamente pelo navegador:

* **Painel Administrativo:** ``${import.meta.env.VITE_API_URL}/produtos/`
admin/`
* **Swagger UI (Testes interativos):** ``${import.meta.env.VITE_API_URL}/produtos/`
api/docs/`
* **Redoc (Documentação visual):** ``${import.meta.env.VITE_API_URL}/produtos/`
api/redoc/`
* **Esquema OpenAPI (JSON/YAML):** ``${import.meta.env.VITE_API_URL}/produtos/`
api/schema/`

---

## 🔗 Endpoints da API

### Autenticação
* `POST /api/auth/token/` — Gera o token de autenticação a partir de `username` e `password`.

### Recursos (`/api/`)
* `/api/itens/` — Gerenciamento de itens
* `/api/categorias/` — Categorias de produtos
* `/api/produtos/` — Catálogo de produtos
* `/api/produto-imagens/` — Galeria de imagens vinculadas aos produtos
* `/api/clientes/` — Cadastro e consulta de clientes
* `/api/solicitacoes-orcamento/` — Pedidos e solicitações de orçamento
* `/api/itens-orcamento/` — Itens detalhados dentro de cada orçamento
* `/api/portfolio/` — Trabalhos e estampas exibidos no portfólio
