"""Trading-capable key custody through the pilot's passkey-locked database path."""
from uuid import UUID

from investalo_credentials import AADBinding, dump_envelope, open_envelope, seal

from .client import COLUMNS, CredentialStore, _row, _versions
from .models import ErrorCode, StoreRejected
from .passkey_request_assertion import LIVE_FUTURES_KEY_MODE

READ = f"SELECT {COLUMNS} FROM platform.bitget_live_futures_key_read(%s,%s)"
WRITE = "platform.bitget_live_futures_key_write(%s,%s,%s,%s,%s,%s,%s,%s::jsonb)"


class FuturesCredentialStore(CredentialStore):
    __slots__ = ("_account",)

    def __init__(self, context, keyring, *, connect, account):
        super().__init__(context, keyring, connect=connect)
        if type(account) is not UUID:
            raise StoreRejected(ErrorCode.INVALID_CONTEXT)
        self._account = account

    def _read(self, cursor, connection_id):
        cursor.execute(READ, (self._account, connection_id))
        snapshot = self._snapshot(cursor, connection_id)
        if snapshot.binding.platform_account_id != self._account:
            raise StoreRejected(ErrorCode.ACCESS_DENIED)
        return snapshot

    def worker_context(self):
        with self._session() as cursor:
            cursor.execute("SELECT * FROM platform.bitget_live_worker_context(%s)", (self._account,))
            return _row(cursor, 6)

    def worker_start(self):
        with self._session() as cursor:
            cursor.execute("SELECT platform.bitget_live_worker_start(%s)", (self._account,))
            return _row(cursor, 1)[0]

    def worker_continuous_start(self):
        with self._session() as cursor:
            cursor.execute("SELECT platform.bitget_live_continuous_worker_start(%s)", (self._account,))
            return _row(cursor, 1)[0]

    def worker_first_order(self):
        with self._session() as cursor:
            cursor.execute("SELECT platform.bitget_live_worker_first_order(%s)", (self._account,))
            return _row(cursor, 1)[0]

    def _save(self, cursor, action, binding, old_revision, old_storage, payload):
        if (binding.connection_mode != LIVE_FUTURES_KEY_MODE
                or (binding.tenant_id, binding.user_id, binding.platform_account_id) !=
                   (self._context.tenant_id, self._context.user_id, self._account)):
            raise StoreRejected(ErrorCode.ACCESS_DENIED)
        encrypted = seal(payload, binding, self._keyring)
        cursor.execute(f"SELECT {COLUMNS} FROM {WRITE}", (
            action, self._account, binding.connection_id, old_revision, old_storage, binding.broker_uid,
            binding.parent_uid, dump_envelope(encrypted),
        ))
        saved = self._snapshot(cursor, binding.connection_id)
        self._verify_written(saved, binding, 1 if old_storage is None else old_storage + 1, encrypted)
        return saved

    def register(self, binding, payload):
        if binding.credential_revision != 1:
            raise StoreRejected(ErrorCode.INVALID_RECORD)
        with self._session() as cursor:
            return self._save(cursor, "register", binding, None, None, payload)

    def replace(self, connection_id, *, expected_revision, expected_storage, payload):
        self._connection_id(connection_id)
        _versions(expected_revision, expected_storage)
        with self._session() as cursor:
            current = self._read(cursor, connection_id)
            self._expected(current, expected_revision, expected_storage)
            old = current.binding
            open_envelope(current.envelope, old, self._keyring)
            updated = AADBinding(
                tenant_id=old.tenant_id, user_id=old.user_id, platform_account_id=old.platform_account_id,
                connection_id=old.connection_id, broker_uid=old.broker_uid, parent_uid=old.parent_uid,
                credential_revision=expected_revision + 1, connection_mode=LIVE_FUTURES_KEY_MODE,
            )
            return self._save(cursor, "replace", updated, expected_revision, expected_storage, payload)

    def revoke(self, connection_id, *, expected_revision, expected_storage):
        self._connection_id(connection_id)
        _versions(expected_revision, expected_storage)
        with self._session() as cursor:
            cursor.execute(f"SELECT connection_id,credential_revision,storage_version,status FROM {WRITE}", (
                "revoke", self._account, connection_id, expected_revision, expected_storage, None, None, None,
            ))
            if _row(cursor, 4) != (connection_id, expected_revision, expected_storage + 1, "revoked"):
                raise StoreRejected(ErrorCode.INVALID_RECORD)
            return expected_storage + 1
