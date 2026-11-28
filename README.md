# ShopEase – E-Commerce Capstone Starter

## Run on Windows
1. Install Python 3.10+ and open this folder in VS Code.
2. In the terminal run:

```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

3. Visit http://13.203.155.33:5000/

## Project files
- `index.html`: frontend structure
- `static/style.css`: design and responsive layout
- `static/script.js`: product rendering, cart and checkout
- `app.py`: Flask backend and API
- `shopease.db`: SQLite database, created automatically

## API
- `GET /api/products` – product catalogue
- `POST /api/orders` – validates and saves a demo order
- `GET /api/health` – health check

## Notes
Checkout is a demo only; no payment is collected. Product data is currently in Python code. SQLite is fine for a local prototype, but a multi-instance AWS deployment should use a shared database such as Amazon RDS. For public deployment, disable Flask debug mode and add HTTPS, CSRF protection, secrets management and production-grade validation.
