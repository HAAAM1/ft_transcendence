export const PASSWORD_MIN_CHARS = 8;
export const PASSWORD_PATTERN = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[^A-Za-z0-9\s]).*$/;
export const NAME_MAX_CHARS = 50;
export const BIO_MAX_CHARS = 150;
export const POST_MAX_CHARS = 255;

// Count Unicode code points after trimming, as the API does.
export function textLength(value: string)
{
  return Array.from(value.trim()).length;
}
