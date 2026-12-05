import TopHeader from "./TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

interface UpdateEmailData {
    password: string;
    email: string;
}

const onSubmit = (data: UpdateEmailData) => {
    console.log("Valid form data:", data)
    // reset(data); after send to api
};

function UpdateEmail() {
    const { t } = useTranslation("update_email")
    const currentEmail = "alex.morgan@westbridge.school"; // should be fetched from the api
    const schema = z
        .object({
            password: z
                .string()
                .min(1, t("password_required_err")),
            email: z
                .string().trim().toLowerCase()
                .min(1, t("email_required_err"))
                // TODO(migration): Zod 4 deprecates string().email(); this keeps validation after transforms.
                .refine((email) => z.email().safeParse(email).success, {
                    error: t("email_invalid_err"),
                })
                .refine(
                    (newEmail) => newEmail !== currentEmail.toLowerCase(),
                    // TODO(migration): Zod 4 renamed the deprecated message option to error.
                    { error: t("same_email_err") }
                ),
        })

    const {
        register,
        reset,
        handleSubmit,
        formState: { errors, dirtyFields, isValid, isSubmitting },
    } = useForm<UpdateEmailData>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: {
            password: "",
            email: currentEmail
        },
    });

    const isEmailDirty = Boolean(dirtyFields.email);

    return (
        <>
            <TopHeader title={t("title")} />
            <section tabIndex={0} className="border-inherit">
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>
                        <label htmlFor="password" className="label">{t("password")}</label>
                        <input className="input" {...register("password")} type="password" id="password" autoFocus />
                        <p className="form-err-msg">{errors.password?.message}</p>
                        <label htmlFor="email" className="label">{t("email")}</label>
                        <input className="input" {...register("email")} type="text" id="email" autoFocus />
                        <p className="form-err-msg">{errors.email?.message}</p>
                        <button disabled={!isEmailDirty || !isValid || isSubmitting} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save_email")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateEmail;
