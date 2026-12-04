import Avatar from "./Avatar";
import TopHeader from "./TopHeader";
import { Link } from 'react-router-dom';
import { useTranslation } from "react-i18next";
import { CaretRight } from "@phosphor-icons/react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import CharCounter from "./CharCounter";

const BIO_MAX_CHARS = 160;
const NAME_MAX_CHARS = 50;

const onSubmit = (data) => {
    console.log("Valid form data:", data)
};

function UpdateProfile() {
    const { t } = useTranslation("update_profile")
    const schema = z
        .object({
            name: z
                .string().trim()
                .min(1, t("name_required_err"))
                .max(NAME_MAX_CHARS, t("name_max_len_err")),
            bio: z
                .string()
                .max(BIO_MAX_CHARS, t("bio_max_len_err"))
                .optional(),
        })

    const {
        register,
        handleSubmit,
        watch,
        formState: { errors },
    } = useForm({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    const nameValue = watch("name") || "";
    const textValue = watch("bio") || "";


    return (
        <>
            <TopHeader title={"Update profile"} />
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
                        <label htmlFor="name" className="label">Name</label>
                        <input className="input mb-0" defaultValue="Old name" {...register("name")} type="text" id="name" maxlength="50" autoFocus />
                        <div className="flex">
                            <p className="form-err-msg flex-1">{errors.name?.message}</p>
                            <CharCounter len={nameValue.length} max_chars={NAME_MAX_CHARS} />
                        </div>
                        <label htmlFor="bio" className="label">Bio</label>
                        <textarea id="bio" defaultValue="Old bio" {...register("bio")} rows="3" maxlength="160" className="input  resize-none"></textarea>
                        <div className="flex">
                            <p className="form-err-msg flex-1">{errors.bio?.message}</p>
                            <CharCounter len={textValue.length} max_chars={BIO_MAX_CHARS} />
                        </div>
                        <button disabled={!nameValue || errors.name || errors.bio} className="btn w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("Save profile")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateProfile;