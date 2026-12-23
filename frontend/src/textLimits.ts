export const BIO_MAX_CHARS = 150;
export const POST_MAX_CHARS = 255;

// Count Unicode code points after trimming, as the API does.
export function textLength(value: string)
{
  return Array.from(value.trim()).length;
}
