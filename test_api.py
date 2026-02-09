import requests
import unittest
import json

BASE_URL = "http://127.0.0.1:5000"

class TestDeunaAPI(unittest.TestCase):
    def setUp(self):
        self.session = requests.Session()
        self.email = "juan@deuna.com"
        self.password = "juan123"
        
        # 1. Login
        login_payload = {
            'email_or_phone': self.email,
            'password': self.password
        }
        response = self.session.post(f"{BASE_URL}/login", data=login_payload)
        self.assertEqual(response.status_code, 200, "Login failed")
        self.assertIn(b"juan@deuna.com", response.content or b"", "Login verification failed")

    def test_1_saldo_inicial(self):
        """Verificar estructura de respuesta de saldo."""
        response = self.session.get(f"{BASE_URL}/api/saldo")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        print(f"\n[INFO] Saldo actual: ${data['saldo']}")
        self.assertIn('saldo', data)
        self.assertIsInstance(data['saldo'], (int, float))

    def test_2_transferencia_valida(self):
        """Realizar una transferencia válida pequeña."""
        response = self.session.get(f"{BASE_URL}/api/saldo")
        saldo_inicial = response.json()['saldo']
        
        # Asegurar saldo mínimo para la prueba
        if saldo_inicial < 60:
            self.session.post(f"{BASE_URL}/api/recargar", json={"monto": 100.0})
        
        payload = {
            "destinatario": "maria@deuna.com",
            "monto": 1.0, # Monto pequeño seguro
            "descripcion": "Test API Valid"
        }
        response = self.session.post(f"{BASE_URL}/api/transferir", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        print(f"\n[INFO] Transferencia exitosa de $1.0")

    def test_3_limite_transaccion(self):
        """Intentar transferir más del límite por transacción."""
        # 1. Recargar saldo suficiente primero (para evitar error de "Saldo insuficiente")
        # El límite es 500, así que necesitamos > 600 de saldo para probar
        self.session.post(f"{BASE_URL}/api/recargar", json={"monto": 1000.0})
        
        payload = {
            "destinatario": "maria@deuna.com",
            "monto": 600.0,  # Límite es 500.
            "descripcion": "Test API Limit"
        }
        response = self.session.post(f"{BASE_URL}/api/transferir", json=payload)
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn("Excede límite", data['error'])
        print(f"\n[INFO] Bloqueo correcto por límite: {data['error']}")

    def test_4_saldo_insuficiente(self):
        """Intentar transferir más del saldo disponible."""
        # Obtener saldo actual
        response = self.session.get(f"{BASE_URL}/api/saldo")
        saldo_actual = response.json()['saldo']
        
        monto_excesivo = saldo_actual + 1000.0
        
        payload = {
            "destinatario": "maria@deuna.com",
            "monto": monto_excesivo,
            "descripcion": "Test API Saldo Insuficiente"
        }
        response = self.session.post(f"{BASE_URL}/api/transferir", json=payload)
        
        if response.status_code != 400:
             print(f"DEBUG: Status {response.status_code}, Response: {response.text}")

        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn("Saldo insuficiente", data['error'] if 'error' in data else "")
        print(f"\n[INFO] Bloqueo por saldo insuficiente comprobado")

    def test_5_recarga(self):
        """Probar recarga de saldo."""
        payload = {
            "monto": 100.0,
            "descripcion": "Test Recarga API"
        }
        response = self.session.post(f"{BASE_URL}/api/recargar", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        print(f"\n[INFO] Recarga exitosa, nuevo saldo: ${data['nuevo_saldo']}")

if __name__ == '__main__':
    unittest.main()
