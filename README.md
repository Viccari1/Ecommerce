# Projeto Loja (Ecommerce)

Projeto de E-commerce / Marketplace multi-lojas desenvolvido com Python e Django.

## Tecnologias Utilizadas
- Python & Django 5.1
- Django Role Permissions & Django Ninja
- Bootstrap 4.5
- SQLite

## Instalação

1. Clone o repositório:
   ```bash
   git clone https://github.com/Viccari1/Ecommerce.git
   cd Ecommerce
   ```

2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux / macOS
   source venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure as variáveis de ambiente:
   - Copie `.env.example` para `.env`
   - Gere uma chave com `python manage.py gerar_chave` e preencha `SECRET_KEY` no `.env`

5. Execute as migrações e inicie o servidor:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Uso
Acesse `http://127.0.0.1:8000/` no navegador.

## Contato
- Email: viccariandrey@gmail.com
- GitHub: [github.com/Viccari1](https://github.com/Viccari1)
