"""
Couche d'abstraction FedaPay — appels directs à l'API REST.
Le SDK fedapay v0.3.0 n'expose pas Transaction, on utilise requests.
"""
import hashlib
import hmac
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _base_url() -> str:
    env = getattr(settings, 'FEDAPAY_ENVIRONMENT', 'sandbox')
    if env == 'live':
        return 'https://api.fedapay.com/v1'
    return 'https://sandbox-api.fedapay.com/v1'


def _headers() -> dict:
    return {
        'Authorization': f'Bearer {settings.FEDAPAY_SECRET_KEY}',
        'Content-Type': 'application/json',
    }


def create_transaction(booking, phone_number: str, payment_method: str = 'mtn') -> dict:
    """
    Crée une transaction FedaPay et retourne l'URL de paiement.

    Retourne un dict avec :
      - fedapay_id   : ID de la transaction FedaPay
      - payment_url  : URL de paiement à rediriger le client
      - reference    : référence interne FedaPay
    """
    amount = int(booking.total_amount)
    base = _base_url()
    headers = _headers()

    # 1. Créer la transaction (sans customer obligatoire)
    tx_resp = requests.post(
        f'{base}/transactions',
        headers=headers,
        json={
            'description': f'Paiement réservation #{booking.pk} — {booking.offer.title}',
            'amount': amount,
            'currency': {'iso': 'XOF'},
            'callback_url': f'{settings.SITE_URL}/api/payments/webhook/fedapay/',
        },
        timeout=15,
    )
    if not tx_resp.ok:
        logger.error("FedaPay transaction error %s: %s", tx_resp.status_code, tx_resp.text)
        raise Exception(f"FedaPay transaction: {tx_resp.status_code} — {tx_resp.text}")
    tx_data = tx_resp.json()['v1/transaction']
    tx_id = tx_data['id']
    reference = tx_data.get('reference', '')

    # 3. Générer le token de paiement
    token_resp = requests.post(
        f'{base}/transactions/{tx_id}/token',
        headers=headers,
        timeout=15,
    )
    if not token_resp.ok:
        logger.error("FedaPay token error %s: %s", token_resp.status_code, token_resp.text)
        raise Exception(f"FedaPay token: {token_resp.status_code} — {token_resp.text}")
    token_data = token_resp.json()
    logger.info("FedaPay token response keys: %s", list(token_data.keys()))

    # FedaPay peut retourner la clé sous différentes formes
    token_obj = (
        token_data.get('v1/transaction_token')
        or token_data.get('v1/transaction/token')
        or token_data.get('transaction_token')
        or token_data.get('token')
    )
    if token_obj is None:
        logger.error("FedaPay token response inattendu: %s", token_data)
        raise KeyError(f"Clé token introuvable dans la réponse FedaPay: {list(token_data.keys())}")

    payment_url = token_obj.get('url') or token_obj.get('payment_url') or token_obj

    return {
        'fedapay_id': str(tx_id),
        'payment_url': payment_url,
        'reference': reference,
    }


def get_transaction_status(fedapay_transaction_id: str) -> str:
    """Récupère le statut d'une transaction FedaPay."""
    resp = requests.get(
        f'{_base_url()}/transactions/{fedapay_transaction_id}',
        headers=_headers(),
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()['v1/transaction']['status']


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """Vérifie la signature HMAC d'un webhook FedaPay."""
    secret = settings.FEDAPAY_WEBHOOK_SECRET.encode()
    computed = hmac.new(secret, payload, digestmod=hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, signature)
