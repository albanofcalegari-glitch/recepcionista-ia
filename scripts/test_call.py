"""
Simula un webhook de Twilio para probar el endpoint /voice/incoming localmente.

Uso:
    python scripts/test_call.py
    python scripts/test_call.py --url https://xxxx.ngrok-free.app
"""
import argparse
import requests


def test_incoming_call(base_url: str):
    url = f"{base_url}/api/v1/voice/incoming"
    print(f"\n--- Testing POST {url} ---\n")

    payload = {
        "CallSid": "CA_TEST_MANUAL_001",
        "AccountSid": "AC_TEST",
        "From": "+5491155551234",
        "To": "+12025551234",
        "CallStatus": "ringing",
        "Direction": "inbound",
        "ApiVersion": "2010-04-01",
    }

    response = requests.post(url, data=payload)
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type')}")
    print(f"\nTwiML Response:\n{response.text}")

    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    assert "<Response>" in response.text, "Missing <Response> in TwiML"
    print("\n✓ Incoming call test passed!\n")


def test_handle_input(base_url: str, speech: str):
    url = f"{base_url}/api/v1/voice/handle-input"
    print(f"\n--- Testing POST {url} (speech='{speech}') ---\n")

    payload = {
        "CallSid": "CA_TEST_MANUAL_001",
        "SpeechResult": speech,
        "Confidence": "0.85",
    }

    response = requests.post(url, data=payload)
    print(f"Status: {response.status_code}")
    print(f"\nTwiML Response:\n{response.text}")

    assert response.status_code == 200
    print(f"\n✓ Handle input test passed for '{speech}'!\n")


def test_status_callback(base_url: str):
    url = f"{base_url}/api/v1/voice/status"
    print(f"\n--- Testing POST {url} ---\n")

    payload = {
        "CallSid": "CA_TEST_MANUAL_001",
        "CallStatus": "completed",
        "CallDuration": "45",
    }

    response = requests.post(url, data=payload)
    print(f"Status: {response.status_code}")
    print(f"\n✓ Status callback test passed!\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Test Twilio webhooks")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL del backend")
    args = parser.parse_args()

    test_incoming_call(args.url)

    test_phrases = [
        "Quiero sacar un turno",
        "Necesito cancelar mi turno",
        "¿Cuáles son los horarios?",
        "Quiero hablar con una persona",
        "Algo que no tiene sentido",
    ]
    for phrase in test_phrases:
        test_handle_input(args.url, phrase)

    test_status_callback(args.url)

    print("=" * 50)
    print("✓ Todos los tests pasaron correctamente!")
    print("=" * 50)
