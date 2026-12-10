"""Create-only private provisioning files and fixed Compose database access."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import subprocess

REPO = Path(__file__).resolve().parents[2]


def sha(value):
    return hashlib.sha256(value).hexdigest()


def private(path, uid=0, limit=8192, mode=0o400):
    # Reject symlinks in every component; setup files are original, private,
    # single-link regular files. Never print their content on failure.
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise ValueError()
    metadata = path.lstat()
    if (not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != uid
            or stat.S_IMODE(metadata.st_mode) != mode or metadata.st_nlink != 1
            or not 1 <= metadata.st_size <= limit):
        raise ValueError()
    return path.read_bytes()


def write(path, value, uid):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o400)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(value)
        stream.flush()
        os.fsync(stream.fileno())
        os.fchown(stream.fileno(), uid, uid)


def wire(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def sql(command):
    result = subprocess.run(["bash", str(REPO / "infra/scripts/compose.sh"),
        "exec", "-T", "postgres", "psql", "--no-psqlrc", "--username", "investalo_admin",
        "--dbname", "investalo", "--tuples-only", "--no-align", "--set", "ON_ERROR_STOP=1"],
        input=command, text=True, capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError()
    return result.stdout.strip()


def tls(directory, name, hostname, purpose):
    def openssl(*args):
        subprocess.run(["openssl", *args], cwd=directory, check=True,
                       capture_output=True, timeout=15)
    openssl("genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-out", name + ".key")
    openssl("req", "-new", "-key", name + ".key", "-subj", "/CN=" + hostname, "-out", name + ".csr")
    (directory / (name + ".ext")).write_text(
        "basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\n"
        "extendedKeyUsage=" + purpose + "\nsubjectAltName=DNS:" + hostname + "\n")
    openssl("x509", "-req", "-in", name + ".csr", "-CA", "ca.crt", "-CAkey", "ca.key",
            "-set_serial", str(secrets.randbits(128) or 1), "-days", "365", "-sha256",
            "-extfile", name + ".ext", "-out", name + ".crt")
    return (directory / (name + ".crt")).read_bytes(), (directory / (name + ".key")).read_bytes()
