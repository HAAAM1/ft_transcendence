import { useState } from "react";
import TopHeader from "../../../components/layout/TopHeader";
import { useTranslation } from "react-i18next";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useCurrentAccount, useDeleteAccount } from "../../../hooks/accounts";

function DeleteAccount() {
    const { t } = useTranslation("delete_account");
    const { data: account } = useCurrentAccount();
    const { mutate: deleteAccount, isPending, isError, reset: resetMutation } = useDeleteAccount();
    const [confirming, setConfirming] = useState(false);
    const deleteStyle = "btn py-2 bg-ink-red border-ink-red text-ink-white disabled:opacity-50";

    const schema = z.object({
        password: z.string().min(1, t("password_required_err")),
    });

    const {
        register,
        reset,
        setError,
        handleSubmit,
        formState: { errors, isValid },
    } = useForm<z.infer<typeof schema>>({
        resolver: zodResolver(schema),
        mode: "onChange",
        defaultValues: { password: "" },
    });

    const onSubmit = (data: z.infer<typeof schema>) => {
        if (!account || isPending) return;

        deleteAccount({ account_id: account.id, password: data.password }, {
            onError: (error) => {
                if (error && typeof error === "object" && "detail" in error && error.detail === "Incorrect password") {
                    resetMutation();
                    setError("password", { message: t("incorrect_password") });
                }
            },
        });
    };

    const cancel = () => {
        reset();
        resetMutation();
        setConfirming(false);
    };

    return (
        <>
            <TopHeader title={t("title")} isSettings={true} />
            <section tabIndex={0} className="border-inherit">
                <div className="p-5 border-inherit">
                    <p className="mb-3">{t("warning")}</p>
                    {confirming ? (
                        <form className="flex flex-col border-inherit" onSubmit={handleSubmit(onSubmit)}>
                            <h2 className="h3 mb-3">{t("confirm_title")}</h2>
                            <label htmlFor="delete-password" className="label">{t("password")}</label>
                            <input dir="auto" className="input" {...register("password")} type="password" id="delete-password" readOnly={isPending} autoFocus />
                            <p role="alert" className="form-err-msg">{errors.password?.message || (isError && t("delete_error"))}</p>
                            <div className="flex justify-end items-center gap-2 mt-2 border-inherit">
                                <button type="button" className="pill flex-1 sm:flex-none border-2 border-inherit font-bold" disabled={isPending} onClick={cancel}>{t("cancel")}</button>
                                <button type="submit" className={`flex-1 sm:flex-none ${deleteStyle}`} disabled={!account || !isValid || isPending}>
                                    {isPending ? t("deleting") : t("confirm")}
                                </button>
                            </div>
                        </form>
                    ) : (
                        <button type="button" className={deleteStyle} disabled={!account} onClick={() => setConfirming(true)}>
                            {t("delete")}
                        </button>
                    )}
                </div>
            </section>
        </>
    );
}

export default DeleteAccount;
