import FormHeader from "./FormHeader";
import FormSwitch from "./FormSwitch";
import GoogleSignIn from "./GoogleSignIn";
import SeparatorLine from "./SeparatorLine";
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { useTranslation } from "react-i18next";

function SignUp() {
    const { t } = useTranslation("signup")
    const schema = z.object({
        name: z
            .string().trim()
            .min(1, t("name_required_err"))
            .max(50, t("name_max_len_err")),
        email: z
            .string().trim().toLowerCase()
            .min(1, t("email_required_err"))
            // TODO(migration): Zod 4 deprecates string().email(); this keeps validation after transforms.
            .refine((email) => z.email().safeParse(email).success, {
                error: t("email_invalid_err"),
            }),
        password: z
            .string()
            .min(1, t("password_required_err"))
            .min(8, t("password_min_len_err"))
            .refine((val) => val.trim().length > 0, {
                // TODO(migration): Zod 4 renamed the deprecated message option to error.
                error: t("password_spaces_only_err"),
            }),
    })
    const {
        register,
        handleSubmit,
        formState: { errors, isSubmitting },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
    })
    const onSubmit = (data: z.infer<typeof schema>) => {
        console.log("Valid form data:", data)
    }

    return (
        <div className="w-full flex flex-col items-center p-10">
            <FormHeader text={t("title")} />
            <form className="flex flex-col w-full" onSubmit={handleSubmit(onSubmit)}>
                <label htmlFor="name" className="label">{t("name")}
                </label>
                <input className="input"  {...register("name")} type="text" id="name" autoFocus />
                <p className="form-err-msg">{errors.name?.message}</p>
                <label htmlFor="email" className="label">{t("email")}</label>
                <input className="input" {...register("email")} id="email" />
                <p className="form-err-msg">{errors.email?.message}</p>
                <label htmlFor="password" className="label">{t("password")}</label>
                <input className="input"  {...register("password")} type="password" id="password" />
                <p className="form-err-msg">{errors.password?.message}</p>
                <button disabled={isSubmitting} className="btn mt-2" type="submit">{t("signup_action")}</button>
            </form>
            <FormSwitch text={t("have_account")} link="/login" name={t("form_switch_name")} />
            <SeparatorLine />
            <GoogleSignIn />
        </div>
    );
}

export default SignUp;
