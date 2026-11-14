"""Domain entities and schemas matching ParaBank OpenAPI contract."""

from decimal import Decimal
from typing import Any

from pydantic import BaseModel, field_validator


class Address(BaseModel):
    street: str
    city: str
    state: str
    zipCode: str


class Customer(BaseModel):
    id: int
    firstName: str
    lastName: str
    address: Address
    phoneNumber: str
    ssn: str


class Account(BaseModel):
    id: int
    customerId: int
    type: str  # CHECKING | SAVINGS | LOAN
    balance: Decimal

    @field_validator("balance", mode="before")
    @classmethod
    def parse_balance(cls, v: Any) -> Decimal:
        return Decimal(str(v))


class Transaction(BaseModel):
    id: int
    accountId: int
    type: str  # Debit | Credit
    date: int  # Epoch milliseconds
    amount: Decimal
    description: str | None = None

    @field_validator("amount", mode="before")
    @classmethod
    def parse_amount(cls, v: Any) -> Decimal:
        return Decimal(str(v))


class Payee(BaseModel):
    name: str
    address: Address
    phoneNumber: str
    accountNumber: int


class BillPayResult(BaseModel):
    payeeName: str
    amount: Decimal
    accountId: int

    @field_validator("amount", mode="before")
    @classmethod
    def parse_amount(cls, v: Any) -> Decimal:
        return Decimal(str(v))


class LoanResponse(BaseModel):
    responseDate: int | None = None
    loanProviderName: str | None = None
    approved: bool
    message: str | None = None
    accountId: int | None = None
