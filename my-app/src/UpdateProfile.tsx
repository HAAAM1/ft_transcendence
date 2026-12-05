import Avatar from "./Avatar";
import TopHeader from "./TopHeader";
import { Link } from 'react-router-dom';
import { useTranslation } from "react-i18next";
// TODO(migration): The unsuffixed Phosphor export is deprecated; the Icon export is equivalent.
import { CaretRightIcon as CaretRight } from "@phosphor-icons/react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import CharCounter from "./CharCounter";

const BIO_MAX_CHARS = 160;
const NAME_MAX_CHARS = 50;

interface UpdateProfileData {
    name: string;
    bio: string;
}

const onSubmit = (data: UpdateProfileData) => {
    console.log("Valid form data:", data)

    // reset(data); after send to api
};

function UpdateProfile() {
    const { t } = useTranslation("update_profile")
    const currentName = "alex"; // should be fetched from the api
    const currentBio = "Music, science and reading."; // should be fetched from the api

    const schema = z
        .object({
            name: z
                .string().trim()
                .min(1, t("name_required_err"))
                .max(NAME_MAX_CHARS, t("name_max_len_err")),
            bio: z
                .string().trim()
                .max(BIO_MAX_CHARS, t("bio_max_len_err")),
        })
        .refine(
            (data) => data.name !== currentName || data.bio !== currentBio,
            {
                // TODO(migration): Zod 4 renamed the deprecated message option to error.
                error: t("no_changes_err"),
                path: ["root"],
            }
        );

    const {
        register,
        handleSubmit,
        watch,
        reset,
        formState: { errors, isDirty, isValid, isSubmitting },
    } = useForm<UpdateProfileData>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: {
            name: currentName,
            bio: currentBio,
        },
    });

    const nameValue = watch("name") || "";
    const textValue = watch("bio") || "";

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
                        <CaretRight aria-hidden="true" weight="bold" size={12} className="rtl:rotate-180" />
                    </div>
                </Link>
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>
                        <label htmlFor="name" className="label">{t("name")}</label>
                        {/* TODO(migration): React uses the standard maxLength JSX prop;
                        it renders the same maxlength HTML attribute. */}
                        <input className="input mb-0" {...register("name")} type="text" id="name" maxLength={50} autoFocus />
                        <div className="flex">
                            <p className="form-err-msg flex-1">{errors.name?.message}</p>
                            <CharCounter len={nameValue.length} max_chars={NAME_MAX_CHARS} />
                        </div>
                        <label htmlFor="bio" className="label">{t("bio")}</label>
                        <textarea id="bio" {...register("bio")} rows={3} maxLength={160} className="input  resize-none"></textarea>
                        <div className="flex">
                            <p className="form-err-msg flex-1">{errors.bio?.message}</p>
                            <CharCounter len={textValue.length} max_chars={BIO_MAX_CHARS} />
                        </div>
                        <div className="flex items-center">
                            <p className="form-err-msg flex-1">{errors.root?.message}</p>
                            <button disabled={!isDirty || !isValid || isSubmitting} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("Save profile")}</button>
                        </div>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateProfile;
