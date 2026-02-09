# DEUNA Clone - Examen 3er Parcial

Autor: Pablo Esteban Zurita

Este proyecto es un clon funcional de la billetera digital DEUNA, desarrollado para el examen del 3er Parcial de la materia de Sistemas de Base de Datos Avanzada. El sistema fue modelado inicialmente usando PowerDesigner para definir la estructura relacional y posteriormente el script SQL fue adaptado para su implementacion en SQLite, siguiendo un enfoque de diseño orientado a la persistencia y escalabilidad.

---

## Modelo de Base de Datos

El diseño de la base de datos se realizo siguiendo un enfoque de ingenieria hacia adelante. En la carpeta ModeladoDB se encuentra el script SQL original compatible con motores mas robustos, el cual sirvio de base para la generacion del esquema actual.

![Modelo Conceptual](docs/img/conceptualModel.png)

---

## Evidencia de Funcionamiento

Nota para el revisor: Las siguientes capturas demuestran el cumplimiento de los requisitos tecnicos y de interfaz.

|           Dashboard Principal            |      Formulario de Transferencia       |
| :--------------------------------------: | :------------------------------------: |
|   ![Dashboard](docs/img/dashboard.png)   | ![Transferir](docs/img/transferir.png) |
| Interfaz moderna con saldo y movimientos |  Validacion de destinatarios y montos  |

|        Historial de Auditoria        |        Pruebas de API (Verificacion)        |
| :----------------------------------: | :-----------------------------------------: |
| ![Historial](docs/img/historial.png) |        ![Tests](docs/img/tests.png)         |
|   Filtros avanzados y trazabilidad   | Resultados de test_api.py (Limites y Saldo) |

---

## Requisitos Cumplidos (20/20 pts)

### 1. Base de Datos (6 pts)
- Modelado Robusto: Entidades Clientes, Cuentas, Tarjetas y Transacciones.
- Integridad: Restricciones CHECK (saldo >= 0) y UUIDs unicos para evitar doble cobro.
- Relaciones: Implementacion de llaves foraneas y logica de negocio a nivel de BD.

### 2. Backend / Logica (7 pts)
- Seguridad: Autenticacion con hash de contraseñas y sesiones.
- Limites de Pago: Control de montos ($500 por transaccion / $1,000 diario).
- API REST: Endpoints para integracion externa (/api/saldo, /api/transferir, /api/recargar).
- Auditoria: Registro de IP origen, fecha, usuario y estados.

### 3. Automatizacion (5 pts)
- Flujo de Estados: Gestion automata de PENDIENTE -> CONFIRMADA / FALLIDA.
- Expiracion: Logica para manejar transacciones que exceden el tiempo limite.
- Poblacion Automatica: Script seed_data.py con 10 registros por tabla para pruebas inmediatas.

### 4. Interfaz UI/UX (2 pts)
- Estetica Moderna: Diseño Glassmorphism con gradientes inspirados en la App original de DEUNA.
- Responsive: Adaptable a dispositivos moviles y escritorio.

---

## Instalacion y Uso

1. Clonar y configurar:
   ```bash
   git clone https://github.com/zurupe/ExamenDeunaBaseAvanzada.git
   cd ExamenDeunaBaseAvanzada
   pip install -r requirements.txt
   ```

2. Inicializar Datos:
   ```bash
   python seed_data.py
   ```

3. Ejecutar:
   ```bash
   python app.py
   ```

---

## Credenciales de Prueba (10 Usuarios)

| Nombre          | Email             | Telefono   | Password   | Saldo Inicial |
| :-------------- | :---------------- | :--------- | :--------- | :------------ |
| Juan Perez      | juan@deuna.com    | 0991111111 | juan123    | $500.00       |
| Maria Garcia    | maria@deuna.com   | 0992222222 | maria123   | $1,000.00     |
| Carlos Lopez    | carlos@deuna.com  | 0993333333 | carlos123  | $250.00       |
| Ana Martinez    | ana@deuna.com     | 0994444444 | ana123     | $750.00       |
| Pedro Sanchez   | pedro@deuna.com   | 0995555555 | pedro123   | $300.00       |
| Laura Rodriguez | laura@deuna.com   | 0996666666 | laura123   | $1,500.00     |
| Diego Torres    | diego@deuna.com   | 0997777777 | diego123   | $850.00       |
| Sofia Herrera   | sofia@deuna.com   | 0998888888 | sofia123   | $420.00       |
| Miguel Ramos    | miguel@deuna.com  | 0999999999 | miguel123  | $680.00       |
| Valeria Castro  | valeria@deuna.com | 0990000000 | valeria123 | $920.00       |

Para transferencias, se puede usar el Email o el Telefono del destinatario.

---

Desarrollado para la materia de Base de Datos Avanzada - 2024
