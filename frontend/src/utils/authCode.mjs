export function normalizeAuthCode(value) {
  // Both digit ranges have the decimal value in their low nibble.
  return value.trim().replace(/[\u0660-\u0669\u06f0-\u06f9]/g, digit =>
    String(digit.charCodeAt(0) & 15)).toLowerCase();
}
