import { useEffect, useRef } from "react";
import Avatar from "../../../components/ui/Avatar";
import TopHeader from "../../../components/layout/TopHeader";
import UploadProgress from "../../../components/ui/UploadProgress";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslation } from "react-i18next";
import { useUpdateAvatar } from "../../../hooks/profile";
import { useCurrentAccount } from "../../../hooks/accounts";

const MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
const ACCEPTED_TYPES = ["image/jpeg", "image/png"];

function AvatarPreview({ file }: { file: File }) {
    const image = useRef<HTMLImageElement>(null);

    useEffect(() => {
        const url = URL.createObjectURL(file);
        if (image.current) image.current.src = url;
        return () => URL.revokeObjectURL(url);
    }, [file]);

    return <img ref={image} alt="avatar" className="size-25 shrink-0 rounded-full object-cover" />;
}

function EditAvatar() {
    const {t}  = useTranslation("edit_avatar")
    const { data: account } = useCurrentAccount();
    const { mutate: updateAvatar, isPending, uploadProgress } = useUpdateAvatar();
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
        reset,
        formState: { errors, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const onSubmit = (data: z.infer<typeof schema>) => {
        updateAvatar({ data: { avatar: data.file[0] } }, { onSuccess: () => reset() });
    };

    const file = watch("file")?.[0];

    return (
        <>
            <TopHeader title={"Edit avatar"} isSettings={true} />
            <section className="p-4 flex flex-col text-sm border-b border-inherit">
                <form onSubmit={handleSubmit(onSubmit)} className="border-inherit">
                    <div className="flex items-center mb-4 sm:mb-0">
                        {file && isValid ? (
                            <AvatarPreview file={file} />
                        ) : (
                            <Avatar size={100} src={account?.profile?.avatar_url ?? undefined} />
                        )}
                        <div className="flex flex-col items-start ms-4">
                            <label htmlFor="file" className="btn-outline" >
                                <span>{t("choose_file")}</span>
                                <input type="file" disabled={isPending} accept="image/png, image/jpeg" {...register("file")} id="file" className="sr-only" />
                            </label>
                            {(errors.file && <p className="err-msg mb-0">{errors.file.message}</p>) || <p className="info text-ink-gray dark:text-ink-slate">JPG or PNG, up to 5 MB.</p>}
                        </div>
                    </div>
                    {uploadProgress !== null && (
                        <UploadProgress
                            progress={uploadProgress}
                            label={uploadProgress === 100 ? t("saving") : t("uploading")}
                        />
                    )}
                    <div className="flex items-center justify-end w-full border-inherit">
                        <button type="button" onClick={() => reset()} disabled={isPending} className="flex-1 sm:flex-none pill border-2 border-inherit font-bold me-2">{t("cancel")}</button>
                        <button type="submit" disabled={!file || !isValid || isPending} className="flex-1 sm:flex-none btn py-2 disabled:opacity-50">{t("save")}</button>
                    </div>
                </form>
            </section>
        </>
    );
}

export default EditAvatar;
