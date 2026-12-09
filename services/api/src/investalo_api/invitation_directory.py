"""Maintain the private Authelia JSON directory with atomic replacement."""
import json
import os
from pathlib import Path
import re
import stat
import tempfile


MAX_DIRECTORY_BYTES = 1024 * 1024
USERNAME = re.compile(r"invite-([a-f0-9]{32})", re.ASCII)


class EmailInUse(ValueError):
    pass


def read_identities(directory: Path) -> dict:
    parent = directory.lstat()
    if (not stat.S_ISDIR(parent.st_mode) or parent.st_uid != os.geteuid()
            or stat.S_IMODE(parent.st_mode) != 0o2750):
        raise ValueError("Invalid identity directory")
    path = directory / "users.json"
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != parent.st_uid
                or info.st_gid != parent.st_gid or info.st_nlink != 1
                or stat.S_IMODE(info.st_mode) != 0o640 or info.st_size > MAX_DIRECTORY_BYTES):
            raise ValueError("Invalid identity file")
        document = json.loads(source.read(MAX_DIRECTORY_BYTES + 1))
    if not isinstance(document, dict) or set(document) != {"users"} or not isinstance(document["users"], dict):
        raise ValueError("Invalid identity file")
    return document


def assert_email_available(document: dict, email: str, username: str | None = None) -> None:
    for name, account in document["users"].items():
        if not isinstance(account, dict) or not isinstance(account.get("email"), str):
            raise ValueError("Invalid identity file")
        if name != username and account["email"].lower() == email.lower():
            raise EmailInUse("Email already registered")


def install_identity(directory: Path, account: dict, password_hash: str) -> None:
    username = account["username"]
    if not USERNAME.fullmatch(username):
        raise ValueError("Invalid invitation identity")
    document = read_identities(directory)
    assert_email_available(document, account["email"], username)
    document["users"][username] = {
        "disabled": False, "displayname": account["name"], "email": account["email"],
        "password": password_hash, "groups": [],
    }
    write_identities(directory, document)


def write_identities(directory: Path, document: dict) -> None:
    path = directory / "users.json"
    contents = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode()
    if len(contents) > MAX_DIRECTORY_BYTES:
        raise ValueError("Identity file capacity reached")
    with tempfile.NamedTemporaryFile(dir=directory, prefix=".users-", delete=False) as output:
        temporary = Path(output.name)
        try:
            os.fchmod(output.fileno(), 0o640)
            output.write(contents)
            output.flush()
            os.fsync(output.fileno())
            os.replace(temporary, path)
            directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        finally:
            temporary.unlink(missing_ok=True)
