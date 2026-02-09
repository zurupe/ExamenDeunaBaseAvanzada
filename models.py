from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
import uuid

db = SQLAlchemy()


class Cliente(db.Model):
    """Modelo para representar un usuario/cliente del banco (estilo DEUNA)."""
    __tablename__ = 'clientes'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    telefono = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    pin = db.Column(db.String(6), default='1234')  # PIN de 4-6 dígitos
    foto_url = db.Column(db.String(200), default='/static/img/avatar-default.png')
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relación con cuentas y tarjetas
    cuentas = db.relationship('Cuenta', backref='cliente', lazy=True)
    tarjetas = db.relationship('Tarjeta', backref='cliente', lazy=True)
    
    def set_password(self, password):
        """Encripta y guarda la contraseña."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica si la contraseña es correcta."""
        return check_password_hash(self.password_hash, password)
    
    @property
    def cuenta_principal(self):
        """Retorna la cuenta principal del cliente."""
        return Cuenta.query.filter_by(cliente_id=self.id, activa=True).first()
    
    @property
    def tarjeta_principal(self):
        """Retorna la tarjeta principal del cliente."""
        return Tarjeta.query.filter_by(cliente_id=self.id, activa=True).first()
    
    def __repr__(self):
        return f'<Cliente {self.nombre}>'


class Cuenta(db.Model):
    """Modelo para representar una cuenta/billetera digital."""
    __tablename__ = 'cuentas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_cuenta = db.Column(db.String(20), unique=True, nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    saldo = db.Column(db.Float, nullable=False, default=0.0)
    activa = db.Column(db.Boolean, default=True)
    fecha_apertura = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Límites de transacción
    limite_diario = db.Column(db.Float, default=1000.0)
    limite_por_transaccion = db.Column(db.Float, default=500.0)
    
    # Constraint: El saldo no puede ser negativo
    __table_args__ = (
        db.CheckConstraint('saldo >= 0', name='check_saldo_positivo'),
    )
    
    # Relaciones con transacciones
    transacciones_origen = db.relationship(
        'Transaccion',
        foreign_keys='Transaccion.cuenta_origen_id',
        backref='cuenta_origen',
        lazy=True
    )
    transacciones_destino = db.relationship(
        'Transaccion',
        foreign_keys='Transaccion.cuenta_destino_id',
        backref='cuenta_destino',
        lazy=True
    )
    
    def monto_transferido_hoy(self):
        """Calcula el monto total transferido hoy."""
        hoy = datetime.utcnow().date()
        inicio_dia = datetime.combine(hoy, datetime.min.time())
        total = db.session.query(db.func.sum(Transaccion.monto)).filter(
            Transaccion.cuenta_origen_id == self.id,
            Transaccion.tipo == 'TRANSFERENCIA',
            Transaccion.estado == 'CONFIRMADA',
            Transaccion.fecha >= inicio_dia
        ).scalar() or 0
        return total
    
    def puede_transferir(self, monto):
        """Verifica si puede realizar una transferencia por el monto."""
        if not self.activa:
            return False, "Cuenta inactiva"
        if monto > self.saldo:
            return False, "Saldo insuficiente"
        if monto > self.limite_por_transaccion:
            return False, f"Excede límite por transacción (${self.limite_por_transaccion:.2f})"
        if (self.monto_transferido_hoy() + monto) > self.limite_diario:
            return False, f"Excede límite diario (${self.limite_diario:.2f})"
        return True, "OK"
    
    def __repr__(self):
        return f'<Cuenta {self.numero_cuenta} - ${self.saldo:.2f}>'


class Tarjeta(db.Model):
    """Modelo para representar una tarjeta de débito/crédito vinculada."""
    __tablename__ = 'tarjetas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(16), unique=True, nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # DEBITO, CREDITO
    marca = db.Column(db.String(20), default='VISA')  # VISA, MASTERCARD
    ultimos_digitos = db.Column(db.String(4))
    fecha_expiracion = db.Column(db.Date, nullable=False)
    cvv_hash = db.Column(db.String(256))  # CVV hasheado
    activa = db.Column(db.Boolean, default=True)
    fecha_vinculacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Tarjeta ****{self.ultimos_digitos} - {self.tipo}>'


class Transaccion(db.Model):
    """Modelo para representar una transacción bancaria."""
    __tablename__ = 'transacciones'
    
    # Estados posibles
    ESTADOS = ['PENDIENTE', 'CONFIRMADA', 'FALLIDA', 'REVERSADA', 'EXPIRADA']
    
    id = db.Column(db.Integer, primary_key=True)
    referencia_id = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    tipo = db.Column(db.String(20), nullable=False)  # TRANSFERENCIA, RECARGA, PAGO_QR
    monto = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    descripcion = db.Column(db.String(200))
    estado = db.Column(db.String(20), default='PENDIENTE')  # PENDIENTE → CONFIRMADA/FALLIDA
    
    # Relaciones con cuentas
    cuenta_origen_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=True)
    cuenta_destino_id = db.Column(db.Integer, db.ForeignKey('cuentas.id'), nullable=True)
    
    # Campos de auditoría
    fecha_expiracion = db.Column(db.DateTime, nullable=True)
    fecha_confirmacion = db.Column(db.DateTime, nullable=True)
    ip_origen = db.Column(db.String(45), nullable=True)
    
    # Comisiones
    comision = db.Column(db.Float, default=0.0)
    monto_total = db.Column(db.Float, nullable=True)  # monto + comision
    
    def confirmar(self):
        """Confirma la transacción."""
        self.estado = 'CONFIRMADA'
        self.fecha_confirmacion = datetime.utcnow()
    
    def fallar(self, motivo=None):
        """Marca la transacción como fallida."""
        self.estado = 'FALLIDA'
        if motivo:
            self.descripcion = f"{self.descripcion} | ERROR: {motivo}"
    
    def reversar(self):
        """Revierte la transacción."""
        self.estado = 'REVERSADA'
    
    def esta_expirada(self):
        """Verifica si la transacción ha expirado."""
        if self.fecha_expiracion and datetime.utcnow() > self.fecha_expiracion:
            return True
        return False
    
    @staticmethod
    def calcular_comision(monto, tipo='TRANSFERENCIA'):
        """Calcula la comisión según el tipo de transacción."""
        if tipo == 'TRANSFERENCIA':
            return 0.0  # Sin comisión interna
        elif tipo == 'PAGO_QR':
            return round(monto * 0.005, 2)  # 0.5% para pagos QR
        return 0.0
    
    def __repr__(self):
        return f'<Transaccion {self.referencia_id[:8]} - {self.tipo} ${self.monto:.2f} [{self.estado}]>'
