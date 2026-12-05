import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslation } from "react-i18next";
// TODO(migration): Phosphor's unsuffixed exports are deprecated; aliases preserve existing names.
import { PlusIcon as Plus, XIcon as X } from "@phosphor-icons/react";


const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
const ACCEPTED_TYPES = ["image/jpeg", "image/png"];
const MAX_CHARS = 280;

interface CreatePostProps {
    onClosePopUp: () => void;
}

function CreatePost({ onClosePopUp }: CreatePostProps) {
    const { t } = useTranslation("create_post")

    const schema = z
        .object({
            document: z
                .instanceof(FileList)
                .optional()
                .refine(
                    (files) => !files || files.length === 0 || ACCEPTED_TYPES.includes(files[0]?.type),
                    t("file_type_err")
                )
                .refine(
                    (files) => !files || files.length === 0 || files[0]?.size <= MAX_FILE_SIZE,
                    t("file_size_err")
                ),
            text: z
                .string().trim()
                .max(MAX_CHARS)
                .optional(),
        })
        .refine(
            (data) => {
                const hasFile = data.document && data.document.length > 0;
                const hasText = data.text && data.text.trim().length > 0;
                return hasFile || hasText;
            }
        );

    const {
        register,
        handleSubmit,
        watch,
        resetField,
        formState: { errors, isValid, isSubmitting },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const textValue = watch("text") || "";
    const watchedFiles = watch("document");
    const hasFile = Boolean(watchedFiles && watchedFiles.length > 0);
    const selectedFile = watchedFiles?.[0];

    const handleRemove = () => {
        resetField('document');
    };

    const onSubmit = (data: z.infer<typeof schema>) => {
        console.log("Submitted:", {
            file: data.document?.[0] || null,
            text: data.text || "",
        });
    };

    return (
        <div className="flex w-full h-screen justify-center fixed top-0 left-0 z-11 bg-black/30">
            <div className="flex w-full h-full fixed sm:top-20 justify-center sm:px-5">
                <div className="flex flex-col p-5 h-full max-w-150 sm:h-fit w-full top-0 bg-light-bg dark:bg-dark-bg sm:rounded-3xl">
                    <button onClick={onClosePopUp} className="self-end pill p-3">
                        <X size={15} weight="bold" />
                    </button>
                    <form onSubmit={handleSubmit(onSubmit)}>
                        <div className="pt-2">
                            <textarea
                                {...register("text")}
                                placeholder={t("placeholder")} className="field-sizing-content
                        resize-none max-h-60 w-full focus:outline-none placeholder-ink-gray placeholder:text-lg dark:placeholder-ink-slate" ></textarea>
                            <div className="font-bold text-end">
                                <span className={`${textValue.length > MAX_CHARS ? "text-ink-red" : ""}`}>{textValue.length}</span>
                                <span> / {MAX_CHARS}</span>
                            </div>
                        </div>
                        <div className="flex justify-between items-center pt-2 text-sm">
                            <div>
                                <label htmlFor="document" className="btn-outline flex items-center" >
                                    <Plus size={15} weight="bold" className="me-1" />
                                    <span>{t("add_media")}</span>
                                    <input type="file" id="document" {...register("document")} className="sr-only" /> {/* add accept attr */}
                                </label>
                            </div>
                            <button type="submit" disabled={!isValid || (textValue.length === 0 && !hasFile) || isSubmitting} className={"btn py-2 disabled:opacity-50"}>{t("post_action")}</button>
                        </div>
                        {(errors.document && <p className="err-msg">{errors.document.message}</p>) || <p className="info">{t("file_criteria")}</p>}
                        {selectedFile && (
                            <div className="flex mt-1">
                                <button type="button" onClick={handleRemove} className="pill p-1 px-2 me-1">
                                    <X size={15} weight="bold" />
                                </button>
                                <span>{selectedFile.name}</span>
                            </div>
                        )}
                    </form>
                </div>
            </div>
        </div>
    );
}

export default CreatePost;
