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

const BIO_MAX_CHARS = 160;
const NAME_MAX_CHARS = 50;

function UpdateProfile() {
    const { t } = useTranslation("update_profile")
    const { data, isSuccess } = useCurrentAccount();
    const { mutate: updateProfile, isPending } = useUpdateProfile();
    const currentName = data.profile.display_name;
    const currentBio = data.profile.bio;

    const schema = z
        .object({
            displayName: z
                .string().trim()
                .min(1, t("name_required_err"))
                .max(NAME_MAX_CHARS, t("name_max_len_err")),
            bio: z
                .string().trim()
                .max(BIO_MAX_CHARS, t("bio_max_len_err")),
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
        reset,
        formState: { errors, isDirty, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: {
            displayName: currentName,
            bio: currentBio,
        },
    });

    const nameValue = watch("displayName") || "";
    const textValue = watch("bio") || "";

    const onSubmit = (data: z.infer<typeof schema>) => {
        if (data.displayName !== currentName && data.bio !== currentBio)
            updateProfile({
                display_name: data.displayName,
                bio: data.bio
            });
        else if (data.displayName !== currentName)
            updateProfile({ display_name: data.displayName });
        else
            updateProfile({bio: data.bio});
        reset(data);
    };
	if (!isSuccess)
	{
		return <strong> temporary fix please protect this route </strong>
	}
    return (
        <>
            <TopHeader title={t("title")} />
            <section tabIndex={0} className="border-inherit">
                <Link to={"avatar"} className="block p-5 pill rounded-none border-b border-inherit">
                    <div className="flex w-full items-center gap-3">
                        <Avatar size={48} />
                        <div className="min-w-0 flex-1">
                            <h3 className="h3">{t("edit_avatar")}</h3>
                        </div>
                        <CaretRight weight="bold" size={12} className="rtl:rotate-180" />
                    </div>
                </Link>
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>
                        <label htmlFor="name" className="label">{t("name")}</label>
                        <input className="input mb-0" dir="auto" {...register("displayName")} type="text" id="name" maxLength={50} autoFocus />
                        <div className="flex">
                            <p className="form-err-msg flex-1">{errors.displayName?.message}</p>
                            <CharCounter len={nameValue.length} max_chars={NAME_MAX_CHARS} />
                        </div>
                        <label htmlFor="bio" className="label">{t("bio")}</label>
                        <textarea id="bio" dir="auto" {...register("bio")} rows={3} maxLength={160} className="input  resize-none"></textarea>
                        <div className="flex">
                            <p className="form-err-msg flex-1">{errors.bio?.message}</p>
                            <CharCounter len={textValue.length} max_chars={BIO_MAX_CHARS} />
                        </div>
                        <div className="flex items-center">
                            <p className="form-err-msg flex-1">{errors.root?.message}</p>
                            <button disabled={!isDirty || !isValid || isPending} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("Save profile")}</button>
                        </div>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateProfile;
