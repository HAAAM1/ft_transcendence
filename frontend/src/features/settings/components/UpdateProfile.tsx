import Avatar from "../../../components/ui/Avatar";
import TopHeader from "../../../components/layout/TopHeader";
import { Link } from 'react-router';
import { useTranslation } from "react-i18next";
import { CaretRightIcon as CaretRight } from "@phosphor-icons/react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import CharCounter from "../../../components/ui/CharCounter";
import { useUpdateProfile } from "../../../hooks/profile";
import { useCurrentAccount } from "../../../hooks/accounts";
import { BIO_MAX_CHARS, NAME_MAX_CHARS, textLength } from "../../../textLimits";

function UpdateProfile() {
    const { t } = useTranslation(["update_profile", "translation"])
    const { data } = useCurrentAccount();
    const { mutate: updateProfile, isPending, error, reset } = useUpdateProfile();
    const currentName = data?.profile?.display_name ?? "";
    const currentBio = data?.profile?.bio ?? "";

    const schema = z
        .object({
            displayName: z
                .string().trim().refine(value => !value.includes("\0"), t("translation:null_character"))
                .min(1, t("name_required_err"))
                .refine(value => textLength(value) <= NAME_MAX_CHARS, t("name_max_len_err")),
            bio: z
                .string().trim().refine(value => !value.includes("\0"), t("translation:null_character"))
                .refine(value => textLength(value) <= BIO_MAX_CHARS, t("bio_max_len_err", { max: BIO_MAX_CHARS })),
        })
        .refine(
            (data) => data.displayName !== currentName || data.bio !== currentBio,
            {
                error: t("no_changes_err"),
                path: ["root"],
            }
        );

    const {
        register,
        handleSubmit,
        watch,
        formState: { errors, isDirty, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        values: {
            displayName: currentName,
            bio: currentBio,
        },
    });

    const nameValue = watch("displayName") || "";
    const textValue = watch("bio") || "";

    const onSubmit = (data: z.infer<typeof schema>) => {
        updateProfile({
            ...(data.displayName !== currentName && { display_name: data.displayName }),
            ...(data.bio !== currentBio && { bio: data.bio || null }),
        });
    };
    return (
        <>
            <TopHeader title={t("title")} isSettings={true} />
            <section tabIndex={0} className="border-inherit">
                <Link to={"avatar"} className="block p-5 pill rounded-none border-b border-inherit">
                    <div className="flex w-full items-center gap-3">
                        <Avatar size={48} src={data?.profile?.avatar_url} />
                        <div className="min-w-0 flex-1">
                            <h3 className="h3">{t("edit_avatar")}</h3>
                        </div>
                        <CaretRight weight="bold" size={12} className="rtl:rotate-180" />
                    </div>
                </Link>
                <div className="p-5">
                    <form onChange={() => { if (error) reset(); }} className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>
                        <label htmlFor="name" className="label">{t("name")}</label>
                        <input readOnly={isPending} className="input mb-0" dir="auto" {...register("displayName")} type="text" id="name" autoFocus />
                        <div className="flex">
                            <p role="alert" className="err-msg flex-1">{errors.displayName?.message}</p>
                            <CharCounter len={textLength(nameValue)} max_chars={NAME_MAX_CHARS} />
                        </div>
                        <label htmlFor="bio" className="label">{t("bio")}</label>
                        <textarea readOnly={isPending} id="bio" dir="auto" {...register("bio")} rows={3} aria-invalid={!!errors.bio} className="input  resize-none"></textarea>
                        <div className="flex">
                            <p role="alert" className="err-msg flex-1">{errors.bio?.message}</p>
                            <CharCounter len={textLength(textValue)} max_chars={BIO_MAX_CHARS} />
                        </div>
                        <div className="flex items-center">
                            <p role="alert" className="err-msg flex-1">{errors.root?.message || (error && t("save_error"))}</p>
                            <button disabled={!isDirty || !isValid || isPending} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save")}</button>
                        </div>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateProfile;
