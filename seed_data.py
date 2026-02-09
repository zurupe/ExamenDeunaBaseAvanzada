"""Script para poblar la base de datos con usuarios de prueba DEUNA (10+ registros por tabla)."""
from app import app, db
from models import Cliente, Cuenta, Tarjeta, Transaccion
from datetime import datetime, timedelta, date
import uuid
import os

def seed_database():
    """Inserta usuarios, cuentas, tarjetas y transacciones de prueba."""
    with app.app_context():
        # Resetear la base de datos (usando drop_all para evitar bloqueos de archivo en Windows)
        db.drop_all()
        print("✓ Tablas eliminadas")
        
        # Crear todas las tablas
        db.create_all()
        print("✓ Tablas creadas")
        
        # ============================================================
        # 10 USUARIOS DE PRUEBA
        # ============================================================
        usuarios = [
            {'nombre': 'Juan Pérez', 'email': 'juan@deuna.com', 'telefono': '0991111111', 'password': 'juan123', 'saldo': 500.00},
            {'nombre': 'María García', 'email': 'maria@deuna.com', 'telefono': '0992222222', 'password': 'maria123', 'saldo': 1000.00},
            {'nombre': 'Carlos López', 'email': 'carlos@deuna.com', 'telefono': '0993333333', 'password': 'carlos123', 'saldo': 250.00},
            {'nombre': 'Ana Martínez', 'email': 'ana@deuna.com', 'telefono': '0994444444', 'password': 'ana123', 'saldo': 750.00},
            {'nombre': 'Pedro Sánchez', 'email': 'pedro@deuna.com', 'telefono': '0995555555', 'password': 'pedro123', 'saldo': 300.00},
            {'nombre': 'Laura Rodríguez', 'email': 'laura@deuna.com', 'telefono': '0996666666', 'password': 'laura123', 'saldo': 1500.00},
            {'nombre': 'Diego Torres', 'email': 'diego@deuna.com', 'telefono': '0997777777', 'password': 'diego123', 'saldo': 850.00},
            {'nombre': 'Sofía Herrera', 'email': 'sofia@deuna.com', 'telefono': '0998888888', 'password': 'sofia123', 'saldo': 420.00},
            {'nombre': 'Miguel Ramos', 'email': 'miguel@deuna.com', 'telefono': '0999999999', 'password': 'miguel123', 'saldo': 680.00},
            {'nombre': 'Valeria Castro', 'email': 'valeria@deuna.com', 'telefono': '0990000000', 'password': 'valeria123', 'saldo': 920.00},
        ]
        
        print("\nCreando 10 usuarios...")
        for u in usuarios:
            cliente = Cliente(
                nombre=u['nombre'],
                email=u['email'],
                telefono=u['telefono']
            )
            cliente.set_password(u['password'])
            db.session.add(cliente)
            db.session.flush()
            
            # Crear cuenta con límites
            cuenta = Cuenta(
                numero_cuenta=f"DEUNA-{cliente.id:06d}",
                cliente_id=cliente.id,
                saldo=u['saldo'],
                limite_diario=1000.0,
                limite_por_transaccion=500.0
            )
            db.session.add(cuenta)
            print(f"  ✓ {u['nombre']} ({u['email']})")
        
        db.session.commit()
        
        # ============================================================
        # 10 TARJETAS VINCULADAS
        # ============================================================
        print("\nCreando 10 tarjetas...")
        tarjetas_data = [
            {'cliente_id': 1, 'tipo': 'DEBITO', 'marca': 'VISA', 'numero': '4532123456781111'},
            {'cliente_id': 2, 'tipo': 'CREDITO', 'marca': 'MASTERCARD', 'numero': '5412345678902222'},
            {'cliente_id': 3, 'tipo': 'DEBITO', 'marca': 'VISA', 'numero': '4532123456783333'},
            {'cliente_id': 4, 'tipo': 'DEBITO', 'marca': 'MASTERCARD', 'numero': '5412345678904444'},
            {'cliente_id': 5, 'tipo': 'CREDITO', 'marca': 'VISA', 'numero': '4532123456785555'},
            {'cliente_id': 6, 'tipo': 'DEBITO', 'marca': 'VISA', 'numero': '4532123456786666'},
            {'cliente_id': 7, 'tipo': 'CREDITO', 'marca': 'MASTERCARD', 'numero': '5412345678907777'},
            {'cliente_id': 8, 'tipo': 'DEBITO', 'marca': 'VISA', 'numero': '4532123456788888'},
            {'cliente_id': 9, 'tipo': 'DEBITO', 'marca': 'MASTERCARD', 'numero': '5412345678909999'},
            {'cliente_id': 10, 'tipo': 'CREDITO', 'marca': 'VISA', 'numero': '4532123456780000'},
        ]
        
        for t in tarjetas_data:
            tarjeta = Tarjeta(
                numero=t['numero'],
                cliente_id=t['cliente_id'],
                tipo=t['tipo'],
                marca=t['marca'],
                ultimos_digitos=t['numero'][-4:],
                fecha_expiracion=date(2028, 12, 31),
                activa=True
            )
            db.session.add(tarjeta)
            print(f"  ✓ ****{t['numero'][-4:]} ({t['tipo']} {t['marca']})")
        
        db.session.commit()
        
        # ============================================================
        # 10+ TRANSACCIONES DE EJEMPLO (ESTADOS VARIADOS)
        # ============================================================
        print("\nCreando 12 transacciones...")
        transacciones = [
            # Recargas
            {
                'tipo': 'RECARGA', 'monto': 500.00, 'descripcion': 'Recarga inicial',
                'cuenta_destino_id': 1, 'estado': 'CONFIRMADA',
                'dias_atras': 10
            },
            {
                'tipo': 'RECARGA', 'monto': 1000.00, 'descripcion': 'Depósito bancario',
                'cuenta_destino_id': 2, 'estado': 'CONFIRMADA',
                'dias_atras': 8
            },
            {
                'tipo': 'RECARGA', 'monto': 250.00, 'descripcion': 'Recarga efectivo',
                'cuenta_destino_id': 3, 'estado': 'CONFIRMADA',
                'dias_atras': 7
            },
            {
                'tipo': 'RECARGA', 'monto': 300.00, 'descripcion': 'Recarga desde tarjeta',
                'cuenta_destino_id': 6, 'estado': 'CONFIRMADA',
                'dias_atras': 5
            },
            # Transferencias confirmadas
            {
                'tipo': 'TRANSFERENCIA', 'monto': 100.00, 'descripcion': 'Pago almuerzo',
                'cuenta_origen_id': 2, 'cuenta_destino_id': 1, 'estado': 'CONFIRMADA',
                'dias_atras': 5
            },
            {
                'tipo': 'TRANSFERENCIA', 'monto': 50.00, 'descripcion': 'Regalo cumpleaños',
                'cuenta_origen_id': 4, 'cuenta_destino_id': 5, 'estado': 'CONFIRMADA',
                'dias_atras': 4
            },
            {
                'tipo': 'TRANSFERENCIA', 'monto': 200.00, 'descripcion': 'Pago servicios',
                'cuenta_origen_id': 6, 'cuenta_destino_id': 7, 'estado': 'CONFIRMADA',
                'dias_atras': 3
            },
            {
                'tipo': 'TRANSFERENCIA', 'monto': 75.00, 'descripcion': 'Taxi compartido',
                'cuenta_origen_id': 8, 'cuenta_destino_id': 9, 'estado': 'CONFIRMADA',
                'dias_atras': 2
            },
            # Transacción pendiente (para demostrar estados)
            {
                'tipo': 'TRANSFERENCIA', 'monto': 150.00, 'descripcion': 'Préstamo pendiente',
                'cuenta_origen_id': 1, 'cuenta_destino_id': 3, 'estado': 'PENDIENTE',
                'dias_atras': 0
            },
            # Transacción fallida
            {
                'tipo': 'TRANSFERENCIA', 'monto': 5000.00, 'descripcion': 'Intento fallido - saldo insuficiente',
                'cuenta_origen_id': 5, 'cuenta_destino_id': 10, 'estado': 'FALLIDA',
                'dias_atras': 1
            },
            # Más recargas recientes
            {
                'tipo': 'RECARGA', 'monto': 100.00, 'descripcion': 'Recarga rápida',
                'cuenta_destino_id': 10, 'estado': 'CONFIRMADA',
                'dias_atras': 1
            },
            {
                'tipo': 'RECARGA', 'monto': 50.00, 'descripcion': 'Micro recarga',
                'cuenta_destino_id': 9, 'estado': 'CONFIRMADA',
                'dias_atras': 0
            },
        ]
        
        for t in transacciones:
            trans = Transaccion(
                referencia_id=str(uuid.uuid4()),
                tipo=t['tipo'],
                monto=t['monto'],
                descripcion=t['descripcion'],
                cuenta_origen_id=t.get('cuenta_origen_id'),
                cuenta_destino_id=t.get('cuenta_destino_id'),
                estado=t['estado'],
                fecha=datetime.now() - timedelta(days=t['dias_atras']),
                ip_origen='127.0.0.1'
            )
            if t['estado'] == 'CONFIRMADA':
                trans.fecha_confirmacion = trans.fecha
            db.session.add(trans)
            estado_emoji = {'CONFIRMADA': '✓', 'PENDIENTE': '⏳', 'FALLIDA': '✗'}[t['estado']]
            print(f"  {estado_emoji} {t['tipo']} ${t['monto']:.2f} [{t['estado']}]")
        
        db.session.commit()
        
        # ============================================================
        # RESUMEN FINAL
        # ============================================================
        print("\n" + "="*60)
        print("¡Base de datos DEUNA poblada exitosamente!")
        print("="*60)
        print(f"\n📊 Resumen:")
        print(f"   - Clientes: {Cliente.query.count()}")
        print(f"   - Cuentas: {Cuenta.query.count()}")
        print(f"   - Tarjetas: {Tarjeta.query.count()}")
        print(f"   - Transacciones: {Transaccion.query.count()}")
        
        print("\n📋 Credenciales de acceso:")
        print("-"*60)
        for u in usuarios:
            print(f"   {u['email']} / {u['password']} - ${u['saldo']:.2f}")
        print("-"*60)
        
        # Estadísticas de estados
        confirmadas = Transaccion.query.filter_by(estado='CONFIRMADA').count()
        pendientes = Transaccion.query.filter_by(estado='PENDIENTE').count()
        fallidas = Transaccion.query.filter_by(estado='FALLIDA').count()
        print(f"\n📈 Estados de transacciones:")
        print(f"   - CONFIRMADA: {confirmadas}")
        print(f"   - PENDIENTE: {pendientes}")
        print(f"   - FALLIDA: {fallidas}")


if __name__ == '__main__':
    seed_database()
