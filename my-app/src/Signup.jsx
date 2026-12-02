import FormHeader from "./FormHeader";
import FormSwitch from "./FormSwitch";
import GoogleSignIn from "./GoogleSignIn";
import SeparatorLine from "./SeparatorLine";
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { useTranslation } from "react-i18next";

const schema = z.object({
    name: z
        .string()
        .min(1, "Name is required")
        .max(50, "Max length is 50"),
    email: z
        .string()
        .min(1, "Email is required")
        .email("Invalid email"),
    password: z
        .string()
        .min(1, "Password is required")
        .min(8, "Min length is 8")

})


function SignUp() {
    const { t } = useTranslation("signup")
    const schema = z.object({
        name: z
            .string()
            .min(1, t("name_required_err"))
            .max(50, t("name_max_len_err")),
        email: z
            .string()
            .min(1, t("email_required_err"))
            .email(t("email_invalid_err")),
        password: z
            .string()
            .min(1, t("password_required_err"))
            .min(8, t("password_max_len_err"))

    })
    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm({
        resolver: zodResolver(schema),
    })
    const onSubmit = (data) => {
        console.log("Valid form data:", data)
    }

    return (
        <div className="w-full flex flex-col items-center p-10">
            <FormHeader text="Sign up" />

            <form className="flex flex-col w-full" onSubmit={handleSubmit(onSubmit)}>
                <label htmlFor="name" className="label">{t("display_name")}
                </label>
                <input className="input mb-0"  {...register("name")} type="text" id="name" autoFocus />
                <p className="form-err-msg">{errors.name?.message}</p>
                <label htmlFor="email" className="label">{t("email")}</label>
                <input className="input mb-0" {...register("email")} id="email" />
                <p className="form-err-msg">{errors.email?.message}</p>
                <label htmlFor="password" className="label">{t("password")}</label>
                <input className="input mb-0"  {...register("password")} type="password" id="password" />
                <p className="form-err-msg">{errors.password?.message}</p>
                <button className="btn mt-2" type="submit">{t("signup_action")}</button>
            </form>
            <FormSwitch text={t("have_account")} link="/login" name={t("form_switch_name")} />
            <SeparatorLine />
            <GoogleSignIn />
        </div>
    );
}

export default SignUp;