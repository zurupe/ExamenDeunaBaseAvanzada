-- ============================================================
-- SISTEMA DEUNA CLONE - SCRIPT SQL COMPLETO (POSTGRESQL 9 COMPATIBLE)
-- Base de Datos Avanzada - Examen 3er Parcial
-- ============================================================

-- ============================================================
-- PARTE 1: CREACIÓN DE TABLAS (4 entidades)
-- ============================================================

-- Tabla de Clientes (con autenticación)
CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    telefono VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    pin VARCHAR(6) DEFAULT '1234',
    foto_url VARCHAR(255),
    activo BOOLEAN DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Cuentas con restricción CHECK y límites
CREATE TABLE cuentas (
    id SERIAL PRIMARY KEY,
    numero_cuenta VARCHAR(20) UNIQUE NOT NULL,
    cliente_id INTEGER NOT NULL,
    saldo DECIMAL(15,2) NOT NULL DEFAULT 0.0,
    activa BOOLEAN DEFAULT TRUE,
    limite_diario DECIMAL(15,2) DEFAULT 1000.0,
    limite_por_transaccion DECIMAL(15,2) DEFAULT 500.0,
    fecha_apertura TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    CONSTRAINT check_saldo_positivo CHECK (saldo >= 0)
);

-- Tabla de Tarjetas vinculadas
CREATE TABLE tarjetas (
    id SERIAL PRIMARY KEY,
    numero VARCHAR(16) UNIQUE NOT NULL,
    cliente_id INTEGER NOT NULL,
    tipo VARCHAR(20) NOT NULL,           -- DEBITO, CREDITO
    marca VARCHAR(20) DEFAULT 'VISA',    -- VISA, MASTERCARD
    ultimos_digitos VARCHAR(4),
    fecha_expiracion DATE NOT NULL,
    cvv_hash VARCHAR(256),
    activa BOOLEAN DEFAULT TRUE,
    fecha_vinculacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

-- Tabla de Transacciones con UUID único y estados
CREATE TABLE transacciones (
    id SERIAL PRIMARY KEY,
    referencia_id VARCHAR(36) UNIQUE NOT NULL,
    tipo VARCHAR(20) NOT NULL,                     -- TRANSFERENCIA, RECARGA, PAGO_QR
    monto DECIMAL(15,2) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    descripcion VARCHAR(200),
    estado VARCHAR(20) DEFAULT 'PENDIENTE',        -- PENDIENTE, CONFIRMADA, FALLIDA, REVERSADA, EXPIRADA
    cuenta_origen_id INTEGER,
    cuenta_destino_id INTEGER,
    fecha_expiracion TIMESTAMP,
    fecha_confirmacion TIMESTAMP,
    ip_origen VARCHAR(45),
    comision DECIMAL(15,2) DEFAULT 0.0,
    monto_total DECIMAL(15,2),
    FOREIGN KEY (cuenta_origen_id) REFERENCES cuentas(id),
    FOREIGN KEY (cuenta_destino_id) REFERENCES cuentas(id)
);

-- Índices para mejorar rendimiento
CREATE INDEX idx_transacciones_fecha ON transacciones(fecha);
CREATE INDEX idx_transacciones_tipo ON transacciones(tipo);
CREATE INDEX idx_transacciones_estado ON transacciones(estado);
CREATE INDEX idx_cuentas_cliente ON cuentas(cliente_id);
CREATE INDEX idx_clientes_email ON clientes(email);
CREATE INDEX idx_clientes_telefono ON clientes(telefono);
CREATE INDEX idx_tarjetas_cliente ON tarjetas(cliente_id);

-- ============================================================
-- PARTE 2: INSERCIÓN DE 10 USUARIOS
-- ============================================================

INSERT INTO clientes (nombre, email, telefono, password_hash, activo) VALUES 
    ('Juan Pérez', 'juan@deuna.com', '0991111111', 'scrypt:32768:8:1$u6N1J3xL$f8f6e', TRUE),
    ('María García', 'maria@deuna.com', '0992222222', 'scrypt:32768:8:1$n2K4L5xO$a9e2d', TRUE),
    ('Carlos López', 'carlos@deuna.com', '0993333333', 'scrypt:32768:8:1$m3L5M6xP$b0f3e', TRUE),
    ('Ana Martínez', 'ana@deuna.com', '0994444444', 'scrypt:32768:8:1$o4N6N7xQ$c1g4f', TRUE),
    ('Pedro Sánchez', 'pedro@deuna.com', '0995555555', 'scrypt:32768:8:1$p5O7O8xR$d2h5g', TRUE),
    ('Laura Rodríguez', 'laura@deuna.com', '0996666666', 'scrypt:32768:8:1$q6P8P9xS$e3i6h', TRUE),
    ('Diego Torres', 'diego@deuna.com', '0997777777', 'scrypt:32768:8:1$r7Q9Q0xT$f4j7i', TRUE),
    ('Sofía Herrera', 'sofia@deuna.com', '0998888888', 'scrypt:32768:8:1$s8R0R1xU$g5k8j', TRUE),
    ('Miguel Ramos', 'miguel@deuna.com', '0999999999', 'scrypt:32768:8:1$t9S1S2xV$h6l9k', TRUE),
    ('Valeria Castro', 'valeria@deuna.com', '0990000000', 'scrypt:32768:8:1$u0T2T3xW$i7m0l', TRUE);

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
    ('uuid-recarga-001', 'RECARGA', 500.00, 'Recarga inicial', NULL, 1, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '10 days', '127.0.0.1', CURRENT_TIMESTAMP - INTERVAL '10 days'),
    ('uuid-recarga-002', 'RECARGA', 1000.00, 'Deposito bancario', NULL, 2, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '8 days', '127.0.0.1', CURRENT_TIMESTAMP - INTERVAL '8 days'),
    ('uuid-recarga-003', 'RECARGA', 250.00, 'Recarga efectivo', NULL, 3, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '7 days', '127.0.0.1', CURRENT_TIMESTAMP - INTERVAL '7 days'),
    ('uuid-recarga-004', 'RECARGA', 300.00, 'Recarga desde tarjeta', NULL, 6, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '5 days', '127.0.0.1', CURRENT_TIMESTAMP - INTERVAL '5 days'),
    -- Transferencias confirmadas
    ('uuid-transfer-001', 'TRANSFERENCIA', 100.00, 'Pago almuerzo', 2, 1, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '5 days', '192.168.1.10', CURRENT_TIMESTAMP - INTERVAL '5 days'),
    ('uuid-transfer-002', 'TRANSFERENCIA', 50.00, 'Regalo cumpleaños', 4, 5, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '4 days', '192.168.1.20', CURRENT_TIMESTAMP - INTERVAL '4 days'),
    ('uuid-transfer-003', 'TRANSFERENCIA', 200.00, 'Pago servicios', 6, 7, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '3 days', '192.168.1.30', CURRENT_TIMESTAMP - INTERVAL '3 days'),
    ('uuid-transfer-004', 'TRANSFERENCIA', 75.00, 'Taxi compartido', 8, 9, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '2 days', '192.168.1.40', CURRENT_TIMESTAMP - INTERVAL '2 days'),
    -- Transacción PENDIENTE
    ('uuid-transfer-pending', 'TRANSFERENCIA', 150.00, 'Préstamo pendiente', 1, 3, 'PENDIENTE', CURRENT_TIMESTAMP, '127.0.0.1', NULL),
    -- Transacción FALLIDA
    ('uuid-transfer-failed', 'TRANSFERENCIA', 5000.00, 'ERROR: Saldo insuficiente', 5, 10, 'FALLIDA', CURRENT_TIMESTAMP - INTERVAL '1 day', '192.168.1.50', NULL),
    -- Mas recargas
    ('uuid-recarga-005', 'RECARGA', 100.00, 'Recarga rapida', NULL, 10, 'CONFIRMADA', CURRENT_TIMESTAMP - INTERVAL '1 day', '127.0.0.1', CURRENT_TIMESTAMP - INTERVAL '1 day'),
    ('uuid-recarga-006', 'RECARGA', 50.00, 'Micro recarga', NULL, 9, 'CONFIRMADA', CURRENT_TIMESTAMP, '127.0.0.1', CURRENT_TIMESTAMP);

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
WHERE cu.activa = TRUE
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
WHERE t.activa = TRUE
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
    AND CAST(t.fecha AS DATE) = CURRENT_DATE
GROUP BY c.id;

-- ============================================================
-- PARTE 7: VISTAS ÚTILES
-- ============================================================

CREATE VIEW vista_usuarios_completa AS
SELECT 
    cl.id, cl.nombre, cl.email, cl.telefono, cl.activo,
    cu.numero_cuenta, cu.saldo, cu.limite_diario,
    t.tipo AS tipo_tarjeta, t.marca, '****' || t.ultimos_digitos AS tarjeta
FROM clientes cl
INNER JOIN cuentas cu ON cl.id = cu.cliente_id
LEFT JOIN tarjetas t ON cl.id = t.cliente_id AND t.activa = TRUE;

CREATE VIEW vista_transacciones_detalle AS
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
-- FIN DEL SCRIPT
-- ============================================================
