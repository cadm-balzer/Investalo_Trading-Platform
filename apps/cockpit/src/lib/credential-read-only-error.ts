export const READ_ONLY_PERMISSIONS_REQUIRED = "read_only_permissions_required";
export const READ_ONLY_PERMISSIONS_MESSAGE =
  "Verwende für den Echtgeld-Lesezugang einen separaten Futures-Schlüssel mit „Read-only“ (Nur Lesen). Lade den Kontostand neu und beginne die Einrichtung mit diesem Schlüssel erneut.";

export class ReadOnlyPermissionsRequired extends Error {
  constructor() { super(READ_ONLY_PERMISSIONS_REQUIRED); }
}

export function isReadOnlyPermissionsError(value: unknown): boolean {
  return !!value && typeof value === "object" && Reflect.ownKeys(value).length === 1 &&
    Object.getOwnPropertyDescriptor(value, "error")?.value === READ_ONLY_PERMISSIONS_REQUIRED;
}
