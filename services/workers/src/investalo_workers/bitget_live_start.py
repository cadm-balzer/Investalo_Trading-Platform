"""Current user-approved terms read through the live worker's scoped SQL function."""
from dataclasses import dataclass
from decimal import Decimal
import re
from uuid import UUID

from investalo_bitget.futures_demo_signals import SYMBOLS


@dataclass(frozen=True)
class LiveStartReceipt:
    receipt_id: UUID
    revision: int
    account_id: UUID
    connection_id: UUID
    credential_revision: int
    storage_version: int
    capital: Decimal
    capital_revision: int
    verified_at: int
    symbols: tuple[str, ...] = SYMBOLS
    basket_limit: int = 3

    @classmethod
    def parse(cls, value, *, account, setup):
        if type(value) is not dict or set(value) != {"receipt_id", "revision", "terms", "verified_at"}:
            raise ValueError("current Echtgeld start receipt required")
        terms = value["terms"]
        if type(terms) is not dict or set(terms) != {
            "purpose", "account_id", "account_name", "capital_usdt", "capital_revision", "connection_id",
            "credential_revision", "storage_version", "control_revision", "leverage", "basket_limit", "symbols",
        }:
            raise ValueError("unexpected Echtgeld start terms")
        fields = (value["revision"], value["verified_at"], terms["capital_revision"], terms["credential_revision"],
                  terms["storage_version"])
        if any(type(field) is not int or not 1 <= field < 2**53 for field in fields):
            raise ValueError("invalid Echtgeld approval clocks or versions")
        capital = terms["capital_usdt"]
        symbols = terms["symbols"]
        if (type(capital) is not str or not re.fullmatch(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,8})?", capital)
                or Decimal(capital) <= 0
                or terms["purpose"] != "bitget-cbt-live-start/1"
                or terms["account_id"] != str(account) or terms["connection_id"] != str(setup.connection_id)
                or setup.account_status not in ("ready", "disconnected")
                or (Decimal(capital), terms["capital_revision"], terms["credential_revision"], terms["storage_version"])
                != (setup.capital, setup.capital_revision, setup.credential_revision, setup.storage_version)
                or type(terms["control_revision"]) is not int or terms["control_revision"] != value["revision"] - 1
                or type(terms["leverage"]) is not int or terms["leverage"] != 2
                or type(terms["basket_limit"]) is not int or not 3 <= terms["basket_limit"] <= 7
                or type(symbols) is not list or not 1 <= len(symbols) <= 7
                or any(symbol not in SYMBOLS for symbol in symbols) or len(set(symbols)) != len(symbols)):
            raise ValueError("Echtgeld approval no longer matches the trading setup")
        receipt_id = UUID(value["receipt_id"])
        if value["receipt_id"] != str(receipt_id):
            raise ValueError("noncanonical Echtgeld receipt")
        return cls(receipt_id, value["revision"], account, setup.connection_id, setup.credential_revision,
                   setup.storage_version, Decimal(capital), setup.capital_revision, value["verified_at"],
                   tuple(symbols), terms["basket_limit"])
