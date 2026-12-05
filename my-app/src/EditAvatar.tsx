import Avatar from "./Avatar";
import TopHeader from "./TopHeader";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslation } from "react-i18next";

const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
const ACCEPTED_TYPES = ["image/jpeg", "image/png"];



function EditAvatar() {
    const {t}  = useTranslation("edit_avatar")
    const schema = z
    .object({
        file: z
            .instanceof(FileList)
            .refine(
                (files) => files && files.length > 0,
               t("select_error")
            )
            .refine(
                (files) => ACCEPTED_TYPES.includes(files[0]?.type),
                t("type_file_avatar_error")
            )
            .refine(
                (files) => files[0]?.size <= MAX_FILE_SIZE,
                t("size_error")
            )
    });
    const {
        register,
        handleSubmit,
        watch,
        formState: { errors },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const onSubmit = (data: z.infer<typeof schema>) => {
        console.log("Submitted:", {
            file: data.file?.[0] || null,
            // TODO(migration): The existing implementation reads a field that is
            // not defined by this form schema. Preserved intentionally.
            text: (data as typeof data & { text?: string }).text || "",
        });
    };

    const watchedFiles = watch("file");
    const hasFile = Boolean(watchedFiles && watchedFiles.length > 0);

    return (
        <>
            <TopHeader title={"Edit avatar"} />
            <section className="p-4 flex flex-col text-sm border-b border-inherit">
                <form onSubmit={handleSubmit(onSubmit)} className="border-inherit">
                    <div className="flex items-center mb-4 sm:mb-0">
                        <Avatar size={100} />
                        <div className="flex flex-col items-start ms-4">
                            <label htmlFor="file" className="btn-outline" >
                                <span>{t("choose_file")}</span>
                                <input type="file" accept="image/png, image/jpeg" {...register("file")} id="file" className="sr-only" />
                            </label>
                            {(errors.file && <p className="err-msg mb-0">{errors.file.message}</p>) || <p className="info text-ink-gray dark:text-ink-slate">JPG or PNG, up to 5 MB.</p>}
                        </div>
                    </div>
                    <div className="flex items-center justify-end w-full border-inherit">
                        <button type="button" className="flex-1 sm:flex-none pill border-2 border-inherit font-bold me-2">{t("cancel")}</button>
                        {/* TODO(migration): Existing code passes a FieldError object
                        as disabled when validation fails. Preserved intentionally. */}
                        <button type="submit" disabled={(!hasFile || errors.file) as unknown as boolean} className="flex-1 sm:flex-none btn py-2 disabled:opacity-50">{t("save")}</button>
                    </div>
                </form>
            </section>
        </>
    );
}

export default EditAvatar;
