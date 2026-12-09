#!/usr/bin/env python3
"""Prepare private Bitget read materials or bind the prepared pilot account."""
import argparse
import ipaddress
import json
import os
import re
import secrets
import subprocess
import sys
from uuid import UUID, uuid4

from credential_runtime_setup import REPO, private, sha, sql, tls, wire, write

LOCAL = REPO / "infra/local"
ROOT = LOCAL / "bitget-live-read"
LOGIN = "investalo_bitget_live_read"
ORIGIN = "https://cockpit.investalo.de"
ISSUER = "https://auth.cockpit.investalo.de"
HOST = "bitget-live-read-executor.cockpit.internal"


def check_owner(tenant, user):
    return f"""SELECT 1 FROM platform.users u JOIN platform.memberships m ON m.user_id=u.id
      WHERE u.id='{user}' AND m.tenant_id='{tenant}' AND u.active AND m.active AND m.role='owner'
        AND u.oidc_issuer='{ISSUER}'"""


def prepare(args):
    address = ipaddress.ip_address(args.egress_ip)
    if str(address) != args.egress_ip or not address.is_global:
        raise ValueError()
    actor = json.loads(private(LOCAL / "public-preview-identity.json", mode=0o600))
    if actor["issuer"] != ISSUER:
        raise ValueError()
    tenant, user, account = str(UUID(actor["tenant_id"])), str(UUID(actor["user_id"])), str(uuid4())
    if sql(check_owner(tenant, user)) != "1":
        raise ValueError()
    if any(path.is_symlink() for path in (ROOT, *ROOT.parents)):
        raise ValueError()
    ROOT.mkdir(mode=0o711)
    browser, executor, authority = (ROOT / name for name in ("browser", "executor", "authority"))
    for directory, uid in ((browser, 10002), (executor, 10003), (authority, 0)):
        directory.mkdir(mode=0o700)
        os.chown(directory, uid, uid)

    subprocess.run(["openssl", "req", "-new", "-x509", "-newkey", "ec",
        "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-sha256", "-days", "1095",
        "-subj", "/CN=Investalo Bitget Live Read Private CA",
        "-addext", "basicConstraints=critical,CA:TRUE",
        "-addext", "keyUsage=critical,keyCertSign,cRLSign",
        "-keyout", str(authority / "ca.key"), "-out", str(authority / "ca.crt")],
        check=True, capture_output=True, timeout=15)
    cert, key = tls(authority, "client", "cockpit.bitget-live-read.internal", "clientAuth")
    server_cert, server_key = tls(authority, "server", HOST, "serverAuth")
    ca = (authority / "ca.crt").read_bytes()
    der = subprocess.run(["openssl", "x509", "-in", str(authority / "client.crt"), "-outform", "DER"],
                         check=True, capture_output=True, timeout=15).stdout
    for path in authority.iterdir():
        path.chmod(0o400)

    signing, kek = secrets.token_bytes(32), secrets.token_bytes(32)
    scope = dict(tenant_id=tenant, user_id=user, account_id=account, egress_ip=str(address),
                 signing_sha256=sha(signing))
    browser_config = dict(scope, schema="investalo-bitget-live-read-browser/1",
                          ca_sha256=sha(ca), certificate_sha256=sha(cert), private_key_sha256=sha(key))
    executor_config = dict(scope, schema="investalo-bitget-live-read-runtime/1",
                           origin=ORIGIN, oidc_issuer=ISSUER, kek_sha256=sha(kek),
                           client_certificate_sha256=sha(der))
    for name, value in (("config", wire(browser_config)), ("signing-key", signing),
                        ("executor-ca", ca), ("client-certificate", cert), ("client-private-key", key)):
        write(browser / name, value, 10002)
    for name, value in (("config", wire(executor_config)), ("signing-key", signing), ("kek", kek),
                        ("database-password", secrets.token_urlsafe(48).encode()), ("client-ca", ca),
                        ("tls-certificate", server_cert), ("tls-private-key", server_key)):
        write(executor / name, value, 10003)
    write(ROOT / "prepared", b"investalo-bitget-live-read/1\n", 0)
    print("Private Echtgeld-Leseidentität erstellt.")


def bind_account():
    private(ROOT / "prepared")
    config = json.loads(private(ROOT / "executor/config", uid=10003))
    tenant, user, account = (str(UUID(config[field])) for field in ("tenant_id", "user_id", "account_id"))
    password = private(ROOT / "executor/database-password", uid=10003).decode("ascii")
    if not re.fullmatch("[A-Za-z0-9_-]{64}", password):
        raise ValueError()
    expected = "\n".join(f"{path.stem}|{sha(path.read_bytes())}"
                         for path in sorted((REPO / "services/api/migrations").glob("*.sql")))
    if sql("SELECT version,checksum FROM platform.schema_migrations ORDER BY version;") != expected:
        raise ValueError()
    sql(f"""
BEGIN;
SELECT pg_catalog.pg_advisory_xact_lock(1380275026,4);
DO $$
BEGIN
 IF NOT EXISTS ({check_owner(tenant, user)}) THEN RAISE EXCEPTION 'actor'; END IF;
 IF EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname='{LOGIN}') THEN
    IF NOT EXISTS (
        SELECT FROM platform.credential_role_bindings WHERE database_role='{LOGIN}'
          AND tenant_id='{tenant}' AND user_id='{user}'
    ) THEN RAISE EXCEPTION 'existing role'; END IF;
 ELSE
    CREATE ROLE {LOGIN} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
        PASSWORD '{password}';
    GRANT investalo_credentials_worker TO {LOGIN};
    INSERT INTO platform.credential_role_bindings VALUES ('{LOGIN}','{tenant}','{user}');
 END IF;
 IF NOT EXISTS (
     SELECT FROM platform.accounts WHERE tenant_id='{tenant}' AND id='{account}'
 ) THEN
    INSERT INTO platform.accounts(tenant_id,id,name,broker,mode,currency)
        VALUES ('{tenant}','{account}','Bitget Echtgeld','bitget','read_only','USDT');
 ELSIF NOT EXISTS (
     SELECT FROM platform.accounts WHERE tenant_id='{tenant}' AND id='{account}'
       AND broker='bitget' AND mode='read_only' AND currency='USDT'
 ) THEN RAISE EXCEPTION 'existing account'; END IF;
 INSERT INTO platform.bitget_live_capital(tenant_id,user_id,account_id) VALUES ('{tenant}','{user}','{account}')
    ON CONFLICT DO NOTHING;
END $$;
GRANT CONNECT ON DATABASE investalo TO {LOGIN};
COMMIT;
""")
    print("Pilotkonto und Rolle für den Echtgeld-Lesezugang zugeordnet.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--egress-ip")
    parser.add_argument("--bind-account", action="store_true")
    args = parser.parse_args()
    try:
        if os.geteuid() != 0 or not (LOCAL / "READY").is_file():
            raise ValueError()
        if args.bind_account:
            if args.egress_ip:
                raise ValueError()
            bind_account()
        else:
            prepare(args)
    except Exception:
        print("Bitget Echtgeld Einrichtung abgebrochen. Bestehende Dateien wurden erhalten.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
