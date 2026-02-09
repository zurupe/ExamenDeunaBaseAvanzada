-- ============================================================
-- SISTEMA DEUNA CLONE - SCRIPT SQL COMPLETO
-- Base de Datos Avanzada - Examen 3er Parcial
-- ============================================================

-- ============================================================
-- PARTE 1: CREACIÓN DE TABLAS (4 entidades)
-- ============================================================

-- Tabla de Clientes (con autenticación)
CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    telefono VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    pin VARCHAR(6) DEFAULT '1234',
    foto_url VARCHAR(255),
    activo BOOLEAN DEFAULT 1,
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Cuentas con restricción CHECK y límites
CREATE TABLE IF NOT EXISTS cuentas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta VARCHAR(20) UNIQUE NOT NULL,
    cliente_id INTEGER NOT NULL,
    saldo FLOAT NOT NULL DEFAULT 0.0,
    activa BOOLEAN DEFAULT 1,
    limite_diario FLOAT DEFAULT 1000.0,
    limite_por_transaccion FLOAT DEFAULT 500.0,
    fecha_apertura DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    CONSTRAINT check_saldo_positivo CHECK (saldo >= 0)
);

-- Tabla de Tarjetas vinculadas
CREATE TABLE IF NOT EXISTS tarjetas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero VARCHAR(16) UNIQUE NOT NULL,
    cliente_id INTEGER NOT NULL,
    tipo VARCHAR(20) NOT NULL,           -- DEBITO, CREDITO
    marca VARCHAR(20) DEFAULT 'VISA',    -- VISA, MASTERCARD
    ultimos_digitos VARCHAR(4),
    fecha_expiracion DATE NOT NULL,
    cvv_hash VARCHAR(256),
    activa BOOLEAN DEFAULT 1,
    fecha_vinculacion DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

-- Tabla de Transacciones con UUID único y estados
CREATE TABLE IF NOT EXISTS transacciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    referencia_id VARCHAR(36) UNIQUE NOT NULL,
    tipo VARCHAR(20) NOT NULL,                     -- TRANSFERENCIA, RECARGA, PAGO_QR
    monto FLOAT NOT NULL,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    descripcion VARCHAR(200),
    estado VARCHAR(20) DEFAULT 'PENDIENTE',        -- PENDIENTE, CONFIRMADA, FALLIDA, REVERSADA, EXPIRADA
    cuenta_origen_id INTEGER,
    cuenta_destino_id INTEGER,
    fecha_expiracion DATETIME,
    fecha_confirmacion DATETIME,
    ip_origen VARCHAR(45),
    comision FLOAT DEFAULT 0.0,
    monto_total FLOAT,
    FOREIGN KEY (cuenta_origen_id) REFERENCES cuentas(id),
    FOREIGN KEY (cuenta_destino_id) REFERENCES cuentas(id)
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_transacciones_fecha ON transacciones(fecha);
CREATE INDEX IF NOT EXISTS idx_transacciones_tipo ON transacciones(tipo);
CREATE INDEX IF NOT EXISTS idx_transacciones_estado ON transacciones(estado);
CREATE INDEX IF NOT EXISTS idx_cuentas_cliente ON cuentas(cliente_id);
CREATE INDEX IF NOT EXISTS idx_clientes_email ON clientes(email);
CREATE INDEX IF NOT EXISTS idx_clientes_telefono ON clientes(telefono);
CREATE INDEX IF NOT EXISTS idx_tarjetas_cliente ON tarjetas(cliente_id);

-- ============================================================
-- PARTE 2: INSERCIÓN DE 10 USUARIOS
-- ============================================================

INSERT INTO clientes (nombre, email, telefono, password_hash, activo) VALUES 
    ('Juan Pérez', 'juan@deuna.com', '0991111111', 'scrypt:hash1', 1),
    ('María García', 'maria@deuna.com', '0992222222', 'scrypt:hash2', 1),
    ('Carlos López', 'carlos@deuna.com', '0993333333', 'scrypt:hash3', 1),
    ('Ana Martínez', 'ana@deuna.com', '0994444444', 'scrypt:hash4', 1),
    ('Pedro Sánchez', 'pedro@deuna.com', '0995555555', 'scrypt:hash5', 1),
    ('Laura Rodríguez', 'laura@deuna.com', '0996666666', 'scrypt:hash6', 1),
    ('Diego Torres', 'diego@deuna.com', '0997777777', 'scrypt:hash7', 1),
    ('Sofía Herrera', 'sofia@deuna.com', '0998888888', 'scrypt:hash8', 1),
    ('Miguel Ramos', 'miguel@deuna.com', '0999999999', 'scrypt:hash9', 1),
    ('Valeria Castro', 'valeria@deuna.com', '0990000000', 'scrypt:hash10', 1);

-- ============================================================
-- PARTE 3: INSERCIÓN DE 10 CUENTAS
-- ============================================================

INSERT INTO cuentas (numero_cuenta, cliente_id, saldo, limite_diario, limite_por_transaccion) VALUES 
    ('DEUNA-000001', 1, 500.00, 1000.0, 500.0),
    ('DEUNA-000002', 2, 1000.00, 1000.0, 500.0),
    ('DEUNA-000003', 3, 250.00, 1000.0, 500.0),
    ('DEUNA-000004', 4, 750.00, 1000.0, 500.0),
    ('DEUNA-000005', 5, 300.00, 1000.0, 500.0),
    ('DEUNA-000006', 6, 1500.00, 2000.0, 1000.0),
    ('DEUNA-000007', 7, 850.00, 1000.0, 500.0),
    ('DEUNA-000008', 8, 420.00, 1000.0, 500.0),
    ('DEUNA-000009', 9, 680.00, 1000.0, 500.0),
    ('DEUNA-000010', 10, 920.00, 1000.0, 500.0);

-- ============================================================
-- PARTE 4: INSERCIÓN DE 10 TARJETAS
-- ============================================================

INSERT INTO tarjetas (numero, cliente_id, tipo, marca, ultimos_digitos, fecha_expiracion) VALUES 
    ('4532123456781111', 1, 'DEBITO', 'VISA', '1111', '2028-12-31'),
    ('5412345678902222', 2, 'CREDITO', 'MASTERCARD', '2222', '2028-12-31'),
    ('4532123456783333', 3, 'DEBITO', 'VISA', '3333', '2027-06-30'),
    ('5412345678904444', 4, 'DEBITO', 'MASTERCARD', '4444', '2029-03-31'),
    ('4532123456785555', 5, 'CREDITO', 'VISA', '5555', '2027-12-31'),
    ('4532123456786666', 6, 'DEBITO', 'VISA', '6666', '2028-06-30'),
    ('5412345678907777', 7, 'CREDITO', 'MASTERCARD', '7777', '2028-09-30'),
    ('4532123456788888', 8, 'DEBITO', 'VISA', '8888', '2029-12-31'),
    ('5412345678909999', 9, 'DEBITO', 'MASTERCARD', '9999', '2027-03-31'),
    ('4532123456780000', 10, 'CREDITO', 'VISA', '0000', '2028-12-31');

-- ============================================================
-- PARTE 5: INSERCIÓN DE 12 TRANSACCIONES
-- ============================================================

INSERT INTO transacciones (referencia_id, tipo, monto, descripcion, cuenta_origen_id, cuenta_destino_id, estado, fecha, ip_origen, fecha_confirmacion) VALUES 
    -- Recargas confirmadas
    ('uuid-recarga-001', 'RECARGA', 500.00, 'Recarga inicial', NULL, 1, 'CONFIRMADA', datetime('now', '-10 days'), '127.0.0.1', datetime('now', '-10 days')),
    ('uuid-recarga-002', 'RECARGA', 1000.00, 'Depósito bancario', NULL, 2, 'CONFIRMADA', datetime('now', '-8 days'), '127.0.0.1', datetime('now', '-8 days')),
    ('uuid-recarga-003', 'RECARGA', 250.00, 'Recarga efectivo', NULL, 3, 'CONFIRMADA', datetime('now', '-7 days'), '127.0.0.1', datetime('now', '-7 days')),
    ('uuid-recarga-004', 'RECARGA', 300.00, 'Recarga desde tarjeta', NULL, 6, 'CONFIRMADA', datetime('now', '-5 days'), '127.0.0.1', datetime('now', '-5 days')),
    -- Transferencias confirmadas
    ('uuid-transfer-001', 'TRANSFERENCIA', 100.00, 'Pago almuerzo', 2, 1, 'CONFIRMADA', datetime('now', '-5 days'), '192.168.1.10', datetime('now', '-5 days')),
    ('uuid-transfer-002', 'TRANSFERENCIA', 50.00, 'Regalo cumpleaños', 4, 5, 'CONFIRMADA', datetime('now', '-4 days'), '192.168.1.20', datetime('now', '-4 days')),
    ('uuid-transfer-003', 'TRANSFERENCIA', 200.00, 'Pago servicios', 6, 7, 'CONFIRMADA', datetime('now', '-3 days'), '192.168.1.30', datetime('now', '-3 days')),
    ('uuid-transfer-004', 'TRANSFERENCIA', 75.00, 'Taxi compartido', 8, 9, 'CONFIRMADA', datetime('now', '-2 days'), '192.168.1.40', datetime('now', '-2 days')),
    -- Transacción PENDIENTE
    ('uuid-transfer-pending', 'TRANSFERENCIA', 150.00, 'Préstamo pendiente', 1, 3, 'PENDIENTE', datetime('now'), '127.0.0.1', NULL),
    -- Transacción FALLIDA
    ('uuid-transfer-failed', 'TRANSFERENCIA', 5000.00, 'ERROR: Saldo insuficiente', 5, 10, 'FALLIDA', datetime('now', '-1 day'), '192.168.1.50', NULL),
    -- Más recargas
    ('uuid-recarga-005', 'RECARGA', 100.00, 'Recarga rápida', NULL, 10, 'CONFIRMADA', datetime('now', '-1 day'), '127.0.0.1', datetime('now', '-1 day')),
    ('uuid-recarga-006', 'RECARGA', 50.00, 'Micro recarga', NULL, 9, 'CONFIRMADA', datetime('now'), '127.0.0.1', datetime('now'));

-- ============================================================
-- PARTE 6: CONSULTAS CON JOINS
-- ============================================================

-- CONSULTA 1: Listar cuentas con información del cliente
SELECT 
    cu.numero_cuenta,
    cu.saldo,
    cu.limite_diario,
    cl.nombre AS cliente,
    cl.email,
    cl.telefono
FROM cuentas cu
INNER JOIN clientes cl ON cu.cliente_id = cl.id
WHERE cu.activa = 1
ORDER BY cu.saldo DESC;

-- CONSULTA 2: Buscar usuario por email o teléfono (para transferencias)
SELECT 
    cl.id, cl.nombre, cl.email, cl.telefono,
    cu.numero_cuenta, cu.saldo
FROM clientes cl
INNER JOIN cuentas cu ON cl.id = cu.cliente_id
WHERE cl.email = 'maria@deuna.com' OR cl.telefono = '0992222222';

-- CONSULTA 3: Historial de transacciones con nombres de clientes
SELECT 
    t.referencia_id,
    t.tipo,
    t.monto,
    t.estado,
    t.fecha,
    t.descripcion,
    clo.nombre AS origen,
    cld.nombre AS destino
FROM transacciones t
LEFT JOIN cuentas co ON t.cuenta_origen_id = co.id
LEFT JOIN clientes clo ON co.cliente_id = clo.id
LEFT JOIN cuentas cd ON t.cuenta_destino_id = cd.id
LEFT JOIN clientes cld ON cd.cliente_id = cld.id
ORDER BY t.fecha DESC;

-- CONSULTA 4: Transacciones por estado
SELECT estado, COUNT(*) AS cantidad, SUM(monto) AS total
FROM transacciones
GROUP BY estado
ORDER BY cantidad DESC;

-- CONSULTA 5: Tarjetas vinculadas por cliente
SELECT 
    cl.nombre,
    cl.email,
    t.tipo AS tipo_tarjeta,
    t.marca,
    '****' || t.ultimos_digitos AS tarjeta,
    t.fecha_expiracion
FROM tarjetas t
INNER JOIN clientes cl ON t.cliente_id = cl.id
WHERE t.activa = 1
ORDER BY cl.nombre;

-- CONSULTA 6: Verificar límite diario (monto transferido hoy)
SELECT 
    c.numero_cuenta,
    c.limite_diario,
    COALESCE(SUM(t.monto), 0) AS transferido_hoy,
    c.limite_diario - COALESCE(SUM(t.monto), 0) AS disponible_hoy
FROM cuentas c
LEFT JOIN transacciones t ON c.id = t.cuenta_origen_id 
    AND t.tipo = 'TRANSFERENCIA' 
    AND t.estado = 'CONFIRMADA'
    AND date(t.fecha) = date('now')
GROUP BY c.id;

-- ============================================================
-- PARTE 7: EJEMPLO DE TRANSACCIÓN CON ESTADOS
-- ============================================================

/*
BEGIN TRANSACTION;

-- 1. Crear transacción en estado PENDIENTE
INSERT INTO transacciones (referencia_id, tipo, monto, estado, cuenta_origen_id, cuenta_destino_id)
VALUES ('nuevo-uuid', 'TRANSFERENCIA', 100.00, 'PENDIENTE', 1, 2);

-- 2. Validar saldo y límites
SELECT saldo, limite_diario, limite_por_transaccion FROM cuentas WHERE id = 1;

-- 3. Si todo OK, realizar transferencia
UPDATE cuentas SET saldo = saldo - 100.00 WHERE id = 1;
UPDATE cuentas SET saldo = saldo + 100.00 WHERE id = 2;

-- 4. Confirmar transacción
UPDATE transacciones SET estado = 'CONFIRMADA', fecha_confirmacion = datetime('now')
WHERE referencia_id = 'nuevo-uuid';

COMMIT;

-- Si algo falla:
-- UPDATE transacciones SET estado = 'FALLIDA' WHERE referencia_id = 'nuevo-uuid';
-- ROLLBACK;
*/

-- ============================================================
-- PARTE 8: VISTAS ÚTILES
-- ============================================================

CREATE VIEW IF NOT EXISTS vista_usuarios_completa AS
SELECT 
    cl.id, cl.nombre, cl.email, cl.telefono, cl.activo,
    cu.numero_cuenta, cu.saldo, cu.limite_diario,
    t.tipo AS tipo_tarjeta, t.marca, '****' || t.ultimos_digitos AS tarjeta
FROM clientes cl
INNER JOIN cuentas cu ON cl.id = cu.cliente_id
LEFT JOIN tarjetas t ON cl.id = t.cliente_id AND t.activa = 1;

CREATE VIEW IF NOT EXISTS vista_transacciones_detalle AS
SELECT 
    tr.referencia_id, tr.tipo, tr.monto, tr.estado, tr.fecha,
    tr.descripcion, tr.comision, tr.ip_origen,
    COALESCE(clo.nombre, 'N/A') AS origen,
    COALESCE(cld.nombre, 'N/A') AS destino
FROM transacciones tr
LEFT JOIN cuentas co ON tr.cuenta_origen_id = co.id
LEFT JOIN clientes clo ON co.cliente_id = clo.id
LEFT JOIN cuentas cd ON tr.cuenta_destino_id = cd.id
LEFT JOIN clientes cld ON cd.cliente_id = cld.id;

-- ============================================================
-- CREDENCIALES (para seed_data.py)
-- ============================================================
/*
┌─────────────────────┬─────────────────────┬──────────────┬─────────────┬─────────┐
│ Nombre              │ Email               │ Teléfono     │ Contraseña  │ Saldo   │
├─────────────────────┼─────────────────────┼──────────────┼─────────────┼─────────┤
│ Juan Pérez          │ juan@deuna.com      │ 0991111111   │ juan123     │ $500    │
│ María García        │ maria@deuna.com     │ 0992222222   │ maria123    │ $1,000  │
│ Carlos López        │ carlos@deuna.com    │ 0993333333   │ carlos123   │ $250    │
│ Ana Martínez        │ ana@deuna.com       │ 0994444444   │ ana123      │ $750    │
│ Pedro Sánchez       │ pedro@deuna.com     │ 0995555555   │ pedro123    │ $300    │
│ Laura Rodríguez     │ laura@deuna.com     │ 0996666666   │ laura123    │ $1,500  │
│ Diego Torres        │ diego@deuna.com     │ 0997777777   │ diego123    │ $850    │
│ Sofía Herrera       │ sofia@deuna.com     │ 0998888888   │ sofia123    │ $420    │
│ Miguel Ramos        │ miguel@deuna.com    │ 0999999999   │ miguel123   │ $680    │
│ Valeria Castro      │ valeria@deuna.com   │ 0990000000   │ valeria123  │ $920    │
└─────────────────────┴─────────────────────┴──────────────┴─────────────┴─────────┘
*/

-- ============================================================
-- FIN DEL SCRIPT
-- ============================================================
