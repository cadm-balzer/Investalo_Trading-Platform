"""Prove overlapping live fills against one original whole-account window."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal

from investalo_trading.futures_broker_margin import NATIVE_CASH_TOLERANCE
from investalo_trading.models import precise

from .futures_live_account import MAX_AGE
from .futures_live_fills import LiveExecutionEvidence
from .futures_live_order import LiveOrderCommand, LiveOrderObservation, digest
from .futures_live_settlement import (
    LiveMoneyBaseline, _settle_live_evidence, live_bill_evidence,
)

ZERO = Decimal(0)


@dataclass(frozen=True)
class LiveRecovery:
    command: LiveOrderCommand
    baseline: LiveMoneyBaseline
    attempted_at: datetime
    observation: LiveOrderObservation
    execution: LiveExecutionEvidence | None
    native_stop: bool


def batch_origin(items, checkpoint):
    """Use only a recorded before-image preceding every native order in the window."""
    earliest = min(item.observation.created_at for item in items)
    candidates = [item.baseline.snapshot for item in items]
    if checkpoint is not None:
        candidates.append(checkpoint)
    return max((snapshot for snapshot in candidates if snapshot.last_at <= earliest),
               key=lambda snapshot: snapshot.last_at)


@precise
def reconcile_live_batch(items, before, after, pages, *, now):
    """Allocate native bills by unique contract and prove the total wallet and position changes."""
    if (not 1 <= len(items) <= 7 or len({item.command.symbol for item in items}) != len(items)
            or before.scope != after.scope or after.first_at < max(item.observation.observed_at for item in items)
            or not timedelta(0) <= now - after.last_at or now - after.first_at >= MAX_AGE
            or (before.crossed_margin, before.locked) != (after.crossed_margin, after.locked)):
        raise ValueError("live batch requires a single complete native account window")
    for item in items:
        item.baseline.check(item.command, item.attempted_at)
        start = item.observation.created_at
        if (item.command.scope != before.scope or start is None or not before.last_at <= start
                or item.observation.state not in ("filled", "canceled")
                or (before.target(item.command.symbol) is None) != (item.command.before_quantity == 0)
                or item.native_stop and (item.execution is None
                    or item.execution.quantity != item.command.before_quantity)):
            raise ValueError("live batch order differs from original scope")
        original = item.baseline.snapshot.target(item.command.symbol)
        current = before.target(item.command.symbol)
        if original is not None and replace(original, funding=current.funding) != current:
            raise ValueError("live batch original position changed")

    bills, hashes = live_bill_evidence(pages, before, after, now=now)
    by_symbol = {item.command.symbol: [] for item in items if item.execution is not None}
    fill_items = {item.command.symbol: item for item in items if item.execution is not None}
    original_positions = {position.key: position for position in before.positions}
    final_positions = {position.key: position for position in after.positions}
    other_funding = []
    foreign_funding = {}
    for bill in bills:
        owner = fill_items.get(bill.symbol)
        if owner is not None and bill.kind == owner.command.side and bill.at >= owner.observation.created_at:
            by_symbol[bill.symbol].append(bill)
        elif bill.kind == "contract_settle_fee" and bill.fee == ZERO and before.last_at < bill.at:
            matching = [key for key in original_positions if key[0] == bill.symbol]
            if len(matching) != 1:
                raise ValueError("live batch funding lacks a unique original position")
            key, = matching
            if owner is not None:
                by_symbol[bill.symbol].append(bill)
            else:
                other_funding.append(bill)
                foreign_funding[key] = foreign_funding.get(key, ZERO) + bill.amount
        else:
            raise ValueError("unexplained live bill in concurrent order window")

    targets = {(symbol, "long") for symbol in fill_items}
    for key in (original_positions.keys() | final_positions.keys()) - targets:
        original = original_positions.get(key)
        if original is None or replace(original, funding=original.funding + foreign_funding.get(key, ZERO)) != final_positions.get(key):
            raise ValueError("unexplained live position in concurrent order window")
    if other_funding:
        if not by_symbol:
            raise ValueError("unallocated funding during an unfilled live batch")
        next(iter(by_symbol.values())).extend(other_funding)

    cash_change = sum((bill.amount + bill.fee for bill in bills), ZERO)
    margin_by_symbol = {}
    for symbol in fill_items:
        key = (symbol, "long")
        old, new = original_positions.get(key), final_positions.get(key)
        margin_by_symbol[symbol] = (new.margin if new else ZERO) - (old.margin if old else ZERO)
    if (abs(after.cash - before.cash - cash_change) > NATIVE_CASH_TOLERANCE
            or abs(after.isolated_margin - before.isolated_margin - sum(margin_by_symbol.values(), ZERO))
                > NATIVE_CASH_TOLERANCE):
        raise ValueError("concurrent live bills and margin do not explain the wallet")

    # Each view attributes only independently proven native fills, then reuses the
    # original exact fill, margin, weighted-entry, funding and PnL validation.
    results = []
    batch_hash = digest(("bitget-live-batch/1", before.record(), after.record(), hashes,
                         [item.observation.response_sha256 for item in items]))
    for item in items:
        symbol = item.command.symbol
        rows = tuple(by_symbol.get(symbol, ()))
        projected = dict(original_positions)
        key = (symbol, "long")
        if key in targets:
            if key in final_positions:
                projected[key] = final_positions[key]
            else:
                projected.pop(key, None)
        for row in rows:
            if row.symbol != symbol and row.kind == "contract_settle_fee":
                key, = (key for key in projected if key[0] == row.symbol)
                projected[key] = replace(projected[key], funding=projected[key].funding + row.amount)
        view = replace(after, positions=tuple(projected[key] for key in sorted(projected)),
                       cash=before.cash + sum((row.amount + row.fee for row in rows), ZERO),
                       isolated_margin=before.isolated_margin + margin_by_symbol.get(symbol, ZERO))
        baseline = replace(item.baseline, snapshot=before)
        results.append(_settle_live_evidence(item.command, baseline, item.observation, item.execution, view,
                       rows, (batch_hash,), attempted_at=item.attempted_at, native_stop=item.native_stop))
    return tuple(results)
