import { useTranslation } from 'react-i18next';
import FormHeader from '../features/auth/components/FormHeader';
import FormSwitch from '../features/auth/components/FormSwitch';
import GoogleSignIn from '../features/auth/components/GoogleSignIn';
import SeparatorLine from '../features/auth/components/SeparatorLine';
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useLogin } from '../hooks/sessions';
import { SessionCreate } from '../client';


function LogIn() {
    const {t} = useTranslation("login");
    const { mutate, isPending, isError, error } = useLogin();
    const schema = z
    .object({
        email: z
            .string().trim().toLowerCase()
            .min(1, t("email_required_err")),
        password: z
            .string()
            .min(1, t("password_required_err"))
    })

     const onSubmit = (data: SessionCreate) => {
        mutate(data);
    };

    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
    });

    return (
        <div className="w-120 flex flex-col items-center p-10">
            <FormHeader isError={isError} error={error} text={t("title")} />
            <FormSwitch text={t("formswitch.text")} link="/signup" name={t("formswitch.name")} />
            <GoogleSignIn />
            <SeparatorLine />
            <form className="flex flex-col w-full" onSubmit={handleSubmit(onSubmit)}>
                <label htmlFor="email" className="label">{t("label.email")}</label>
                <input className="input" type="email" {...register("email")} id="email" autoFocus />
                <p className="form-err-msg">{errors.email?.message}</p>
                <label htmlFor="password" className="label">{t("label.password")}</label>
                <input className="input" type="password" {...register("password")} id="password" />
                <p className="form-err-msg">{errors.password?.message}</p>
                <button disabled={isPending} className="btn mt-2" type="submit">{t("button.submit")}</button>
            </form>
        </div>
    );
}

export default LogIn;
