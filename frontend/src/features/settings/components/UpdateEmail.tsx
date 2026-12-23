import { PASSWORD_MIN_CHARS } from "../../../textLimits";
import { errorDetail } from "../../../api";
import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useCurrentAccount, useUpdateEmail } from "../../../hooks/accounts";

function UpdateEmail() {
    const { t } = useTranslation(["update_email", "settings", "signup"])
    const { data } = useCurrentAccount();

    const currentEmail = data?.email ?? "";
    const schema = z
        .object({
            password: z
                .string()
                .min(1, t("password_required_err"))
                .refine(value => Array.from(value).length >= PASSWORD_MIN_CHARS, t("signup:password_min_len_err"))
                .refine(value => Array.from(value).length <= 128, t("signup:password_max_len_err")),
            email: z
                .string().trim().toLowerCase()
                .min(1, t("email_required_err"))
                .max(255, t("email_invalid_err"))
                .check(z.email({ error: t("email_invalid_err") }))
                .refine(
                    (newEmail) => newEmail !== currentEmail.toLowerCase(),
                    { error: t("same_email_err") }
                ),
        })

    const {
        register,
        handleSubmit,
        setError,
        formState: { errors, dirtyFields, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        values: {
            password: "",
            email: currentEmail
        },
    });

    const { mutate: updateEmail, isPending } = useUpdateEmail(error => {
        const detail = errorDetail(error);
        if (detail === "Email already registered" || detail === "Invalid email") {
            setError("email", { message: t(detail === "Invalid email" ? "email_invalid_err" : "signup:email_taken") }, { shouldFocus: true });
            return;
        }
        if (detail === "password") {
            setError("password", { message: t("incorrect_password") }, { shouldFocus: true });
            return;
        }
        setError("root", { message: t("settings:action_error") });
    });

    const onSubmit = (data: z.infer<typeof schema>) => {
        updateEmail(data);
    };

    const isEmailDirty = Boolean(dirtyFields.email);
    return (
        <>
            <TopHeader title={t("title")} isSettings={true} />
            <section tabIndex={0} className="border-inherit">
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>

                        <label htmlFor="email" className="label">{t("email")}</label>
                        <input readOnly={isPending} dir="auto" className="input" {...register("email")} type="text" id="email" autoFocus />
                        <p role="alert" className="err-msg">{errors.email?.message}</p>
                        <label htmlFor="password" className="label">{t("password")}</label>
                        <input readOnly={isPending} dir="auto" className="input" {...register("password")} type="password" id="password" />
                        <p role="alert" className="err-msg">{errors.password?.message}</p>
                        {errors.root && <p role="alert" className="err-msg">{errors.root.message}</p>}
                        <button disabled={!isEmailDirty || !isValid || isPending} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save_email")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateEmail;
