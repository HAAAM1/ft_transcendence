import { errorDetail } from "../api";
import { useState } from "react";
import { Link } from "react-router";
import { ArrowRightIcon, EyeIcon, EyeSlashIcon } from "@phosphor-icons/react";
import { useTranslation } from "react-i18next";
import GoogleSignIn from "../features/auth/components/GoogleSignIn";
import SeparatorLine from "../features/auth/components/SeparatorLine";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useLogin } from "../hooks/sessions";

export default function LogIn()
{
  const { t } = useTranslation(["login", "signup"]);
  const [showPassword, setShowPassword] = useState(false);
  const PasswordIcon = showPassword ? EyeSlashIcon : EyeIcon;
  const { mutate: login, isPending, error, reset } = useLogin();
  const schema = z.object({
    email: z.string().trim().toLowerCase()
      .min(1, t("email_required_err"))
      .max(255, t("signup:email_invalid_err"))
      .check(z.email({ error: t("signup:email_invalid_err") })),
    password: z.string().min(1, t("password_required_err"))
      .refine(value => Array.from(value).length <= 128, t("signup:password_max_len_err")),
  });
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    mode: "onChange",
  });

  const inputStyle = "input w-full px-4 py-3 placeholder:text-ink-gray dark:placeholder:text-ink-slate";

  return (
    <>
      <h1 className="font-display text-3xl font-extrabold sm:text-4xl">{t("title")}</h1>
      <p className="mt-3 leading-6 text-ink-gray dark:text-ink-slate">{t("intro")}</p>
      <form onChange={() => { if (error) reset(); }} className="mt-6 space-y-4 lg:mt-8 lg:space-y-5" onSubmit={handleSubmit(data => login(data))} noValidate>
        <div>
          <label htmlFor="email" className="mb-2 block text-sm font-semibold">{t("label.email")}</label>
          <input className={inputStyle} {...register("email")} type="email" id="email" autoComplete="email" placeholder="name@example.com" />
          {errors.email && <p className="err-msg" role="alert">{errors.email.message}</p>}
        </div>
        <div>
          <label htmlFor="password" className="mb-2 block text-sm font-semibold">{t("label.password")}</label>
          <div className="relative">
            <input className={inputStyle + " pe-12"} {...register("password")} type={showPassword ? "text" : "password"}
              id="password" autoComplete="current-password" placeholder={t("password_hint")} />
            <button type="button" className="absolute inset-y-0 end-0 cursor-pointer px-4 text-ink-gray dark:text-ink-slate hover:text-primary"
              aria-label={t(showPassword ? "signup:hide_password" : "signup:show_password")} onClick={() => setShowPassword(!showPassword)}>
              <PasswordIcon size={21} />
            </button>
          </div>
          {errors.password && <p className="err-msg" role="alert">{errors.password.message}</p>}
        </div>
        {error && (
          <p className="err-msg" role="alert">
            {t(errorDetail(error) === "Invalid email or password" ? "invalid_credentials" : "login_error")}
          </p>
        )}
        <button disabled={isPending} type="submit"
          className="btn flex w-full items-center justify-center gap-3 py-3 hover:brightness-95 disabled:opacity-60">
          {t(isPending ? "logging_in" : "button.submit")}
          <ArrowRightIcon size={19} weight="bold" className="rtl:rotate-180" />
        </button>
      </form>
      <SeparatorLine />
      <GoogleSignIn />
      <p className="mt-4 lg:mt-6 text-center text-sm text-ink-gray dark:text-ink-slate">
        {t("formswitch.text")} <Link className="link" to="/signup">{t("formswitch.name")}</Link>
      </p>
    </>
  );
}
