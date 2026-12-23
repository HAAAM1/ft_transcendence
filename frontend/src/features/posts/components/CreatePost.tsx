import { useEffect, useRef } from "react";
import UploadProgress from "../../../components/ui/UploadProgress";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslation } from "react-i18next";
import { PlusIcon as Plus, XIcon as X } from "@phosphor-icons/react";
import CharCounter from "../../../components/ui/CharCounter";
import { useCreatePost } from "../../../hooks/posts";
import { imageFiles, POST_TYPES, uploadError } from "../../../uploads";
import { POST_MAX_CHARS, textLength } from "../../../textLimits";

interface CreatePostProps {
    onClosePopUp: () => void;
    onCreated: (postId: number) => void;
}

function CreatePost({ onClosePopUp, onCreated }: CreatePostProps) {
    const { t } = useTranslation(["create_post", "uploads", "translation"]);
    const { mutate: createPost, isPending, uploadProgress, error, reset: clearError } = useCreatePost();

    const schema = z
        .object({
            document: imageFiles(t).optional(),
            text: z
                .string().trim().refine(value => !value.includes("\0"), t("translation:null_character"))
                .refine(value => textLength(value) <= POST_MAX_CHARS, t("content_max_len_err", { max: POST_MAX_CHARS }))
        })
        .refine(
            (data) => {
                const hasFile = data.document && data.document.length > 0;
                const hasText = data.text && data.text.length > 0;
                return hasFile || hasText;
            }
        );

    const {
        register,
        handleSubmit,
        watch,
        resetField,
        formState: { errors, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const textValue = watch("text") || "";
    const watchedFiles = watch("document");
    const hasFile = Boolean(watchedFiles && watchedFiles.length > 0);
    const selectedFile = watchedFiles?.[0];

    const fileError = errors.document?.message;
    const previewRef = useRef<HTMLImageElement>(null);

    useEffect(() => {
        const image = previewRef.current;
        if (!image || !selectedFile) return;
        const url = URL.createObjectURL(selectedFile);
        image.src = url;
        return () => URL.revokeObjectURL(url);
    }, [selectedFile, fileError]);

    const handleRemove = () => {
        clearError();
        resetField('document');
    };

    const onSubmit = (data: z.infer<typeof schema>) => {
        createPost({ content: data.text || undefined, file: data.document?.[0] },
            {
                onSuccess: ({ data: post }) => onCreated(post.id),
            }
        );

    };

    return (
        <div className="flex w-full h-screen justify-center fixed top-0 inset-s-0 z-11 bg-overlay">
            <div className="flex w-full h-full fixed sm:top-20 justify-center sm:px-5">
                <div className="flex flex-col p-5 h-full overflow-y-auto max-w-150 sm:h-fit sm:max-h-[calc(100dvh-6rem)] w-full top-0 bg-light-bg dark:bg-dark-bg sm:rounded-3xl">
                    <button onClick={onClosePopUp} className="self-end pill p-3">
                        <X size={18} weight="bold" />
                    </button>
                    <form onSubmit={handleSubmit(onSubmit)} onChange={() => { if (error) clearError(); }}>
                        <div className="pt-2">
                            <textarea
                                {...register("text")} readOnly={isPending} aria-invalid={!!errors.text} placeholder={t("placeholder")} className="field-sizing-content \
                        resize-none max-h-60 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate" ></textarea>
                            {errors.text && <p role="alert" className="err-msg">{errors.text.message}</p>}
                            <CharCounter len={textLength(textValue)} max_chars={POST_MAX_CHARS} isSubtle={false} />
                        </div>
                        {selectedFile && (
                            <div className="relative mx-auto mt-3 w-fit max-w-full">
                                {!fileError ? (
                                    <img
                                        ref={previewRef}
                                        alt={selectedFile.name}
                                        className="max-h-[35dvh] max-w-full rounded-xl"
                                    />
                                ) : (
                                    <p role="alert" className="err-msg flex min-h-12 items-center pe-12">{fileError}</p>
                                )}
                                <button
                                    type="button"
                                    aria-label={t("remove_media")}
                                    disabled={isPending}
                                    onClick={handleRemove}
                                    className="absolute inset-e-2 top-2 grid size-8 cursor-pointer place-items-center rounded-full bg-black/70 text-white hover:bg-black/90"
                                >
                                    <X size={16} weight="bold" />
                                </button>
                            </div>
                        )}
                        {error && <p role="alert" className="err-msg">{t(uploadError(error, "publish_error"))}</p>}
                        {uploadProgress !== null && (
                            <UploadProgress
                                progress={uploadProgress}
                                label={uploadProgress === 100 ? t("publishing") : t("uploading")}
                            />
                        )}
                        <div className="flex justify-between items-center pt-2 text-sm">
                            <div>
                                <label htmlFor="document" className="btn-outline flex items-center" >
                                    <Plus size={15} weight="bold" className="me-1" />
                                    <span>{t("add_media")}</span>
                                    <input type="file" id="document" disabled={isPending} accept={POST_TYPES.join(",")} {...register("document")} className="sr-only" />
                                </label>
                            </div>
                            <button type="submit" disabled={!isValid || (textValue.length === 0 && !hasFile) || isPending} className="btn py-2 disabled:opacity-50">{t("post_action")}</button>
                        </div>
                        <p className="info">{t("file_criteria")}</p>
                    </form>
                </div>
            </div>
        </div>
    );
}

export default CreatePost;
