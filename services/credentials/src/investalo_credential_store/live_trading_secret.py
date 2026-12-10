"""Separate AEAD and scoped Bitget proof for the future live trading key."""
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from uuid import UUID

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from investalo_bitget import AccountBinding, Credentials, OwnerContext, parse
from investalo_bitget.futures_live_order import LiveOrderReadCredential, LiveOrderScope, LiveTradingCredential, canonical
from investalo_bitget.models import READ_AUTHORITIES, ProductType, address, uid
from investalo_bitget.signing import FUTURES_PATH, INFO_PATH, SignedReadRequest
from investalo_credentials import Envelope, KEKRing, SecretPayload
from investalo_credentials.core import KEY_BYTES, NONCE_BYTES

from .bitget_payload import decode_credentials, encode_credentials
from .models import OpenedCredential

SCHEMA = "bitget-classic-live-trading-secret/1"
FUTURES_WRITE = frozenset(("coow", "cpow"))
ALLOWED = FUTURES_WRITE | READ_AUTHORITIES


class LiveTradingSecretRejected(ValueError):
    def __init__(self):
        super().__init__("live_trading_secret_rejected")


def _permissions(value):
    if (type(value) not in (list, tuple) or not 2 <= len(value) <= len(ALLOWED)
            or any(type(item) is not str or item not in ALLOWED for item in value)
            or len(set(value)) != len(value) or not FUTURES_WRITE.issubset(value)):
        raise LiveTradingSecretRejected()
    return tuple(sorted(value))


@dataclass(frozen=True, repr=False)
class LiveTradingSpec:
    scope: LiveOrderScope
    readonly_connection_id: str
    readonly_revision: int
    trading_revision: int
    egress_ip: str
    permissions: tuple[str, ...]
    proof_sha256: str
    api_key_sha256: str

    def __post_init__(self):
        if (type(self.scope) is not LiveOrderScope
                or str(UUID(self.readonly_connection_id)) != self.readonly_connection_id
                or self.readonly_connection_id == self.scope.trading_connection_id
                or any(type(revision) is not int or not 1 <= revision <= 10**15
                       for revision in (self.readonly_revision, self.trading_revision))
                or address(self.egress_ip) != self.egress_ip
                or _permissions(self.permissions) != self.permissions
                or any(type(value) is not str or len(value) != 64
                       or any(character not in "0123456789abcdef" for character in value)
                       for value in (self.proof_sha256, self.api_key_sha256))):
            raise LiveTradingSecretRejected()

    def record(self):
        return {"schema": SCHEMA, **asdict(self)}


def _key_id(credentials):
    return hashlib.sha256(credentials._api_key.encode("ascii")).hexdigest()


def _aad(spec, kek_id=None):
    if type(spec) is not LiveTradingSpec:
        raise LiveTradingSecretRejected()
    value = spec.record()
    value["domain"] = ("investalo.bitget-live-trading.payload" if kek_id is None
                       else "investalo.bitget-live-trading.dek-wrap")
    if kek_id is not None:
        value["kek_id"] = kek_id
    return canonical(value)


def _readonly(scope, active_readonly):
    if type(scope) is not LiveOrderScope or type(active_readonly) is not OpenedCredential:
        raise ValueError()
    read = active_readonly.snapshot.binding
    if ((str(read.tenant_id), str(read.user_id), str(read.platform_account_id),
         read.broker_uid, read.parent_uid) !=
        (scope.tenant_id, scope.user_id, scope.account_id, scope.broker_uid, scope.parent_uid)
            or read.connection_mode != "real_read_only"
            or str(read.connection_id) == scope.trading_connection_id):
        raise ValueError()
    return read, decode_credentials(active_readonly.payload)


def live_order_read_lease(*, scope, active_readonly, expires_at):
    try:
        _, credentials = _readonly(scope, active_readonly)
        return LiveOrderReadCredential(scope, credentials, expires_at)
    except Exception:
        raise LiveTradingSecretRejected() from None


def verify_live_trading_key(
    *, scope, active_readonly, credentials, egress_ip, transport, trading_revision, clock,
):
    """Verify actual same-account access and restricted Futures permission via GET."""
    try:
        read, readonly_key = _readonly(scope, active_readonly)
        if type(credentials) is not Credentials or hmac.compare_digest(credentials._api_key, readonly_key._api_key):
            raise ValueError()
        owner = OwnerContext(read.tenant_id, read.user_id)
        binding = AccountBinding(owner, read.broker_uid, read.parent_uid, expected_egress_ip=egress_ip)
        start = clock()
        epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
        timestamps = []
        for path, params in ((INFO_PATH, ()), (FUTURES_PATH, (("productType", "USDT-FUTURES"),))):
            now = clock()
            if not timedelta(0) <= now - start < timedelta(seconds=5):
                raise ValueError()
            reply = transport(SignedReadRequest(credentials, path, params, (now - epoch) // timedelta(milliseconds=1)))
            raw, at = parse.envelope(reply)
            if not start - timedelta(seconds=1) <= at <= clock() + timedelta(seconds=1):
                raise ValueError()
            timestamps.append((at, hashlib.sha256(reply.body).hexdigest()))
            if path == INFO_PATH:
                if (type(raw) is not dict or {"permType", "permissions", "uid", "accountMode", "accountType"} & raw.keys()
                        or uid(raw.get("userId")) != binding.expected_uid
                        or type(raw.get("ips")) is not str or address(raw["ips"]) != binding.expected_egress_ip):
                    raise ValueError()
                parent = None if raw.get("parentId") is None else uid(raw["parentId"], parent=True)
                if parent != binding.expected_parent_id:
                    raise ValueError()
                permissions = _permissions(raw.get("authorities"))
            else:
                wallet, _ = parse.futures_accounts(reply, ProductType.USDT)
                if len(wallet) != 1 or wallet[0].account_equity is None or wallet[0].available is None:
                    raise ValueError()
        if not timedelta(0) <= clock() - min(start, *(row[0] for row in timestamps)) < timedelta(seconds=5):
            raise ValueError()
        proof = hashlib.sha256(canonical(tuple(row[1] for row in timestamps))).hexdigest()
        return LiveTradingSpec(scope, str(read.connection_id), read.credential_revision, trading_revision,
                               binding.expected_egress_ip, permissions, proof, _key_id(credentials))
    except Exception:
        raise LiveTradingSecretRejected() from None


def seal_live_trading_key(credentials, spec, keyring):
    try:
        if (type(keyring) is not KEKRing or type(spec) is not LiveTradingSpec
                or type(credentials) is not Credentials or _key_id(credentials) != spec.api_key_sha256):
            raise ValueError()
        payload = encode_credentials(credentials)
        dek = secrets.token_bytes(KEY_BYTES)
        nonce, wrap_nonce = secrets.token_bytes(NONCE_BYTES), secrets.token_bytes(NONCE_BYTES)
        active = keyring.active_version
        return Envelope(kek_id=active, payload_nonce=nonce, wrap_nonce=wrap_nonce,
                        wrapped_dek=AESGCM(keyring._key(active)).encrypt(wrap_nonce, dek, _aad(spec, active)),
                        ciphertext=AESGCM(dek).encrypt(nonce, payload.reveal(), _aad(spec)))
    except Exception:
        raise LiveTradingSecretRejected() from None


def open_live_trading_key(envelope, spec, keyring, *, expires_at):
    try:
        if type(envelope) is not Envelope or type(keyring) is not KEKRing:
            raise ValueError()
        dek = AESGCM(keyring._key(envelope.kek_id)).decrypt(
            envelope.wrap_nonce, envelope.wrapped_dek, _aad(spec, envelope.kek_id))
        payload = AESGCM(dek).decrypt(envelope.payload_nonce, envelope.ciphertext, _aad(spec))
        credentials = decode_credentials(SecretPayload(payload))
        if _key_id(credentials) != spec.api_key_sha256:
            raise ValueError()
        return LiveTradingCredential(spec.scope, spec.trading_revision, credentials, expires_at)
    except Exception:
        raise LiveTradingSecretRejected() from None
