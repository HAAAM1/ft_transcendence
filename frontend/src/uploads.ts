import { z } from "zod";
import type { TFunction } from "i18next";
import { errorDetail } from "./api";

export const MAX_FILE_SIZE = 10 * 1024 * 1024;
export const AVATAR_TYPES = ["image/jpeg", "image/png", "image/webp"];
export const POST_TYPES = [...AVATAR_TYPES, "image/gif"];

export function imageFiles(t: TFunction, avatar = false)
{
  const types = avatar ? AVATAR_TYPES : POST_TYPES;
  return z.instanceof(FileList).superRefine((files, ctx) =>
  {
    const file = files[0];
    if (!file)
    {
      if (avatar)
      {
        ctx.addIssue({ code: "custom", message: t("uploads:select_image") });
      }
      return;
    }
    if (!types.includes(file.type))
    {
      ctx.addIssue({ code: "custom", message: t(avatar ? "uploads:avatar_types" : "uploads:post_types") });
    }
    else if (!file.size || file.size > MAX_FILE_SIZE)
    {
      ctx.addIssue({ code: "custom", message: t(file.size ? "uploads:too_large" : "uploads:invalid_image") });
    }
  });
}

export function uploadError(error: unknown, fallback: string)
{
  switch (errorDetail(error))
  {
    case "Image exceeds 10 MiB":
      return "uploads:too_large";
    case "Image has too many pixels":
      return "uploads:pixels";
    case "Animation is too large":
      return "uploads:animation";
    case "Use a static PNG, JPEG, or WebP image":
      return "uploads:avatar_types";
    case "Invalid or unsupported image":
      return "uploads:invalid_image";
    default:
      return fallback;
  }
}
