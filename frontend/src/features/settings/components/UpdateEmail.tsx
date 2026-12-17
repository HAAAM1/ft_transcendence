import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useCurrentAccount, useUpdateEmail } from "../../../hooks/accounts";

function UpdateEmail() {
    const { t } = useTranslation("update_email")
    const { data, isSuccess: ThereisAccount } = useCurrentAccount();
    const { mutate: updateEmail, isPending, isSuccess } = useUpdateEmail();

    const currentEmail = data.email;
    const schema = z
        .object({
            password: z
                .string()
                .min(1, t("password_required_err")),
            email: z
                .string().trim().toLowerCase()
                .min(1, t("email_required_err"))
                .check(z.email({ error: t("email_invalid_err") }))
                .refine(
                    (newEmail) => newEmail !== currentEmail.toLowerCase(),
                    { error: t("same_email_err") }
                ),
        })

    const {
        register,
        reset,
        handleSubmit,
        formState: { errors, dirtyFields, isValid, isSubmitting },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: {
            password: "",
            email: currentEmail
        },
    });

    const onSubmit = (data: z.infer<typeof schema>) => {
        updateEmail(data);
        reset(data);
    };

    const isEmailDirty = Boolean(dirtyFields.email);
    if (isPending) {
        return <strong> loading</strong>

    }
    if (!ThereisAccount) {
        return <strong> error</strong>
    }
    return (
        <>
            <TopHeader title={t("title")} />
            <section tabIndex={0} className="border-inherit">
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>

                        <label htmlFor="email" className="label">{t("email")}</label>
                        <input dir="auto" className="input" {...register("email")} type="text" id="email" autoFocus />
                        <p className="form-err-msg">{errors.email?.message}</p>
                        <label htmlFor="password" className="label">{t("password")}</label>
                        <input dir="auto" className="input" {...register("password")} type="password" id="password" autoFocus />
                        <p className="form-err-msg">{errors.password?.message}</p>
                        <button disabled={!isEmailDirty || !isValid || isPending} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save_email")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdateEmail;
