import { PASSWORD_PATTERN, PASSWORD_MIN_CHARS } from "../../../textLimits";
import { errorDetail } from "../../../api";
import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useUpdatePassword } from "../../../hooks/accounts";

function UpdatePassword() {
    const { t } = useTranslation(["update_password", "settings", "signup"])
    const schema = z
        .object({
            currentPassword: z
                .string()
                .min(1, t("password_required_err")),
            newPassword: z
                .string()
                .min(1, t("password_required_err"))
                .refine(value => Array.from(value).length >= PASSWORD_MIN_CHARS, t("password_min_len_err"))
                .refine(value => Array.from(value).length <= 128, t("signup:password_max_len_err"))
                .regex(PASSWORD_PATTERN, t("signup:password_complexity_err")),
            confirmPassword: z
                .string()
        })
        .refine((data) => data.currentPassword !== data.newPassword, {
            error: t("same_password_err"),
            path: ["newPassword"],
        })
        .refine((data) => data.newPassword === data.confirmPassword, {
            error: t("no_match_err"),
            path: ["confirmPassword"],
        });

    const {
        register,
        reset,
        handleSubmit,
        setError,
        formState: { errors, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: {
            currentPassword: "",
            newPassword: "",
            confirmPassword: "",
        },
    });

    const { mutate: updatePassword, isPending } = useUpdatePassword(error => {
        const detail = errorDetail(error);
        if (detail === "Incorrect old password") {
            setError("currentPassword", { message: t("incorrect_password") }, { shouldFocus: true });
            return;
        }
        setError("root", { message: t("settings:action_error") });
    });

    const onSubmit = (data: z.infer<typeof schema>) => {
        updatePassword({
            old_password: data.currentPassword,
            new_password: data.newPassword
        }, { onSuccess: () => reset() });
    };
    return (
        <>
            <TopHeader title={t("title")} isSettings={true} />
            <section tabIndex={0} className="border-inherit">
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>
                        <label htmlFor="current-password" className="label">{t("current_password")}</label>
                        <input dir="auto" className="input" {...register("currentPassword")} type="password" id="current-password" readOnly={isPending} autoFocus />
                        <p role="alert" className="err-msg">{errors.currentPassword?.message}</p>
                        <label htmlFor="new-password" className="label">{t("new_password")}</label>
                        <input dir="auto" className="input" {...register("newPassword")} type="password" id="new-password" readOnly={isPending} />
                        <p role="alert" className="err-msg">{errors.newPassword?.message}</p>
                        <label htmlFor="confirm-password" className="label">{t("confirm_password")}</label>
                        <input dir="auto" className="input" {...register("confirmPassword")} type="password" id="confirm-password" readOnly={isPending} />
                        <p role="alert" className="err-msg">{errors.confirmPassword?.message}</p>
                        {errors.root && <p role="alert" className="err-msg">{errors.root.message}</p>}
                        <button disabled={!isValid || isPending} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save_password")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdatePassword;
