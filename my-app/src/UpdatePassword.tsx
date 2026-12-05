import TopHeader from "./TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

interface UpdatePasswordData {
    currentPassword: string;
    newPassword: string;
    confirmPassword: string;
}

const onSubmit = (data: UpdatePasswordData) => {
    console.log("Valid form data:", data)

    // reset(data); after send to api
};

function UpdatePassword() {
    const { t } = useTranslation("update_password")
    const schema = z
        .object({
            currentPassword: z
                .string()
                .min(1, t("password_required_err")),
            newPassword: z
                .string()
                .min(1, t("password_required_err"))
                .min(8, t("password_min_len_err"))
                .refine((val) => val.trim().length > 0, {
                    // TODO(migration): Zod 4 renamed the deprecated message option to error.
                    error: t("password_spaces_only_err"),
                }),
            confirmPassword: z
                .string()
        })
        .refine((data) => data.currentPassword !== data.newPassword, {
            // TODO(migration): Zod 4 renamed the deprecated message option to error.
            error: t("same_password_err"),
            path: ["newPassword"],
        })
        .refine((data) => data.newPassword === data.confirmPassword, {
            // TODO(migration): Zod 4 renamed the deprecated message option to error.
            error: t("no_match_err"),
            path: ["confirmPassword"],
        });

    const {
        register,
        reset,
        handleSubmit,
        formState: { errors, isValid, isSubmitting },
    } = useForm<UpdatePasswordData>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: { currentPassword: "" },
    });

    return (
        <>
            <TopHeader title={t("title")} />
            <section tabIndex={0} className="border-inherit">
                <div className="p-5">
                    <form className="flex flex-col" onSubmit={handleSubmit(onSubmit)}>
                        <label htmlFor="current-password" className="label">{t("current_password")}</label>
                        <input className="input" {...register("currentPassword")} type="password" id="current-password" autoFocus />
                        <p className="form-err-msg">{errors.currentPassword?.message}</p>
                        <label htmlFor="new-password" className="label">{t("new_password")}</label>
                        <input className="input" {...register("newPassword")} type="password" id="new-password" />
                        <p className="form-err-msg">{errors.newPassword?.message}</p>
                        <label htmlFor="confirm-password" className="label">{t("confirm_password")}</label>
                        <input className="input" {...register("confirmPassword")} type="password" id="confirm-password" />
                        <p className="form-err-msg">{errors.confirmPassword?.message}</p>
                        <button disabled={!isValid || isSubmitting} className="btn py-2 w-fit self-end whitespace-nowrap mt-2 disabled:opacity-50" type="submit">{t("save_password")}</button>
                    </form>
                </div>
            </section>
        </>
    );
}

export default UpdatePassword;
