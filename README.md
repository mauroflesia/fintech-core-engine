# Fintech Core Engine & Real-Time Fraud Detection

![CI](https://github.com/mauroflesia/fintech-core-engine/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Type Checked](https://img.shields.io/badge/Mypy-Strict_100%25-blue)
![Code Style](https://img.shields.io/badge/Linter-Ruff-261230?logo=ruff&logoColor=D7FF64)
![Tests](https://img.shields.io/badge/Tests-Pytest-0A9EDC?logo=pytest&logoColor=white)

Motor modular de procesamiento de transacciones financieras, cálculo de comisiones/impuestos y detección de fraude en tiempo real, desarrollado en Python bajo principios de **Clean Code**, **Arquitectura Desacoplada**, **Tipado Estático Estricto** y **Testing Automatizado**.

---

## Características Principales de Ingeniería

* **Precisión Financiera Exacta (`Decimal`):** Prohibición estricta de `float` en tiempo de compilación y ejecución (*Fail-Fast*). Todos los saldos, transferencias, comisiones e impuestos operan con `Decimal` y redondeo comercial al centavo (`ROUND_HALF_UP`).
* **POO con Encapsulamiento Defensivo:** Protección de invariantes de negocio en `Account` mediante propiedades de solo lectura (`@property`), historiales expuestos como tuplas inmutables y validaciones tempranas contra cuentas bloqueadas o fondos insuficientes.
* **Ledger Contable Inmutable:** Comprobantes modelados con `@dataclass(frozen=True)` que garantizan trazabilidad auditable completa de movimientos aprobados (`APPROVED`), rechazados (`REJECTED`) y alertas de seguridad (`FLAGGED_FRAUD`).
* **Transferencias Atómicas y Cola FIFO:** Orquestación transaccional en `LedgerService` que previene pérdida o inconsistencia de fondos ante fallos en cuentas destino, con soporte para procesamiento por lotes en orden estricto FIFO (`collections.deque`).
* **Detección de Fraude por Ventana Deslizante (*Sliding Window* en $O(1)$):** `FraudDetectionEngine` evalúa anomalías de monto máximo y ráfagas sospechosas de velocidad (*velocity checks*) por cuenta emisora en tiempo constante amortizado $O(1)$ utilizando `deque.popleft()`.

---

## Arquitectura del Proyecto (`src-layout`)

```text
fintech-core-engine/
├── pyproject.toml                     # Configuración centralizada (PEP 621, Pytest, Mypy strict, Ruff)
├── src/
│   └── fintech_core/
│       ├── domain/
│       │   ├── account.py             # Entidad Account con encapsulamiento y control de estado
│       │   ├── enums.py               # TransactionStatus, TransactionType, AccountStatus, AccountType
│       │   ├── exceptions.py          # Jerarquía de excepciones de dominio (FintechCoreError)
│       │   └── transaction.py         # Modelo inmutable Transaction (@dataclass(frozen=True))
│       ├── fraud/
│       │   └── detector.py            # Motor antifraude con algoritmo Sliding Window O(1)
│       └── services/
│           ├── fees.py                # FeeCalculator (comisiones bancarias/billetera e impuestos)
│           └── ledger.py              # LedgerService (transferencias atómicas, cola FIFO y auditoría)
└── tests/
    ├── conftest.py                    # Fixtures aislados con fresh state e inyección real
    ├── test_domain_and_fraud.py       # Tests unitarios AAA de invariantes y ventana deslizante
    ├── test_fees.py                   # Tests parametrizados de comisiones, impuestos y redondeo
    └── test_ledger.py                 # Tests de integración extremo a extremo y cola FIFO
```

---

## Ejemplo Rápido de Uso

```python
from decimal import Decimal

from fintech_core.domain.account import Account
from fintech_core.domain.enums import AccountType, TransactionType
from fintech_core.domain.transaction import Transaction
from fintech_core.services.ledger import LedgerService

# 1. Inicializar motor contable y cuentas
ledger_service = LedgerService()

alice_bank = Account(
    owner="Alice",
    account_type=AccountType.BANK_ACCOUNT,
    initial_balance=Decimal("1000.00"),
)
bob_wallet = Account(
    owner="Bob",
    account_type=AccountType.DIGITAL_WALLET,
    initial_balance=Decimal("500.00"),
)

ledger_service.register_account(alice_bank)
ledger_service.register_account(bob_wallet)

# 2. Ejecutar transferencia atómica (aplica 1% comisión bancaria + 0.6% impuesto)
transfer = Transaction(
    amount=Decimal("100.00"),
    transaction_type=TransactionType.TRANSFER,
    source_account_id=alice_bank.account_id,
    destination_account_id=bob_wallet.account_id,
)

receipt = ledger_service.process_transaction(transfer)

print(receipt.status)  # TransactionStatus.APPROVED
print(alice_bank.balance)  # Decimal('898.40')
print(bob_wallet.balance)  # Decimal('600.00')
```

---

## Instalación y Verificación de Calidad

1. **Clonar el repositorio y activar el entorno virtual:**

```powershell
git clone https://github.com/mauroflesia/fintech-core-engine.git
cd fintech-core-engine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. **Instalar el paquete en modo editable con herramientas de desarrollo:**

```powershell
pip install -e ".[dev]"
```

3. **Ejecutar la suite de pruebas y controles estáticos:**

```powershell
# Ejecutar tests unitarios, parametrizados y de integración
pytest -v

# Verificación de tipado estático estricto al 100%
mypy src tests

# Verificación de estilo, imports y formato con Ruff
ruff check .
ruff format --check .
```
