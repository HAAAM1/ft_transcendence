import { EchosBrand } from "../components/ui/Logo";
import { NAME_MAX_CHARS, PASSWORD_PATTERN, PASSWORD_MIN_CHARS, textLength } from "../textLimits";
import { errorDetail } from "../api";
import { useState } from "react";
import { Link } from "react-router";
import { ArrowRightIcon, EyeIcon, EyeSlashIcon } from "@phosphor-icons/react";
import LanguageSelect from "../components/ui/LanguageSelect";
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { Trans, useTranslation } from "react-i18next";
import photo from "../assets/signup.webp";
import { useCreateAccount } from "../hooks/accounts";
import { useLogin } from "../hooks/sessions";

function SignUp()
{
  const { t, i18n } = useTranslation(["signup", "terms", "translation"]);
  const [showPassword, setShowPassword] = useState(false);
  const PasswordIcon = showPassword ? EyeSlashIcon : EyeIcon;
  const login = useLogin();

  const schema = z.object({
    displayName: z
      .string().trim().refine(value => !value.includes("\0"), t("translation:null_character"))
      .min(1, t("name_required_err"))
      .refine(value => textLength(value) <= NAME_MAX_CHARS, t("name_max_len_err")),
    email: z
      .string().trim().toLowerCase()
      .min(1, t("email_required_err"))
      .max(255, t("email_invalid_err"))
      .check(z.email({ error: t("email_invalid_err") })),
    password: z
      .string()
      .min(1, t("password_required_err"))
      .refine(value => Array.from(value).length >= PASSWORD_MIN_CHARS, t("password_min_len_err"))
      .refine(value => Array.from(value).length <= 128, t("password_max_len_err"))
      .regex(PASSWORD_PATTERN, t("password_complexity_err")),
    acceptedPolicies: z.boolean().refine(accepted => accepted, t("terms:required")),
  })
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors },
  } = useForm<z.infer<typeof schema>>({
    resolver: zodResolver(schema),
    defaultValues: { acceptedPolicies: false },
  })
  const { mutate: createAccount, isPending } = useCreateAccount(error =>
  {
    const detail = errorDetail(error);
    if (detail === "Email already registered" || detail === "Invalid email")
    {
      setError("email", { message: t(detail === "Invalid email" ? "email_invalid_err" : "email_taken") }, { shouldFocus: true });
      return;
    }
    setError("root", { message: t("signup_error") });
  });

  const onSubmit = (data: z.infer<typeof schema>) =>
  {
    login.reset();
    createAccount(
      {
        display_name: data.displayName,
        email: data.email,
        password: data.password
      },
      {
        onSuccess: () => login.mutate({ email: data.email, password: data.password }),
      }
    );
  }

  const inputStyle = "input w-full px-4 py-3 placeholder:text-ink-gray dark:placeholder:text-ink-slate";
  const busy = isPending || login.isPending;

  return (
    <main dir={i18n.dir()} lang={i18n.language} className="grid min-h-dvh bg-light-bg text-ink-black dark:bg-dark-bg dark:text-ink-white lg:grid-cols-2 lg:p-5">
      <section className="relative isolate hidden lg:block overflow-hidden rounded-3xl bg-primary text-ink-white">
        <div className="absolute inset-0 -z-20 bg-cover bg-[50%_43%]" style={{ backgroundImage: `url(${photo})` }} />
        <div className="absolute inset-0 -z-10 bg-linear-to-b from-dark-bg/15 via-transparent via-60% to-dark-bg/90" />
        <div className="absolute inset-0 flex flex-col justify-between p-10 xl:p-12">
          <EchosBrand large />
          <p className="font-display text-[clamp(2.25rem,3.9vw,3.75rem)] font-extrabold leading-[1.12]">
            {t("headline")}<br />{t("headline_end")}
          </p>
        </div>
      </section>
      <section className="flex flex-col px-6 sm:px-10">
        <div className="flex items-center justify-between flex-wrap gap-2 py-5 lg:justify-end">
          <div className="flex lg:hidden"><EchosBrand /></div>
          <LanguageSelect />
        </div>
        <div className="mx-auto my-auto w-full max-w-[25rem] py-1 lg:py-10">
          <h1 className="font-display text-3xl font-extrabold sm:text-4xl">{t("title")}</h1>
          <p className="mt-3 leading-6 text-ink-gray dark:text-ink-slate">{t("intro")}</p>
          <form className="mt-6 space-y-4 lg:mt-8 lg:space-y-5" onSubmit={handleSubmit(onSubmit)} noValidate>
            <div>
              <label htmlFor="name" className="mb-2 block text-sm font-semibold">{t("name")}</label>
              <input className={inputStyle} {...register("displayName")} id="name" autoComplete="nickname" placeholder={t("name_hint")} />
              {errors.displayName && <p className="err-msg" role="alert">{errors.displayName.message}</p>}
            </div>
            <div>
              <label htmlFor="email" className="mb-2 block text-sm font-semibold">{t("email")}</label>
              <input className={inputStyle} {...register("email")} type="email" id="email" readOnly={busy} aria-invalid={!!errors.email} autoComplete="email" placeholder="name@example.com" />
              {errors.email && <p className="err-msg" role="alert">{errors.email.message}</p>}
            </div>
            <div>
              <label htmlFor="password" className="mb-2 block text-sm font-semibold">{t("password")}</label>
              <div className="relative">
                <input className={inputStyle + " pe-12"} {...register("password")} type={showPassword ? "text" : "password"}
                  id="password" autoComplete="new-password" placeholder={t("password_hint")} />
                <button type="button" className="absolute inset-y-0 end-0 cursor-pointer px-4 text-ink-gray dark:text-ink-slate hover:text-primary"
                  aria-label={t(showPassword ? "hide_password" : "show_password")} onClick={() => setShowPassword(!showPassword)}>
                  <PasswordIcon size={21} />
                </button>
              </div>
              {errors.password && <p className="err-msg" role="alert">{errors.password.message}</p>}
            </div>
            {errors.root && <p className="err-msg" role="alert">{errors.root.message}</p>}
            {login.isError && <p className="err-msg" role="alert">{t("login_error")}</p>}
            <div>
              <div className="flex items-start gap-2 text-sm leading-6">
                <input {...register("acceptedPolicies")} id="acceptedPolicies" type="checkbox" required
                  className="mt-1 size-4 shrink-0 cursor-pointer accent-primary"
                  aria-invalid={!!errors.acceptedPolicies}
                  aria-describedby={errors.acceptedPolicies ? "policies-error" : undefined} />
                <label htmlFor="acceptedPolicies" className="cursor-pointer">
                  <Trans t={t} i18nKey="terms:signup" components={{
                    terms: <Link className="link" to="/terms" target="_blank" rel="noopener" />,
                    privacy: <Link className="link" to="/privacy" target="_blank" rel="noopener" />,
                  }} />
                </label>
              </div>
              {errors.acceptedPolicies && <p id="policies-error" className="err-msg" role="alert">{errors.acceptedPolicies.message}</p>}
            </div>
            <button disabled={busy} type="submit"
              className="btn flex w-full items-center justify-center gap-3 py-3 hover:brightness-95 disabled:opacity-60">
              {t(busy ? "creating" : "signup_action")}
              <ArrowRightIcon size={19} weight="bold" className="rtl:rotate-180" />
            </button>
          </form>
          <p className="mt-4 lg:mt-6 text-center text-sm text-ink-gray dark:text-ink-slate">
            {t("have_account")} <Link className="link" to="/login">{t("form_switch_name")}</Link>
          </p>
        </div>
      </section>
    </main>
  );
}

export default SignUp;
