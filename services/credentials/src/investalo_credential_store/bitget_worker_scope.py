"""Role names follow the account bound by the private host installation."""
import os
from uuid import UUID


def worker_role(prefix, account, legacy):
    if os.environ.get("BITGET_MANAGED_WORKER") != "1":
        return legacy
    if prefix not in ("d", "l", "w") or type(account) is not UUID:
        raise ValueError("managed Bitget account scope required")
    return f"investalo_bg_{prefix}_{account.hex}"
