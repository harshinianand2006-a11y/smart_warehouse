# Smart Warehouse & Inventory Expiry Tracker

A Flask/MySQL mini-project focused on relational database functionality. It uses the existing `smart_warehouse` database without resetting or recreating tables.

## Structure

```text
Smart_Warehouse/
├── backend/
│   ├── app.py, db.py, config.py, requirements.txt, .env.example
│   ├── routes/, services/, utils/
├── frontend/
│   ├── index.html, products.html, inventory.html, orders.html, suppliers.html, wastage.html
│   ├── css/style.css, js/app.js, js/dashboard.js, js/pages.js
└── database/
    ├── README.md, verification_queries.sql
```

## Install

```powershell
cd Smart_Warehouse/backend
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set real credentials in `.env` only. Never commit `.env`.

## Run

```powershell
cd Smart_Warehouse/backend
py app.py
```

Backend: `http://127.0.0.1:5000`

In another terminal:

```powershell
cd Smart_Warehouse/frontend
py -m http.server 8080
```

Frontend: `http://127.0.0.1:8080`

## API

`/api/health`, `/api/dashboard`, `/api/products`, `/api/suppliers`, `/api/batches`, `/api/expiry-alerts`, `/api/orders`, `/api/dispatches`, `/api/wastage`, `/api/analytics/supplier-performance`, `POST /api/orders`, `POST /api/dispatch`, `POST /api/defects`, `POST /api/expiry/process`.
