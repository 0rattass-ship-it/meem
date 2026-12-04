const FULL_NAME_PART = /^[\p{L}]+$/u;

// Phone keyboards may insert invisible direction marks, tatweel or diacritics; strip them so the same name always matches.
export function cleanFullName(value: string): string {
  return value
    .normalize("NFC")
    .replace(/[\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF\u0640]/g, "")
    .replace(/[\u064B-\u065F\u0670]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

export function isThreePartName(value: string): boolean {
  const normalized = cleanFullName(value);
  if (!normalized) return false;

  const parts = normalized.split(" ");
  return parts.length === 3 && parts.every((part) => FULL_NAME_PART.test(part));
}
