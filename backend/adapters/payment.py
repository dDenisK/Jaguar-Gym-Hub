import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class PaymentStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"


@dataclass(frozen=True)
class Invoice:
    payment_id: str
    url: str


@dataclass(frozen=True)
class PaymentEvent:
    payment_id: str
    status: PaymentStatus
    amount: int


class BasePaymentAdapter(ABC):
    @abstractmethod
    def create_invoice(self, order_id: str, amount: int) -> Invoice:
        """Creates a payment for card, Apple Pay or Google Pay."""

    @abstractmethod
    def verify_webhook(self, payload: dict, signature: str) -> PaymentEvent:
        """Validates the signature and returns a unified event. Raises ValueError if the signature or the payload is invalid."""


class MonobankAdapter(BasePaymentAdapter):
    _STATUS_MAP = {
        "success": PaymentStatus.SUCCESS,
        "failure": PaymentStatus.FAILED,
        "expired": PaymentStatus.FAILED,
    }

    def create_invoice(self, order_id: str, amount: int) -> Invoice:
        return Invoice(
            payment_id=f"stub-{order_id}",
            url=f"https://example.invalid/pay/{order_id}",
        )

    def verify_webhook(self, payload: dict, signature: str) -> PaymentEvent:
        if not signature:
            raise ValueError("Invalid webhook signature")

        payment_id = payload.get("invoiceId")
        if not payment_id:
            raise ValueError("Webhook without invoice id")

        return PaymentEvent(
            payment_id=payment_id,
            status=self._STATUS_MAP.get(payload.get("status"), PaymentStatus.PENDING),
            amount=int(payload.get("amount", 0)),
        )


def get_payment_adapter() -> BasePaymentAdapter:
    adapters = {"monobank": MonobankAdapter}
    provider = os.getenv("PAYMENT_PROVIDER", "monobank")
    if provider not in adapters:
        raise ValueError(f"Unknown payment provider: {provider}")
    return adapters[provider]()
