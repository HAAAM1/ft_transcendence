import { errorDetail } from "../../../api";
import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useUpdatePassword } from "../../../hooks/accounts";

function UpdatePassword() {
    const { t } = useTranslation(["update_password", "settings"])
    const schema = z
        .object({
            currentPassword: z
                .string()
                .min(1, t("password_required_err")),
            newPassword: z
                .string()
                .min(1, t("password_required_err"))
                .min(12, t("password_min_len_err"))
                .refine((val) => val.trim().length > 0, {
                    error: t("password_spaces_only_err"),
                }),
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
                        <input dir="auto" className="input" {...register("currentPassword")} type="password" maxLength={128} id="current-password" readOnly={isPending} autoFocus />
                        <p role="alert" className="form-err-msg">{errors.currentPassword?.message}</p>
                        <label htmlFor="new-password" className="label">{t("new_password")}</label>
                        <input dir="auto" className="input" {...register("newPassword")} type="password" maxLength={128} id="new-password" readOnly={isPending} />
                        <p role="alert" className="form-err-msg">{errors.newPassword?.message}</p>
                        <label htmlFor="confirm-password" className="label">{t("confirm_password")}</label>
                        <input dir="auto" className="input" {...register("confirmPassword")} type="password" maxLength={128} id="confirm-password" readOnly={isPending} />
                        <p role="alert" className="form-err-msg">{errors.confirmPassword?.message}</p>
                        {errors.root && <p role="alert" className="err-msg">{errors.root.message}</p>}
                        <button disabled={!isValid || isPending} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save_password")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdatePassword;
