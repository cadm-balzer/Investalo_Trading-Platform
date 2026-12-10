#!/usr/bin/env python3
"""Provision private Bitget account services from the host, using pinned images."""
import argparse
import base64
from contextlib import contextmanager
import fcntl
import hashlib
import hmac
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
import tempfile
from uuid import UUID, uuid5

from credential_runtime_setup import private, sha, tls, wire, write

ORIGIN = "https://cockpit.investalo.de"
ISSUER = "https://auth.cockpit.investalo.de"
NAMESPACE = UUID("d1ea3b28-d60d-4fc4-b538-525385748a29")
NATIVE_ID = re.compile(r"[1-9][0-9]{0,19}")
LABEL = "investalo.bitget-managed-account"
USER = 10003
COCKPIT = 10002


def docker(*args, data=None):
    # Never expose psql diagnostics or the environment/arguments of a child.
    done = subprocess.run(("docker", *map(str, args)), input=data, capture_output=True, timeout=45)
    if done.returncode:
        raise RuntimeError("private Docker or database operation failed")
    return done.stdout.decode().strip()


def folder(path, uid=0, gid=0, mode=0o700):
    try:
        path.mkdir(mode=mode)
    except FileExistsError:
        pass
    else:
        os.chown(path, uid, gid, follow_symlinks=False)
        path.chmod(mode)
    meta = path.lstat()
    if (not stat.S_ISDIR(meta.st_mode) or (meta.st_uid, meta.st_gid, stat.S_IMODE(meta.st_mode)) != (uid, gid, mode)):
        raise ValueError("private directory assignment changed")


def verifier(password):
    salt = secrets.token_bytes(16)
    salted = hashlib.pbkdf2_hmac("sha256", password, salt, 4096)
    def encoded(value):
        return base64.b64encode(value).decode("ascii")
    client = hashlib.sha256(hmac.digest(salted, b"Client Key", "sha256")).digest()
    server = hmac.digest(salted, b"Server Key", "sha256")
    return f"SCRAM-SHA-256$4096:{encoded(salt)}${encoded(client)}:{encoded(server)}"


def prepare_tls(directory, host):
    subprocess.run(("openssl", "req", "-new", "-x509", "-newkey", "ec", "-pkeyopt",
        "ec_paramgen_curve:P-256", "-nodes", "-sha256", "-days", "1095", "-subj",
        "/CN=Investalo Managed Bitget", "-addext", "basicConstraints=critical,CA:TRUE",
        "-addext", "keyUsage=critical,keyCertSign,cRLSign", "-keyout", "ca.key", "-out", "ca.crt"),
        check=True, cwd=directory, capture_output=True, timeout=15)
    cert, key = tls(directory, "client", "managed-bitget-client.internal", "clientAuth")
    server_cert, server_key = tls(directory, "server", host, "serverAuth")
    ca = (directory / "ca.crt").read_bytes()
    der = subprocess.check_output(("openssl", "x509", "-in", str(directory / "client.crt"),
                                   "-outform", "DER"), timeout=15)
    return cert, key, server_cert, server_key, ca, der


class Provisioner:
    def __init__(self, settings):
        data = json.loads(private(settings, mode=0o600))
        fields = {"local", "project", "image", "egress_ip", "max_containers"}
        if set(data) != fields or not re.fullmatch(r"[a-z][a-z0-9_-]{1,30}", data["project"]):
            raise ValueError("invalid host settings")
        self.local = Path(data["local"])
        self.project = data["project"]
        self.image = data["image"]
        address = ipaddress.ip_address(data["egress_ip"])
        if (not self.local.is_absolute() or self.local != self.local.resolve()
                or not re.fullmatch(r"sha256:[a-f0-9]{64}", self.image)
                or not address.is_global or type(data["max_containers"]) is not int
                or data["max_containers"] < 1):
            raise ValueError("invalid host settings")
        self.egress_ip = str(address)
        self.max_containers = data["max_containers"]
        self.root = self.local / "bitget-managed-workers"
        self.browser = self.local / "bitget-managed-identities"
        folder(self.root)
        folder(self.browser, mode=0o711)
        for mode in ("demo", "live"):
            folder(self.browser/mode, mode=0o711)
        self.status = self.local/"cockpit-public-data"/"managed-demo"
        folder(self.status, COCKPIT, COCKPIT, 0o750)
        self.ca = self.local / "local_ca_cert"
        if not self.ca.is_file():
            # The Compose secret may use a different host filename.
            mounts = json.loads(docker("inspect", "-f", "{{json .Mounts}}", f"{self.project}-api-1"))
            source, = (entry["Source"] for entry in mounts if entry["Destination"] == "/run/secrets/local_ca_cert")
            self.ca = Path(source)
        if self.ca.is_symlink() or not self.ca.is_file():
            raise ValueError("database CA is unavailable")
        if docker("image", "inspect", "-f", "{{.Id}}", self.image) != self.image:
            raise ValueError("pinned account image is unavailable")

    @contextmanager
    def locked(self):
        fd = os.open(self.root/"reconcile.lock", os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            yield
        finally:
            os.close(fd)

    def query(self, sql):
        return docker("exec", "-i", f"{self.project}-postgres-1", "psql", "-qXAt",
                      "-U", "investalo_admin", "-d", "investalo", "-v", "ON_ERROR_STOP=1",
                      data=sql.encode())

    def personal_actors(self, *, skip_legacy_live=False):
        legacy_filter = """AND NOT EXISTS (SELECT FROM platform.bitget_live_capital b
                  WHERE (b.tenant_id,b.user_id)=(m.tenant_id,m.user_id)
                    AND NOT EXISTS (SELECT FROM platform.bitget_managed_roles r
                        WHERE r.account_id=b.account_id AND r.tenant_id=b.tenant_id AND r.purpose='live_key'))""" if skip_legacy_live else ""
        sql = f"""SELECT m.tenant_id,m.user_id FROM platform.memberships m
            JOIN platform.users u ON u.id=m.user_id
            JOIN platform.user_invitations i ON i.user_id=m.user_id
            WHERE u.active AND m.active AND m.role='owner' AND u.oidc_issuer='{ISSUER}'
              AND (SELECT count(*) FROM platform.memberships x
                  WHERE x.tenant_id=m.tenant_id AND x.active)=1
              {legacy_filter}
            ORDER BY m.tenant_id,m.user_id;"""
        return tuple(tuple(UUID(part) for part in row.split("|")) for row in self.query(sql).splitlines())

    def location(self, mode, tenant, user):
        account = uuid5(NAMESPACE, f"{mode}/{tenant}/{user}")
        return account, self.root / f"{mode}-{account.hex}", self.browser/mode/f"{tenant}.{user}"

    def prepare(self, mode, tenant, user, demo=None):
        account, location, published = self.location(mode, tenant, user)
        if not location.exists():
            # Confirm the target before creating any private files.
            if (tenant,user) not in self.personal_actors():
                raise ValueError("active personal account required")
            # The complete installation is atomically published under a root-owned parent.
            with tempfile.TemporaryDirectory(dir=self.root) as tmp:
                pending = Path(tmp)/"account"
                folder(pending)
                self.materials(pending, mode, tenant, user, account, published, demo)
                pending.rename(location)
        record = json.loads(private(location/"scope"))
        if record != {"mode": mode, "tenant": str(tenant), "user": str(user), "account": str(account), "demo": demo}:
            raise ValueError("managed account scope already exists")
        self.bind(mode, tenant, user, account, location)
        if mode == "demo":
            control_state = self.status/str(account)
            folder(control_state, COCKPIT, COCKPIT, 0o750)
            folder(control_state/"demo-h1-control", COCKPIT, USER, 0o2750)
            folder(control_state/"demo-h1-worker-status", USER, COCKPIT, 0o2750)
        self.service(mode, account, location, "executor")
        if not published.exists():
            with tempfile.TemporaryDirectory(dir=published.parent) as tmp:
                browser = Path(tmp)/"browser"
                folder(browser,COCKPIT,COCKPIT)
                for item in (location/"browser").iterdir():
                    write(browser/item.name,private(item,COCKPIT,limit=16384),COCKPIT)
                browser.rename(published)
        return account

    def materials(self, location, mode, tenant, user, account, published, demo):
        for name, uid in (("executor", USER), ("browser", COCKPIT), ("state", USER), ("worker", USER)):
            folder(location/name, uid, uid)
        signing, kek = secrets.token_bytes(32), secrets.token_bytes(32)
        host = f"bg-{'d' if mode == 'demo' else 'l'}-{account.hex}.cockpit.internal"
        with tempfile.TemporaryDirectory(dir=location) as tmp:
            cert,key,server_cert,server_key,ca,der = prepare_tls(Path(tmp),host)
        common = dict(tenant_id=str(tenant), user_id=str(user), account_id=str(account), egress_ip=self.egress_ip,
                      signing_sha256=sha(signing))
        conf = dict(common, origin=ORIGIN, oidc_issuer=ISSUER, kek_sha256=sha(kek),
                    client_certificate_sha256=sha(der))
        if mode == "demo":
            conf.update(schema="investalo-demo-trading-runtime/1", **demo)
            excluded = [sha((self.local/name).read_bytes().strip()) for name in
                        ("cockpit_session_key", "internal_api_key")]
            browser = dict(schema="investalo-demo-trading-credential-private-identity/1",
                directory=f"/run/bitget-managed-identities/demo/{published.name}", ownerUid=COCKPIT,
                tenantId=str(tenant),userId=str(user),accountId=str(account),origin=ORIGIN,
                oidcIssuer=ISSUER,executorOrigin=f"https://{host}:9443",
                signingSha256=sha(signing),caSha256=sha(ca),certificateSha256=sha(cert),
                privateKeySha256=sha(key),excludedSigningSha256=[*excluded,sha(kek)])
            write(location/"worker"/"intent-key", hmac.digest(signing,b"investalo-demo-h1-intent-signing/1","sha256"),USER)
        else:
            conf.update(schema="investalo-bitget-live-read-runtime/1")
            browser = dict(common,schema="investalo-bitget-live-read-browser/1",
                           ca_sha256=sha(ca),certificate_sha256=sha(cert),private_key_sha256=sha(key))
            folder(location/"orders", USER, USER)
            write(location/"worker"/"journal-key", secrets.token_bytes(32),USER)
            write(location/"worker"/"status-key", secrets.token_bytes(32),USER)
            write(location/"worker"/"database-password", secrets.token_hex(32).encode(),USER)
        for name, value in (("config",wire(conf)),("signing-key",signing),("kek",kek),
                ("database-password",secrets.token_hex(32).encode()),("client-ca",ca),
                ("tls-certificate",server_cert),("tls-private-key",server_key)):
            write(location/"executor"/name,value,USER)
        for name, value in (("config",wire(browser)),("signing-key",signing),("executor-ca",ca),
                            ("client-certificate",cert),("client-private-key",key)):
            write(location/"browser"/name,value,COCKPIT)
        write(location/"scope",wire(dict(mode=mode,tenant=str(tenant),user=str(user),account=str(account),demo=demo)),0)

    def bind(self, mode, tenant, user, account, location):
        roles = (("d","demo","executor"),) if mode=="demo" else (("l","live_key","executor"),("w","live_journal","worker"))
        key_mode, status = ("bitget_demo","ready") if mode=="demo" else ("read_only","disconnected")
        enrollment = "" if mode=="demo" else f"""INSERT INTO platform.bitget_live_capital(tenant_id,user_id,account_id)
            VALUES ('{tenant}','{user}','{account}') ON CONFLICT DO NOTHING;"""
        sql = f"""BEGIN;
        SELECT pg_advisory_xact_lock(1380275026,32);
        DO $$ BEGIN
          IF NOT EXISTS (SELECT FROM platform.users u JOIN platform.memberships m ON u.id=m.user_id
            JOIN platform.user_invitations i ON i.user_id=u.id
            WHERE u.active AND m.active AND m.role='owner' AND u.id='{user}' AND m.tenant_id='{tenant}'
              AND u.oidc_issuer='{ISSUER}' AND 1=(SELECT count(*) FROM platform.memberships x
                  WHERE x.tenant_id=m.tenant_id AND x.active))
          THEN RAISE EXCEPTION 'inactive managed actor'; END IF;
          IF '{mode}'='live' AND EXISTS (SELECT FROM platform.bitget_live_capital
              WHERE tenant_id='{tenant}' AND user_id='{user}' AND account_id<>'{account}')
          THEN RAISE EXCEPTION 'existing live account'; END IF;
          INSERT INTO platform.accounts(tenant_id,id,name,broker,mode,currency,status)
            VALUES ('{tenant}','{account}','Bitget {mode}','bitget','{key_mode}','USDT','{status}')
            ON CONFLICT DO NOTHING;
          IF NOT EXISTS (SELECT FROM platform.accounts WHERE tenant_id='{tenant}' AND id='{account}'
              AND mode='{key_mode}' AND broker='bitget' AND currency='USDT')
          THEN RAISE EXCEPTION 'managed account changed'; END IF;
          {enrollment}
        END $$;
        """
        for prefix, purpose, folder_name in roles:
            role = f"investalo_bg_{prefix}_{account.hex}"
            password = private(location/folder_name/"database-password",USER)
            sql += f"""DO $$ BEGIN
            IF EXISTS (SELECT FROM pg_roles WHERE rolname='{role}') THEN
                IF NOT EXISTS (SELECT FROM platform.bitget_managed_roles r
                    JOIN platform.credential_role_bindings b USING (database_role,tenant_id,user_id)
                    WHERE r.database_role='{role}' AND r.tenant_id='{tenant}' AND r.user_id='{user}'
                      AND r.account_id='{account}' AND r.purpose='{purpose}')
                THEN RAISE EXCEPTION 'managed role already in use'; END IF;
            ELSE
                CREATE ROLE {role} LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
                    PASSWORD '{verifier(password)}';
                GRANT investalo_credentials_worker TO {role};
                GRANT CONNECT ON DATABASE investalo TO {role};
                INSERT INTO platform.credential_role_bindings VALUES ('{role}','{tenant}','{user}');
                INSERT INTO platform.bitget_managed_roles VALUES ('{role}','{tenant}','{user}','{account}','{purpose}');
            END IF;
            END $$;
            """
        self.query(sql+"COMMIT;")

    def active(self, mode, tenant, user, account):
        table = "demo_credential_connections" if mode=="demo" else "credential_connections"
        condition = ("profile='bitget-classic-demo-trading-secret/1' AND credential_revision=1" if mode=="demo"
                     else "connection_mode='real_futures_trading'")
        row = self.query(f"""SELECT connection_id,storage_version FROM platform.{table}
            WHERE tenant_id='{tenant}' AND user_id='{user}' AND platform_account_id='{account}'
              AND status='active' AND {condition};""")
        if not row:
            return None
        connection, storage = row.split("|")
        return str(UUID(connection)), int(storage)

    def start_worker(self, mode, tenant, user, account, location):
        active = self.active(mode,tenant,user,account)
        if active is None:
            return
        if mode == "demo":
            control = self.status/str(account)/"demo-h1-control"/f"{tenant}.{account}.json"
            if not control.exists():
                return
            setup = location/"worker"/"config"
            value = wire(dict(schema="investalo-demo-h1-worker/1",connection_id=active[0],
                storage_version=active[1],intent_key_sha256=sha(private(location/"worker"/"intent-key",USER)),
                approved_unknown_native=True))
            if not setup.exists():
                write(setup,value,USER)
            if private(setup,USER)!=value:
                raise ValueError("demo worker credential binding changed")
        elif not (location/"worker"/"minimum-receipt").exists():
            result = self.service("live",account,location,"initialize")
            receipt = json.loads(result)
            if set(receipt)!={"sequence","digest"} or receipt["sequence"]!=1 or not re.fullmatch(r"[a-f0-9]{64}",receipt["digest"]):
                raise ValueError("unconfirmed original live receipt")
            write(location/"worker"/"minimum-receipt",wire(receipt),USER)
        self.service(mode,account,location,"worker")

    def service(self, mode, account, location, kind):
        demo = mode=="demo"
        runtime = "demo_trading_runtime" if demo else "bitget_live_read_runtime"
        args = ["--bitget-demo-trading" if demo else "--bitget-live-read"]
        env = ["BITGET_MANAGED_WORKER=1"]
        mounts = [(location/"executor", "/run/demo-trading-executor" if demo else "/run/bitget-live-read-executor","ro"),
                  (self.ca,"/run/secrets/local_ca_cert","ro")]
        service_prefix = f"bg-{'d' if demo else 'l'}-{account.hex}"
        alias = f"{service_prefix}.cockpit.internal"
        networks = [self.project+"_database"]
        if kind=="executor":
            networks.extend((self.project+("_demo_trading_egress" if demo else "_bitget_live_read_egress"),
                             self.project+("_demo_trading_private" if demo else "_bitget_live_read_private")))
            env.append("DEMO_ACCOUNT_SYNC_ENABLED=1" if demo else "BITGET_LIVE_FUTURES_KEY_SETUP=1")
        elif demo:
            control = self.status/str(account)
            runtime,args = "demo_h1_runtime",["--bitget-demo-h1-worker"]
            env.append("DEMO_H1_WORKER_ENABLED=1")
            networks.append(self.project+"_demo_h1_egress")
            mounts.extend(((location/"state","/app/demo-h1-state","rw"),
                (location/"worker","/run/demo-h1-worker","ro"),
                (control/"demo-h1-control","/run/demo-h1-control","ro"),
                (control/"demo-h1-worker-status","/app/demo-h1-status","rw")))
        else:
            runtime,args = "bitget_live_h1_runtime",["--init-managed-order-journal" if kind=="initialize"
                                                     else "--bitget-live-h1-orders"]
            env.extend(("BITGET_LIVE_H1_OBSERVER=1","BITGET_LIVE_FIRST_ORDER_EXECUTOR=1","BITGET_LIVE_START_READER=1"))
            if kind!="initialize":
                networks.append(self.project+"_bitget_live_read_egress")
            mounts.extend(((location/"state","/run/bitget-live-h1-state","rw"),
                (location/"worker","/run/bitget-live-order-config","ro"),
                (location/"worker"/"status-key","/run/bitget-live-h1-status-key","ro"),
                (location/"orders","/run/bitget-live-order-state","rw")))
        name = f"{service_prefix}-{kind}"
        command = ["python","-m",f"investalo_credential_store.{runtime}",*args]
        limits = ("96m",".25") if kind=="executor" else ("192m",".5") if demo else ("112m",".35")
        options = ["--user","10003:10003","--group-add","10002","--read-only","--cap-drop","ALL",
                   "--security-opt","no-new-privileges:true","--log-driver","none","--memory",limits[0],"--cpus",limits[1],
                   "--tmpfs","/tmp:rw,noexec,nosuid,nodev,size=16m"]
        for flag in env:
            options.extend(("-e",flag))
        for source,target,access in mounts:
            options.extend(("--mount",f"type=bind,source={source},target={target}"+(",readonly" if access=="ro" else "")))
        if kind=="initialize":
            if self.container(name.replace("-initialize","-worker")) is not None:
                raise ValueError("existing live worker has no external receipt")
            # No broker egress network is connected during genesis.
            return docker("run","--rm","--network",networks[0],*options,self.image,*command)
        current = self.container(name)
        if current is None:
            names = docker("ps","-a","--filter",f"label={LABEL}","--format","{{.Names}}").splitlines()
            # An idle credential executor reserves room for its future worker.
            reserved = 2 * sum(name.endswith("-executor") for name in names)
            if len(names) >= self.max_containers or (kind == "executor" and reserved + 2 > self.max_containers):
                raise RuntimeError("managed account capacity reached")
            docker("create","--name",name,"--label",f"{LABEL}={account}","--restart","unless-stopped",
                   "--network",networks[0],*options,self.image,*command)
            current = self.container(name)
        actual_mounts = {(m["Source"],m["Destination"],m["RW"]) for m in current["Mounts"]}
        expected_mounts = {(str(path),dst,access=="rw") for path,dst,access in mounts}
        if (actual_mounts!=expected_mounts or current["Config"]["Labels"].get(LABEL)!=str(account) or current["Image"]!=self.image
                or current["Config"]["Cmd"]!=command or current["Config"]["User"]!="10003:10003"
                or current["HostConfig"]["PortBindings"] or not current["HostConfig"]["ReadonlyRootfs"]):
            raise ValueError("managed container identity changed")
        attached = current["NetworkSettings"]["Networks"]
        if networks[0] not in attached or not set(attached)<=set(networks):
            raise ValueError("managed container network changed")
        for extra in networks[1:]:
            if extra not in attached:
                docker("network","connect",*(("--alias",alias) if kind=="executor" and extra==networks[-1] else ()),extra,name)
        if not current["State"]["Running"]:
            docker("start",name)

    def container(self, name):
        if name not in docker("ps","-a","--filter",f"name=^/{name}$","--format","{{.Names}}").splitlines():
            return None
        entry, = json.loads(docker("inspect",name))
        return entry

    def reconcile(self):
        count=0
        for tenant,user in self.personal_actors(skip_legacy_live=True):
            try:
                account=self.prepare("live",tenant,user)
                self.start_worker("live",tenant,user,account,self.location("live",tenant,user)[1])
            except (ValueError, RuntimeError, OSError, subprocess.SubprocessError):
                count+=1
        for location in self.root.glob("demo-*"):
            try:
                record=json.loads(private(location/"scope"))
                tenant,user=UUID(record["tenant"]),UUID(record["user"])
                account=self.prepare("demo",tenant,user,record["demo"])
                self.start_worker("demo",tenant,user,account,location)
            except (ValueError, RuntimeError, OSError, subprocess.SubprocessError):
                count+=1
        return count


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings",required=True,type=Path)
    commands=parser.add_subparsers(dest="action",required=True)
    commands.add_parser("reconcile")
    demo=commands.add_parser("assign-demo")
    demo.add_argument("--tenant",required=True,type=UUID)
    demo.add_argument("--user",required=True,type=UUID)
    demo.add_argument("--broker-uid",required=True)
    demo.add_argument("--parent-uid",required=True)
    demo.add_argument("--without-ip-binding",action="store_true")
    demo.add_argument("--created-in-demo-mode",required=True,action="store_true")
    args=parser.parse_args()
    os.umask(0o077)
    try:
        if os.geteuid()!=0:
            raise ValueError("host provisioner requires root")
        instance=Provisioner(args.settings)
        with instance.locked():
            if args.action=="assign-demo":
                if not NATIVE_ID.fullmatch(args.broker_uid) or args.parent_uid!="0" and not NATIVE_ID.fullmatch(args.parent_uid):
                    raise ValueError("invalid Demo identity")
                details=dict(broker_uid=args.broker_uid,parent_uid=args.parent_uid,
                    ip_binding="unavailable_in_demo" if args.without_ip_binding else "single_ip",
                    created_in_bitget_demo_mode=True)
                instance.prepare("demo",args.tenant,args.user,details)
                print("Managed Demo account assigned.")
            else:
                failures=instance.reconcile()
                print(f"Managed Bitget reconciliation ended with {failures} account errors.")
                return int(bool(failures))
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError):
        print("Managed Bitget provisioning failed. Check the private host configuration.",file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
