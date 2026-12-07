#!/usr/bin/env python3
"""Prepare the private Authelia directory and MFA notification configuration."""
import argparse
from getpass import getpass
import json
import os
from pathlib import Path
import re
import stat
import sys
from tempfile import TemporaryDirectory


LOCAL = Path(__file__).resolve().parents[1] / "local"
COCKPIT_UID = 10002
API_UID = 10003
AUTHELIA_UID = 10004


def read_authelia_file(path: Path) -> str:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != AUTHELIA_UID or info.st_nlink != 1
                or stat.S_IMODE(info.st_mode) != 0o400 or not 0 < info.st_size <= 65536):
            raise ValueError("Unexpected pilot identity source")
        return source.read(65537).decode("utf-8")


def pilot_directory(source: str) -> dict:
    match = re.fullmatch(
        r"users:\n  pilot:\n    disabled: false\n    displayname: '([^'\n]+)'\n"
        r'    password: "(\$argon2id\$[A-Za-z0-9+/=,$]+)"\n'
        r"    email: '([^'\n]+)'\n    groups: \['invited'\]\n", source,
    )
    if not match:
        raise ValueError("Unexpected pilot identity format")
    name, password_hash, email = match.groups()
    return {"users": {"pilot": {"disabled": False, "displayname": name, "email": email,
                                "password": password_hash, "groups": ["invited"]}}}


def configuration(source: str, *, host: str, username: str, sender: str, onboarding: bool = True) -> str:
    def replace(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError("Unexpected Authelia configuration")
        source = source.replace(old, new)

    replace("    path: '/config/users.yml'\n    watch: false\n",
            "    path: '/config/invited-identities/users.json'\n    watch: true\n")
    replace("  password_reset:\n    disable: true\n",
            "  password_reset:\n    disable: true\n  password_change:\n    disable: true\n")
    replace("notifier:\n  filesystem:\n    filename: '/var/lib/authelia/notification.txt'\n",
            f"notifier:\n  smtp:\n    address: {json.dumps(f'submissions://{host}:465')}\n"
            f"    username: {json.dumps(username)}\n    sender: {json.dumps(sender)}\n"
            f"    startup_check_address: {json.dumps(sender)}\n"
            f"    tls:\n      server_name: {json.dumps(host)}\n      minimum_version: 'TLS1.2'\n")
    if onboarding:
        replace("  inactivity: '10m'\n", "  inactivity: '1h'\n")
        replace("        client_name: 'Investalo HTTPS Preview'\n",
                "        client_name: 'Investalo Cockpit'\n"
                "        consent_mode: 'pre-configured'\n"
                "        pre_configured_consent_duration: '87600h'\n")
    return source


def write(path: Path, text: str, uid: int, gid: int, mode: int) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as output:
        os.fchown(output.fileno(), uid, gid)
        os.fchmod(output.fileno(), mode)
        output.write(text.encode())
        output.flush()
        os.fsync(output.fileno())


def cockpit_mail(path: Path, *, host: str, username: str, sender: str, password: str) -> None:
    if not password or len(password.encode()) > 1024 or any(ord(char) < 32 or ord(char) == 127 for char in password):
        raise ValueError("Invalid SMTP password")
    write(path, json.dumps({"host": host, "port": 465, "username": username,
                            "sender": sender, "password": password}) + "\n", COCKPIT_UID, COCKPIT_UID, 0o400)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smtp-host", required=True)
    parser.add_argument("--smtp-username", required=True)
    parser.add_argument("--smtp-sender", required=True)
    upgrade = parser.add_mutually_exclusive_group()
    upgrade.add_argument("--prepare-cockpit-mail", action="store_true",
                         help="Use the existing protected SMTP password for Cockpit invitation mail.")
    upgrade.add_argument("--prepare-onboarding", action="store_true",
                         help="Update the existing Authelia configuration for guided onboarding.")
    args = parser.parse_args()
    try:
        existing_setup = args.prepare_cockpit_mail or args.prepare_onboarding
        if (os.geteuid() != 0 or (not existing_setup and not sys.stdin.isatty())
                or not re.fullmatch(r"(?=.{1,253}$)[a-z0-9-]+(?:\.[a-z0-9-]+)+", args.smtp_host)
                or not re.fullmatch(r"[A-Za-z0-9._+%-]{1,128}(?:@[A-Za-z0-9.-]{1,125})?", args.smtp_username)
                or not re.fullmatch(r"[A-Za-z0-9._+%-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", args.smtp_sender)):
            raise ValueError("Invalid setup options")
        local = LOCAL.lstat()
        if not stat.S_ISDIR(local.st_mode) or local.st_uid != 0 or stat.S_IMODE(local.st_mode) != 0o700:
            raise ValueError("Invalid environment")
        root = LOCAL / "user-management"
        options = {"host": args.smtp_host, "username": args.smtp_username, "sender": args.smtp_sender}
        base = read_authelia_file(LOCAL / "authelia-public-preview.yml")
        config = configuration(base, **options)
        if existing_setup:
            existing = root.lstat()
            if (not stat.S_ISDIR(existing.st_mode) or existing.st_uid != 0
                    or stat.S_IMODE(existing.st_mode) != 0o700):
                raise ValueError("Invalid user management directory")
            config_path = root / "authelia.yml"
            current = read_authelia_file(config_path)
            if current not in (config, configuration(base, **options, onboarding=False)):
                raise ValueError("Existing Authelia configuration does not match")
            if args.prepare_onboarding:
                if current != config:
                    with TemporaryDirectory(dir=root) as folder:
                        staged = Path(folder) / "authelia.yml"
                        write(staged, config, AUTHELIA_UID, AUTHELIA_UID, 0o400)
                        os.replace(staged, config_path)
                        directory_fd = os.open(root, os.O_DIRECTORY | os.O_RDONLY)
                        try:
                            os.fsync(directory_fd)
                        finally:
                            os.close(directory_fd)
                print("Authelia-Konfiguration für die Kontoeinrichtung vorbereitet.")
                return 0
            cockpit_mail(root / "cockpit-mail.json", **options, password=read_authelia_file(root / "mfa-smtp-password"))
            print("Geschützte SMTP-Konfiguration für Cockpit-Einladungen vorbereitet.")
            return 0
        if root.exists() or root.is_symlink():
            raise ValueError("Existing configuration")
        users = pilot_directory(read_authelia_file(LOCAL / "users.yml"))
        password = getpass("SMTP-Passwort für Authelia: ")
        if not password or len(password.encode()) > 1024 or any(ord(char) < 32 or ord(char) == 127 for char in password):
            raise ValueError("Invalid SMTP password")
        root.mkdir(mode=0o700)
        identities = root / "identities"
        identities.mkdir(mode=0o700)
        os.chown(identities, API_UID, AUTHELIA_UID)
        os.chmod(identities, 0o2750)
        write(identities / "users.json", json.dumps(users, ensure_ascii=False) + "\n", API_UID, AUTHELIA_UID, 0o640)
        write(root / "authelia.yml", config, AUTHELIA_UID, AUTHELIA_UID, 0o400)
        write(root / "mfa-smtp-password", password, AUTHELIA_UID, AUTHELIA_UID, 0o400)
        cockpit_mail(root / "cockpit-mail.json", **options, password=password)
        print("Geschützte Authelia-Konfiguration und Pilotidentität vorbereitet.")
        return 0
    except (OSError, ValueError, EOFError):
        print("Vorbereitung abgelehnt. Prüfe Eingaben und lokale Dateien.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
