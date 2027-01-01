import { useEffect, useRef } from "react";
import { ImageIcon, XIcon } from "@phosphor-icons/react";
import { imageFiles, POST_TYPES, uploadError } from "../../../uploads";
import UploadProgress from "../../../components/ui/UploadProgress";
import { useForm, useWatch } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";
import Avatar from "../../../components/ui/Avatar";
import CharCounter from "../../../components/ui/CharCounter";
import { useCurrentAccount } from "../../../hooks/accounts";
import { useCreateComment } from "../../../hooks/comments";
import { useMyProfilePath } from "../../../hooks/profile";
import { POST_MAX_CHARS, textLength } from "../../../textLimits";

interface CreatePostCommentProps {
  postId: number;
  autoFocus?: boolean;
}

function CreatePostComment({ postId, autoFocus = false }: CreatePostCommentProps)
{
  const { t } = useTranslation(["comments", "create_post", "uploads", "translation"]);
  const { mutate, isPending, uploadProgress, error: sendError, reset: clearError } = useCreateComment(postId);
  const { data } = useCurrentAccount();
  const myProfilePath = useMyProfilePath();

  const schema = z.object({
    text: z.string().trim().refine(value => !value.includes("\0"), t("translation:null_character")).refine(value => textLength(value) <= POST_MAX_CHARS, t("create_post:content_max_len_err", { max: POST_MAX_CHARS })),
    document: imageFiles(t).optional(),
  }).refine(data => data.text.length > 0 || !!data.document?.length);

  const {
    register,
    handleSubmit,
    control,
    reset,
    resetField,
    formState: { errors, isValid },
  } = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    mode: "onChange",
    defaultValues: { text: "" },
  });

  const commentText = useWatch({ control, name: "text" }) || "";

  const error = errors.document?.message;
  const file = useWatch({ control, name: "document" })?.[0];
  const preview = useRef<HTMLImageElement>(null);

  useEffect(() =>
  {
    if (!file || !preview.current)
    {
      return;
    }
    const url = URL.createObjectURL(file);
    preview.current.src = url;
    return () => URL.revokeObjectURL(url);
  }, [file, error]);

  const onSubmit = (data: z.infer<typeof schema>) =>
  {
    if (isPending)
    {
      return;
    }
    const comment = { content: data.text || undefined, file: data.document?.[0] };
    mutate(comment, { onSuccess: () => reset() });
  };

  return (
    <form onChange={() =>
    {
      if (sendError)
      {
        clearError();
      }
    }} onSubmit={handleSubmit(onSubmit)} className="flex gap-3 border-b border-inherit p-3">
      <Link to={myProfilePath} className="shrink-0">
        <Avatar src={data?.profile?.avatar_url} />
      </Link>
      <div className="min-w-0 flex-1 space-y-2">
        <textarea
          {...register("text")}
          autoFocus={autoFocus}
          readOnly={isPending}
          aria-label={t("placeholder")}
          placeholder={t("placeholder")}
          aria-invalid={!!errors.text}
          className="field-sizing-content max-h-30 w-full resize-none py-2 text-lg placeholder-ink-gray focus:outline-none dark:placeholder-ink-slate"
        />
        {errors.text && <p role="alert" className="err-msg">{errors.text.message}</p>}
        {(file || error) && (
          <div className="relative w-fit max-w-full">
            {file && !error && <img ref={preview} alt={file.name} className="max-h-[35dvh] max-w-full rounded-xl" />}
            {error && <p role="alert" className="err-msg flex min-h-12 items-center pe-12">{error}</p>}
            <button
              type="button"
              aria-label={t("create_post:remove_media")}
              disabled={isPending}
              onClick={() =>
              {
                clearError(); resetField("document");
              }}
              className="absolute inset-e-2 top-2 grid size-8 cursor-pointer place-items-center rounded-full bg-black/70 text-white hover:bg-black/90"
            >
              <XIcon size={16} weight="bold" />
            </button>
          </div>
        )}
        {sendError && <p role="alert" className="err-msg">{t(uploadError(sendError, "reply_error"))}</p>}
        {uploadProgress !== null && (
          <UploadProgress progress={uploadProgress}
            label={uploadProgress === 100 ? t("sending") : t("create_post:uploading")} />
        )}
        <div className="flex flex-wrap items-center gap-2">
          <label className="pill me-auto p-2 text-primary focus-within:ring-2" title={t("create_post:file_criteria")}>
            <ImageIcon size={22} />
            <input
              type="file"
              accept={POST_TYPES.join(",")}
              aria-label={t("create_post:add_media")}
              className="sr-only"
              disabled={isPending}
              {...register("document")}
            />
          </label>
          <CharCounter len={textLength(commentText)} max_chars={POST_MAX_CHARS} isSubtle={false} />
          <button type="submit" disabled={!isValid || isPending} className="btn py-2 disabled:opacity-50">{t("reply")}</button>
        </div>
      </div>
    </form>
  );
}

export default CreatePostComment;
