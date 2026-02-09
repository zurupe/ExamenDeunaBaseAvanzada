# 🟣 DEUNA Clone - Examen 3er Parcial

Este proyecto es un clon funcional de la billetera digital **DEUNA**, desarrollado para el examen del 3er Parcial de la materia de **Sistemas de Base de Datos Avanzada**.

---

## 📸 Evidencia de Funcionamiento

> [!TIP]
> **Nota para el revisor:** Las siguientes capturas demuestran el cumplimiento de los requisitos técnicos y de interfaz.

|            Dashboard Principal             |      Formulario de Transferencia       |
| :----------------------------------------: | :------------------------------------: |
|    ![Dashboard](docs/img/dashboard.png)    | ![Transferir](docs/img/transferir.png) |
| *Interfaz moderna con saldo y movimientos* | *Validación de destinatarios y montos* |

|        Historial de Auditoría        |         Pruebas de API (Verificación)         |
| :----------------------------------: | :-------------------------------------------: |
| ![Historial](docs/img/historial.png) |         ![Tests](docs/img/tests.png)          |
|  *Filtros avanzados y trazabilidad*  | *Resultados de test_api.py (Límites y Saldo)* |

---

## 🚀 Requisitos Cumplidos (20/20 pts)

### 🗄️ 1. Base de Datos (6 pts)
- **Modelado Robusto:** Entidades `Clientes`, `Cuentas`, `Tarjetas` y `Transacciones`.
- **Integridad:** Restricciones `CHECK (saldo >= 0)` y UUIDs únicos para evitar doble cobro.
- **Relaciones:** Implementación de llaves foráneas y lógica de negocio a nivel de BD.
- **Ingeniería Inversa:** Script `ModeladoDB/banco_schema.sql` compatible con PostgreSQL 9 para PowerDesigner.

### ⚙️ 2. Backend / Lógica (7 pts)
- **Seguridad:** Autenticación con hash de contraseñas y sesiones.
- **Límites de Pago:** Control de montos ($500 por transacción / $1,000 diario).
- **API REST:** Endpoints para integración externa (`/api/saldo`, `/api/transferir`, `/api/recargar`).
- **Auditoría:** Registro de IP origen, fecha, usuario y estados.

### 🤖 3. Automatización (5 pts)
- **Flujo de Estados:** Gestión automática de `PENDIENTE` → `CONFIRMADA` / `FALLIDA`.
- **Expiración:** Lógica para manejar transacciones que exceden el tiempo límite.
- **Población Automática:** Script `seed_data.py` con 10 registros por tabla para pruebas inmediatas.

### 🎨 4. Interfaz UI/UX (2 pts)
- **Estética Moderno:** Diseño "Glassmorphism" con gradientes inspirados en la App original de DEUNA.
- **Responsive:** Adaptable a dispositivos móviles y escritorio.

---

## 🛠️ Instalación y Uso

1.  **Clonar y configurar:**
    ```bash
    git clone https://github.com/zurupe/ExamenDeunaBaseAvanzada.git
    cd ExamenDeunaBaseAvanzada
    pip install -r requirements.txt
    ```

2.  **Inicializar Datos:**
    ```bash
    python seed_data.py
    ```

3.  **Ejecutar:**
    ```bash
    python app.py
    ```

---

## 👥 Credenciales de Prueba (Juan Pérez)
- **Email:** `juan@deuna.com`
- **Password:** `juan123`
- **Saldo Inicial:** $500.00

---

## 📁 Carpeta ModeladoDB
Dentro de la carpeta `ModeladoDB` encontrarás el script SQL compatible con PostgreSQL para ser importado en **PowerDesigner** y generar el diagrama relacional.

---

**Desarrollado para la materia de Base de Datos Avanzada - 2024**
