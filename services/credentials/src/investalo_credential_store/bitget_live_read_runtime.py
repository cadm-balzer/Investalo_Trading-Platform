"""Private only, for one configured pilot's distinct Bitget Classic read key."""
from contextlib import contextmanager
import hashlib
import json
import os
import re
import ssl
import sys
import time
from uuid import UUID

import psycopg

from investalo_bitget.models import address
from investalo_bitget.transport import HTTPSReadTransport
from investalo_credentials import KEKRing

from .bitget_worker_scope import worker_role
from .client import CONTEXT_SQL, ROLE_SQL, _row
from .development_runtime import _checked_file, _invalid_constant, _object, _read
from .models import StoreContext
from .passkey_onboarding import PasskeyBitgetOnboarding
from .passkey_request_assertion import LIVE_FUTURES_KEY_MODE, PasskeyRequestVerifier
from .private_asgi import create_private_asgi_server
from .private_http import CredentialHTTPApplication

ROOT = "/run/bitget-live-read-executor"
LOGIN = "investalo_bitget_live_read"
KEY_VERSION = "bitget-live-read-v1"
PG_CA = "/run/secrets/local_ca_cert"
FIELDS = frozenset((
    "schema", "tenant_id", "user_id", "account_id", "egress_ip",
    "origin", "oidc_issuer", "signing_sha256", "kek_sha256", "client_certificate_sha256",
))


def _configuration(raw):
    value = json.loads(raw, object_pairs_hook=_object, parse_constant=_invalid_constant)
    if set(value) != FIELDS or value["schema"] != "investalo-bitget-live-read-runtime/1":
        raise ValueError()
    for key in ("tenant_id", "user_id", "account_id"):
        parsed = UUID(value[key])
        if str(parsed) != value[key]:
            raise ValueError()
        value[key] = parsed
    for name in ("signing_sha256", "kek_sha256", "client_certificate_sha256"):
        if not re.fullmatch("[0-9a-f]{64}", value[name]):
            raise ValueError()
    if value["signing_sha256"] == value["kek_sha256"]:
        raise ValueError()
    return value


def create_application():
    if os.geteuid() != 10003 or any(name.startswith("PG") for name in os.environ):
        raise ValueError()
    raw = _read(ROOT + "/config", limit=4096)
    config = _configuration(raw)
    tenant, user, account = config["tenant_id"], config["user_id"], config["account_id"]
    egress_ip = address(config["egress_ip"])
    key_mode = LIVE_FUTURES_KEY_MODE if os.getenv("BITGET_LIVE_FUTURES_KEY_SETUP") == "1" else None
    login = worker_role("l", account, LOGIN)
    context = StoreContext(tenant_id=tenant, user_id=user, expected_login_role=login)

    def pinned(name, fingerprint=None, exact=None):
        value = _read(ROOT + "/" + name, limit=exact or 4096, exact=exact)
        if fingerprint is not None and hashlib.sha256(value).hexdigest() != fingerprint:
            raise ValueError()
        return value

    password = pinned("database-password").decode("ascii")
    if not re.fullmatch("[A-Za-z0-9_-]{64}", password):
        raise ValueError()
    _read(PG_CA, limit=32768, owner=None, mode=0o444)

    def guard():
        if _read(ROOT + "/config", limit=4096) != raw:
            raise ValueError()

    @contextmanager
    def connect():
        guard()
        with psycopg.connect(host="postgres", port=5432, dbname="investalo", user=login,
                password=password, sslmode="verify-full", sslrootcert=PG_CA,
                connect_timeout=3, autocommit=False, gssencmode="disable",
                options="-c statement_timeout=4000 -c lock_timeout=2000") as db:
            yield db

    with connect() as db, db.cursor() as cursor:
        cursor.execute(ROLE_SQL)
        if _row(cursor, 8) != (login, login, False, False, False, False, False, True):
            raise ValueError()
        cursor.execute(CONTEXT_SQL)
        if _row(cursor, 2) != (tenant, user):
            raise ValueError()
        if key_mode is not None:
            cursor.execute("SELECT platform.bitget_live_key_account(%s)", (account,))
            if _row(cursor, 1) != (True,):
                raise ValueError()

    def material():
        guard()
        signing = pinned("signing-key", config["signing_sha256"], 32)
        key = pinned("kek", config["kek_sha256"], 32)
        verifier = PasskeyRequestVerifier(key=signing, oidc_issuer=config["oidc_issuer"],
                                         origin=config["origin"], clock=lambda: int(time.time()), key_mode=key_mode)
        return verifier, KEKRing(((KEY_VERSION, key),), active_version=KEY_VERSION)

    material()
    transport = HTTPSReadTransport(timeout_seconds=3)

    def execute(request_context, action, token, body):
        verifier, keyring = material()
        onboarding = PasskeyBitgetOnboarding(
            context, keyring, connect=connect, verifier=verifier, request_context=request_context,
            transport=transport, expected_egress_ip=egress_ip,
            platform_account_id=account, require_usdt_futures=True, key_mode=key_mode,
        )
        return onboarding.apply(action, token=token, body=body)

    return config, CredentialHTTPApplication(context, execute, enabled=True)


def _tls():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.verify_mode = ssl.CERT_REQUIRED
    ca = _read(ROOT + "/client-ca", limit=32768).decode("ascii")
    context.load_verify_locations(cadata=ca)
    with _checked_file(ROOT + "/tls-certificate", limit=16384) as (cert, _):
        with _checked_file(ROOT + "/tls-private-key", limit=16384) as (key, _):
            context.load_cert_chain(f"/proc/self/fd/{cert}", f"/proc/self/fd/{key}")
    return context


def main(argv=None):
    if (sys.argv[1:] if argv is None else argv) != ["--bitget-live-read"]:
        return 1
    try:
        config, application = create_application()
        server = create_private_asgi_server(
            ("0.0.0.0", 9443), tls_context=_tls(),
            client_certificate_sha256=frozenset((config["client_certificate_sha256"],)),
            application=application, timeout_seconds=16, max_workers=2,
        )
        try:
            server.serve_forever()
        finally:
            server.server_close()
    except KeyboardInterrupt:
        return 0
    except Exception:
        print("Bitget live read service startup rejected.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
