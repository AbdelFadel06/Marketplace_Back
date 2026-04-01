from django.urls import path

from .views import (
    AdminTransactionListView,
    FedaPayWebhookView,
    InitiatePaymentView,
    MyTransactionsView,
)

urlpatterns = [
    path('payments/initiate/', InitiatePaymentView.as_view(), name='payment_initiate'),
    path('payments/webhook/fedapay/', FedaPayWebhookView.as_view(), name='fedapay_webhook'),
    path('payments/mine/', MyTransactionsView.as_view(), name='my_transactions'),
    path('admin/transactions/', AdminTransactionListView.as_view(), name='admin_transactions'),
]
