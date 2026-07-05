# SAP PO Automation / Automatización de Órdenes de Compra SAP

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![SAP MM](https://img.shields.io/badge/SAP-MM%20Module-orange.svg)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **EN:** Automated Purchase Requisition → Purchase Order processor simulating an SAP MM (Materials Management) backend with business rules, approval workflows, and configurable thresholds.
>
> **ES:** Procesador automatizado de Solicitud de Compra → Orden de Compra que simula un backend SAP MM (Gestión de Materiales) con reglas de negocio, flujos de aprobación y umbrales configurables.

---

## Model / Modelo del Proyecto

**EN:** This project was built using the **AI-assisted development model** (Claude + GitHub Copilot) integrated with manual software engineering. The architecture follows a **simulated SAP backend pattern** — it does not connect to a real SAP system but faithfully reproduces SAP MM module structures (tables EBAN, EKKO) and processes (PR-to-PO conversion, approval workflows). This approach allows anyone to run, test, and understand SAP automation without needing an SAP license or instance.

**ES:** Este proyecto fue construido usando el modelo de **desarrollo asistido por IA** (Claude + GitHub Copilot) integrado con ingeniería de software manual. La arquitectura sigue un **patrón de backend SAP simulado** — no se conecta a un SAP real pero reproduce fielmente las estructuras del módulo SAP MM (tablas EBAN, EKKO) y procesos (conversión PR a PO, flujos de aprobación). Este enfoque permite que cualquier persona ejecute, pruebe y entienda automatización SAP sin necesidad de licencia o instancia SAP.

---

## Architecture / Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                     SAP Automation Engine (Python)              │
│                                                                 │
│  ┌─────────────────┐   ┌──────────────┐   ┌─────────────────┐  │
│  │  SAP Client      │   │  Rules       │   │  Approval       │  │
│  │  (Simulated RFC) │──▶│  Engine      │──▶│  Workflow       │  │
│  │                  │   │  (Business   │   │  (Multi-level)  │  │
│  └────────┬─────────┘   │   Logic)     │   └────────┬────────┘  │
│           │             └──────────────┘            │           │
└───────────┼─────────────────────────────────────────┼───────────┘
            │                                         │
            ▼                                         ▼
┌──────────────────────┐                  ┌──────────────────────┐
│  SAP Mock Backend     │                  │  Execution Log       │
│  (FastAPI + SQLite)   │                  │  (Console / File)    │
│                       │                  │                      │
│  ┌─────────────────┐  │                  │  - PR → PO created   │
│  │ EBAN (Reqs)     │  │                  │  - Auto-approved     │
│  │ EKKO (Orders)   │  │                  │  - Pending approval  │
│  │ Approval Log    │  │                  │  - Errors/validations│
│  └─────────────────┘  │                  └──────────────────────┘
└──────────────────────┘
```

### Process Flow / Flujo del Proceso

```
1. Read open requisitions from SAP (table EBAN)
   └── GET /requisitions?status=open

2. Validate each requisition (business rules)
   └── Check material, quantity, completeness

3. Calculate price based on material catalog
   └── MAT-001 → $1,500/unit  |  MAT-006 → $75,000/unit

4. Create Purchase Order in SAP (table EKKO)
   └── POST /orders

5. Determine approval flow based on total amount:
   └── $0 – $5,000     → Auto-approve (system)
   └── $5,001 – $50K   → Manager → Director
   └── $50K+           → Manager → Director → VP → Finance
```

---

## Features / Características

**EN:**
- Simulates SAP MM module (EBAN, EKKO, approval tables)
- Reads open purchase requisitions automatically
- Validates data against SAP business rules
- Calculates prices from material catalog
- Creates purchase orders with intelligent defaults
- Multi-level approval workflow (auto, manager, director, VP, finance)
- Auto-approves low-value POs under configurable threshold
- Docker Compose for one-command setup
- Watch mode for continuous processing
- Full execution audit log

**ES:**
- Simula el módulo SAP MM (tablas EBAN, EKKO, aprobaciones)
- Lee solicitudes de compra abiertas automáticamente
- Valida datos contra reglas de negocio SAP
- Calcula precios desde catálogo de materiales
- Crea órdenes de compra con valores predeterminados inteligentes
- Flujo de aprobación multinivel (auto, gerente, director, VP, finanzas)
- Auto-aprueba POs de bajo monto bajo umbral configurable
- Docker Compose para configuración en un solo comando
- Modo continuo para procesamiento periódico
- Registro de auditoría completo

---

## Quick Start / Inicio Rápido

### Prerequisites / Requisitos

- Python 3.12+
- Docker & Docker Compose (optional)

### 1. Clone / Clonar

```bash
git clone https://github.com/jse-avl/sap-po-automation.git
cd sap-po-automation
```

### 2. Environment Variables / Variables de Entorno

```bash
cp .env.example .env
```

### 3. Run with Docker / Ejecutar con Docker

```bash
docker-compose up --build
```

This starts both the SAP mock backend (port 8000) and the automation engine.

### 4. Run Locally / Ejecutar Localmente

**Terminal 1 — Start SAP mock backend:**

```bash
cd sap_mock
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Terminal 2 — Seed sample data:**

```bash
python scripts/seed_sap_data.py
```

**Terminal 3 — Run automation:**

```bash
# One-shot
python scripts/run.py once

# Continuous (every 2 min)
python scripts/run.py watch
```

### 5. Run Tests / Ejecutar Pruebas

```bash
pip install -r requirements.txt
pytest tests/ -v
```

### Expected Output / Salida Esperada

```
2026-07-05 15:00:00 [INFO] === SAP PO Automation Run ===
2026-07-05 15:00:00 [INFO] Found 6 open requisitions
2026-07-05 15:00:00 [INFO] Processing requisition 10000001: Laptop Dell Latitude 5540
2026-07-05 15:00:00 [INFO]   Material: MAT-001 | Qty: 5 | Total: $7500.0
2026-07-05 15:00:00 [INFO]   PO PO-10000001 created
2026-07-05 15:00:00 [INFO]   PO PO-10000001 sent to approval: ['manager', 'director']
...
```

---

## SAP Tables (Simulated) / Tablas SAP (Simuladas)

| SAP Table | Purpose | Project Equivalent |
|-----------|---------|-------------------|
| **EBAN** | Purchase Requisition | `purchase_requisitions` table |
| **EKKO** | Purchase Order Header | `purchase_orders` table |
| **CDHDR/CDPOS** | Change Documents | `approval_log` table |

---

## Approval Rules / Reglas de Aprobación

| Amount Range | Flow |
|-------------|------|
| $0 – $5,000 | Auto-approve |
| $5,001 – $50,000 | Manager → Director |
| $50,001+ | Manager → Director → VP → Finance |

Configurable via `automation/config.py`.

---

## API Endpoints (SAP Mock Backend)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | SAP system check + version |
| `GET` | `/requisitions` | List purchase requisitions |
| `GET` | `/requisitions/{banfn}` | Get single requisition |
| `PATCH` | `/requisitions/{banfn}/status` | Close requisition |
| `GET` | `/orders` | List purchase orders |
| `GET` | `/orders/{ebeln}` | Get single PO |
| `GET` | `/orders/by-requisition/{banfn}` | Find PO by requisition |
| `POST` | `/orders` | Create purchase order |
| `POST` | `/orders/{ebeln}/approve` | Approve/reject PO |
| `GET` | `/approval-log` | View approval history |

---

## Project Structure / Estructura

```
sap-po-automation/
├── sap_mock/              # Simulated SAP MM backend
│   ├── main.py            # FastAPI app with SAP endpoints
│   ├── models.py          # EBAN, EKKO, ApprovalLog models
│   ├── Dockerfile
│   └── requirements.txt
├── automation/             # Core automation engine
│   ├── engine.py          # Main orchestrator
│   ├── config.py          # Configuration and thresholds
│   ├── rules.py           # Business rules + approval logic
│   └── sap_client.py      # SAP RFC client simulation
├── scripts/
│   ├── run.py             # CLI entry point
│   └── seed_sap_data.py   # Seed sample requisitions
├── tests/
│   ├── test_rules.py      # Business rules tests
│   └── test_engine.py     # Engine tests
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Extending / Extensión

**EN:** Replace `sap_mock/` with a real SAP connection using `pyrfc` or `sap-rfc` libraries to connect to an actual SAP S/4HANA or ECC system. The `SAPClient` class in `automation/sap_client.py` is the only component that needs modification — the rules engine and approval workflow remain unchanged.

**ES:** Reemplaza `sap_mock/` con una conexión SAP real usando librerías `pyrfc` o `sap-rfc` para conectar a un SAP S/4HANA o ECC real. La clase `SAPClient` en `automation/sap_client.py` es el único componente que necesita modificación — el motor de reglas y el flujo de aprobación permanecen igual.

---

## License / Licencia

MIT
