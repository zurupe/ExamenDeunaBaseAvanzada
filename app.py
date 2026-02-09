from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from functools import wraps
from models import db, Cliente, Cuenta, Tarjeta, Transaccion
from config import SQLALCHEMY_DATABASE_URI, SQLALCHEMY_TRACK_MODIFICATIONS, SECRET_KEY, setup_logging
from datetime import datetime, timedelta
import uuid

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS
app.config['SECRET_KEY'] = SECRET_KEY

db.init_app(app)
setup_logging(app)


# ============================================================
# DECORADORES Y UTILIDADES
# ============================================================

def login_required(f):
    """Decorador para proteger rutas que requieren autenticación."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debes iniciar sesión para acceder.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Obtiene el cliente actual de la sesión."""
    if 'user_id' in session:
        return Cliente.query.get(session['user_id'])
    return None


def verificar_referencia_duplicada(referencia_id):
    """Verifica si una transacción ya fue procesada (anti-doble-cobro)."""
    return Transaccion.query.filter_by(referencia_id=referencia_id).first() is not None


# ============================================================
# RUTAS DE AUTENTICACIÓN
# ============================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de inicio de sesión."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email_or_phone = request.form.get('email_or_phone', '').strip()
        password = request.form.get('password', '')
        
        # Buscar por email o teléfono
        cliente = Cliente.query.filter(
            (Cliente.email == email_or_phone) | (Cliente.telefono == email_or_phone)
        ).first()
        
        if cliente and cliente.check_password(password):
            if not cliente.activo:
                flash('Tu cuenta está desactivada. Contacta soporte.', 'danger')
                return redirect(url_for('login'))
            
            session['user_id'] = cliente.id
            session['user_name'] = cliente.nombre
            app.logger.info(f'LOGIN EXITOSO: {cliente.email} desde IP {request.remote_addr}')
            flash(f'¡Bienvenido, {cliente.nombre}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            app.logger.warning(f'LOGIN FALLIDO: {email_or_phone} desde IP {request.remote_addr}')
            flash('Credenciales incorrectas. Intenta de nuevo.', 'danger')
    
    return render_template('login.html')


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    """Página de registro de nuevo usuario."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        email = request.form.get('email', '').strip().lower()
        telefono = request.form.get('telefono', '').strip()
        password = request.form.get('password', '')
        confirmar = request.form.get('confirmar', '')
        
        # Validaciones
        if not all([nombre, email, telefono, password]):
            flash('Todos los campos son obligatorios.', 'danger')
            return redirect(url_for('registro'))
        
        if password != confirmar:
            flash('Las contraseñas no coinciden.', 'danger')
            return redirect(url_for('registro'))
        
        if Cliente.query.filter_by(email=email).first():
            flash('Este email ya está registrado.', 'danger')
            return redirect(url_for('registro'))
        
        if Cliente.query.filter_by(telefono=telefono).first():
            flash('Este teléfono ya está registrado.', 'danger')
            return redirect(url_for('registro'))
        
        try:
            # Crear cliente
            cliente = Cliente(nombre=nombre, email=email, telefono=telefono)
            cliente.set_password(password)
            db.session.add(cliente)
            db.session.flush()  # Obtener el ID
            
            # Crear cuenta automáticamente con límites
            numero_cuenta = f"DEUNA-{cliente.id:06d}"
            cuenta = Cuenta(
                numero_cuenta=numero_cuenta, 
                cliente_id=cliente.id, 
                saldo=0.0,
                limite_diario=1000.0,
                limite_por_transaccion=500.0
            )
            db.session.add(cuenta)
            db.session.commit()
            
            app.logger.info(f'REGISTRO EXITOSO: {email}')
            flash('¡Cuenta creada exitosamente! Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'ERROR EN REGISTRO: {str(e)}')
            flash('Error al crear la cuenta. Intenta de nuevo.', 'danger')
    
    return render_template('registro.html')


@app.route('/logout')
def logout():
    """Cerrar sesión."""
    user_name = session.get('user_name', 'Usuario')
    session.clear()
    flash(f'¡Hasta pronto, {user_name}!', 'info')
    return redirect(url_for('login'))


# ============================================================
# RUTAS PRINCIPALES (PROTEGIDAS)
# ============================================================

@app.route('/')
def index():
    """Redirige al dashboard o login."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal del usuario."""
    cliente = get_current_user()
    cuenta = cliente.cuenta_principal
    
    # Últimas transacciones del usuario (solo confirmadas)
    ultimas = Transaccion.query.filter(
        (Transaccion.cuenta_origen_id == cuenta.id) | 
        (Transaccion.cuenta_destino_id == cuenta.id),
        Transaccion.estado == 'CONFIRMADA'
    ).order_by(Transaccion.fecha.desc()).limit(5).all()
    
    return render_template('dashboard.html', cliente=cliente, cuenta=cuenta, ultimas=ultimas)


@app.route('/transferir', methods=['GET', 'POST'])
@login_required
def transferir():
    """Transferir dinero a otro usuario con validación de límites y estados."""
    cliente = get_current_user()
    cuenta_origen = cliente.cuenta_principal
    destinatario_prefill = request.args.get('d', '')
    
    if request.method == 'POST':
        transaccion = None
        try:
            destinatario = request.form.get('destinatario', '').strip()
            monto = float(request.form.get('monto', 0))
            descripcion = request.form.get('descripcion', 'Transferencia DEUNA')
            referencia_id = str(uuid.uuid4())
            
            # Crear transacción en estado PENDIENTE
            transaccion = Transaccion(
                referencia_id=referencia_id,
                tipo='TRANSFERENCIA',
                monto=monto,
                descripcion=descripcion,
                cuenta_origen_id=cuenta_origen.id,
                estado='PENDIENTE',
                ip_origen=request.remote_addr,
                fecha_expiracion=datetime.utcnow() + timedelta(minutes=5)
            )
            db.session.add(transaccion)
            db.session.flush()
            
            app.logger.info(f'TRANSFERENCIA PENDIENTE: {referencia_id} - {cliente.email} ${monto}')
            
            # Validar monto
            if monto <= 0:
                transaccion.fallar("Monto inválido")
                db.session.commit()
                flash('El monto debe ser mayor a cero.', 'danger')
                return redirect(url_for('transferir'))
            
            # Verificar cuenta activa y límites
            puede, mensaje = cuenta_origen.puede_transferir(monto)
            if not puede:
                transaccion.fallar(mensaje)
                db.session.commit()
                app.logger.warning(f'TRANSFERENCIA RECHAZADA: {mensaje}')
                flash(mensaje, 'danger')
                return redirect(url_for('transferir'))
            
            # Buscar destinatario por email o teléfono
            cliente_destino = Cliente.query.filter(
                (Cliente.email == destinatario) | (Cliente.telefono == destinatario)
            ).first()
            
            if not cliente_destino:
                transaccion.fallar("Destinatario no encontrado")
                db.session.commit()
                flash('No se encontró el destinatario. Verifica el email o teléfono.', 'danger')
                return redirect(url_for('transferir'))
            
            if cliente_destino.id == cliente.id:
                transaccion.fallar("Auto-transferencia")
                db.session.commit()
                flash('No puedes transferirte a ti mismo.', 'danger')
                return redirect(url_for('transferir'))
            
            if not cliente_destino.activo:
                transaccion.fallar("Destinatario inactivo")
                db.session.commit()
                flash('El destinatario tiene la cuenta desactivada.', 'danger')
                return redirect(url_for('transferir'))
            
            cuenta_destino = cliente_destino.cuenta_principal
            if not cuenta_destino or not cuenta_destino.activa:
                transaccion.fallar("Cuenta destino inactiva")
                db.session.commit()
                flash('La cuenta del destinatario está inactiva.', 'danger')
                return redirect(url_for('transferir'))
            
            # Calcular comisión (0 para transferencias internas)
            comision = Transaccion.calcular_comision(monto, 'TRANSFERENCIA')
            monto_total = monto + comision
            
            # Verificar saldo incluyendo comisión
            if cuenta_origen.saldo < monto_total:
                transaccion.fallar("Saldo insuficiente con comisión")
                db.session.commit()
                flash(f'Saldo insuficiente. Necesitas ${monto_total:.2f} (incluye comisión)', 'danger')
                return redirect(url_for('transferir'))
            
            # Realizar transferencia
            cuenta_origen.saldo -= monto_total
            cuenta_destino.saldo += monto
            
            # Actualizar transacción
            transaccion.cuenta_destino_id = cuenta_destino.id
            transaccion.comision = comision
            transaccion.monto_total = monto_total
            transaccion.confirmar()
            
            db.session.commit()
            
            app.logger.info(f'TRANSFERENCIA CONFIRMADA: {referencia_id} - {cliente.email} -> {cliente_destino.email} ${monto}')
            flash(f'¡Transferencia de ${monto:.2f} a {cliente_destino.nombre} exitosa!', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'ERROR TRANSFERENCIA: {str(e)}')
            if transaccion:
                try:
                    transaccion.fallar(str(e))
                    db.session.commit()
                except:
                    pass
            flash('Error al procesar la transferencia.', 'danger')
    
    return render_template('transferir.html', cuenta=cuenta_origen, destinatario_prefill=destinatario_prefill)


@app.route('/recargar', methods=['GET', 'POST'])
@login_required
def recargar():
    """Recargar saldo a la cuenta del usuario con estados."""
    cliente = get_current_user()
    cuenta = cliente.cuenta_principal
    
    if request.method == 'POST':
        transaccion = None
        try:
            monto = float(request.form.get('monto', 0))
            descripcion = request.form.get('descripcion', 'Recarga DEUNA')
            referencia_id = str(uuid.uuid4())
            
            # Crear transacción en estado PENDIENTE
            transaccion = Transaccion(
                referencia_id=referencia_id,
                tipo='RECARGA',
                monto=monto,
                descripcion=descripcion,
                cuenta_destino_id=cuenta.id,
                estado='PENDIENTE',
                ip_origen=request.remote_addr
            )
            db.session.add(transaccion)
            db.session.flush()
            
            app.logger.info(f'RECARGA PENDIENTE: {referencia_id} - {cliente.email} +${monto}')
            
            if monto <= 0:
                transaccion.fallar("Monto inválido")
                db.session.commit()
                flash('El monto debe ser mayor a cero.', 'danger')
                return redirect(url_for('recargar'))
            
            if not cuenta.activa:
                transaccion.fallar("Cuenta inactiva")
                db.session.commit()
                flash('Tu cuenta está inactiva.', 'danger')
                return redirect(url_for('recargar'))
            
            # Procesar recarga
            cuenta.saldo += monto
            transaccion.confirmar()
            
            db.session.commit()
            
            app.logger.info(f'RECARGA CONFIRMADA: {referencia_id} - {cliente.email} +${monto}')
            flash(f'¡Recarga de ${monto:.2f} exitosa!', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'ERROR RECARGA: {str(e)}')
            flash('Error al procesar la recarga.', 'danger')
    
    return render_template('recargar.html', cuenta=cuenta)


@app.route('/historial')
@login_required
def historial():
    """Historial de transacciones del usuario."""
    cliente = get_current_user()
    cuenta = cliente.cuenta_principal
    
    # Filtros
    tipo = request.args.get('tipo')
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    estado = request.args.get('estado')
    
    # Consulta base
    query = Transaccion.query.filter(
        (Transaccion.cuenta_origen_id == cuenta.id) | 
        (Transaccion.cuenta_destino_id == cuenta.id)
    )
    
    if tipo:
        query = query.filter(Transaccion.tipo == tipo)
    
    if estado:
        query = query.filter(Transaccion.estado == estado)
    
    if fecha_inicio:
        query = query.filter(Transaccion.fecha >= datetime.strptime(fecha_inicio, '%Y-%m-%d'))
    
    if fecha_fin:
        query = query.filter(Transaccion.fecha <= datetime.strptime(fecha_fin, '%Y-%m-%d'))
    
    transacciones = query.order_by(Transaccion.fecha.desc()).all()
    
    return render_template('historial.html', 
                           transacciones=transacciones, 
                           cuenta=cuenta,
                           filtros={'tipo': tipo, 'fecha_inicio': fecha_inicio, 'fecha_fin': fecha_fin, 'estado': estado})


@app.route('/perfil')
@login_required
def perfil():
    """Perfil del usuario."""
    cliente = get_current_user()
    cuenta = cliente.cuenta_principal
    tarjeta = cliente.tarjeta_principal
    return render_template('perfil.html', cliente=cliente, cuenta=cuenta, tarjeta=tarjeta)


# ============================================================
# API REST ENDPOINTS
# ============================================================

@app.route('/api/transferir', methods=['POST'])
@login_required
def api_transferir():
    """API REST para transferencias."""
    cliente = get_current_user()
    cuenta_origen = cliente.cuenta_principal
    
    data = request.get_json()
    destinatario = data.get('destinatario', '').strip()
    monto = float(data.get('monto', 0))
    descripcion = data.get('descripcion', 'Transferencia API')
    
    if monto <= 0:
        return jsonify({'success': False, 'error': 'Monto inválido'}), 400
    
    puede, mensaje = cuenta_origen.puede_transferir(monto)
    if not puede:
        return jsonify({'success': False, 'error': mensaje}), 400
    
    cliente_destino = Cliente.query.filter(
        (Cliente.email == destinatario) | (Cliente.telefono == destinatario)
    ).first()
    
    if not cliente_destino or cliente_destino.id == cliente.id:
        return jsonify({'success': False, 'error': 'Destinatario inválido'}), 400
    
    cuenta_destino = cliente_destino.cuenta_principal
    
    try:
        cuenta_origen.saldo -= monto
        cuenta_destino.saldo += monto
        
        transaccion = Transaccion(
            referencia_id=str(uuid.uuid4()),
            tipo='TRANSFERENCIA',
            monto=monto,
            descripcion=descripcion,
            cuenta_origen_id=cuenta_origen.id,
            cuenta_destino_id=cuenta_destino.id,
            estado='CONFIRMADA',
            ip_origen=request.remote_addr
        )
        transaccion.confirmar()
        db.session.add(transaccion)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'referencia': transaccion.referencia_id,
            'monto': monto,
            'destinatario': cliente_destino.nombre
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/recargar', methods=['POST'])
@login_required
def api_recargar():
    """API REST para recargas."""
    cliente = get_current_user()
    cuenta = cliente.cuenta_principal
    
    data = request.get_json()
    monto = float(data.get('monto', 0))
    descripcion = data.get('descripcion', 'Recarga API')
    
    if monto <= 0:
        return jsonify({'success': False, 'error': 'Monto inválido'}), 400
    
    try:
        cuenta.saldo += monto
        
        transaccion = Transaccion(
            referencia_id=str(uuid.uuid4()),
            tipo='RECARGA',
            monto=monto,
            descripcion=descripcion,
            cuenta_destino_id=cuenta.id,
            estado='CONFIRMADA',
            ip_origen=request.remote_addr
        )
        transaccion.confirmar()
        db.session.add(transaccion)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'referencia': transaccion.referencia_id,
            'monto': monto,
            'nuevo_saldo': cuenta.saldo
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/saldo')
@login_required
def api_saldo():
    """API REST para consultar saldo."""
    cliente = get_current_user()
    cuenta = cliente.cuenta_principal
    
    return jsonify({
        'cuenta': cuenta.numero_cuenta,
        'saldo': cuenta.saldo,
        'limite_diario': cuenta.limite_diario,
        'limite_transaccion': cuenta.limite_por_transaccion,
        'transferido_hoy': cuenta.monto_transferido_hoy()
    })


# ============================================================
# CONTEXTO GLOBAL
# ============================================================

@app.context_processor
def inject_user():
    """Inyecta el usuario actual en todas las plantillas."""
    return {'current_user': get_current_user()}


@app.route('/pagar_qr')
@login_required
def pagar_qr():
    cliente = db.session.get(Cliente, session['user_id'])
    return render_template('pagar.html', cliente=cliente)

@app.route('/cobrar_qr')
@login_required
def cobrar_qr():
    cliente = db.session.get(Cliente, session['user_id'])
    return render_template('cobrar.html', cliente=cliente)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
