export const READ_ONLY_PERMISSIONS_REQUIRED = "read_only_permissions_required";
export const READ_ONLY_PERMISSIONS_MESSAGE =
  "Bitget hat die Schlüsselrechte abgelehnt. Verwende einen separaten Futures-Schlüssel mit „Read-only“ (Nur Lesen), lade den Kontostand neu und beginne die Einrichtung erneut.";

export class ReadOnlyPermissionsRequired extends Error {
  constructor() { super(READ_ONLY_PERMISSIONS_REQUIRED); }
}

export function isReadOnlyPermissionsError(value: unknown): boolean {
  return !!value && typeof value === "object" && Reflect.ownKeys(value).length === 1 &&
    Object.getOwnPropertyDescriptor(value, "error")?.value === READ_ONLY_PERMISSIONS_REQUIRED;
}
