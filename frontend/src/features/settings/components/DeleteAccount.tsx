import { useNavigate } from "react-router";
import TopHeader from "../../../components/layout/TopHeader";
import { useCurrentAccount, useDeleteAccount } from "../../../hooks/accounts";

function DeleteAccount() {
    const navigate = useNavigate();
    const { mutate: deleteAccount, isPending } = useDeleteAccount();
    const { data } = useCurrentAccount();

    function deleteAcc() {
        deleteAccount(data.profile.account_id, {
            onSuccess: () => {
                navigate("/login", { replace: true });
            },
        });
    }

    return (
        <section>
            <TopHeader title="Delete account" />
            <div className="p-4">
                <p className="mb-3">
                    Deleting your account is permanent and cannot be undone.
                    Your profile, posts, and personal data will be erased immediately,
                    though direct messages you've sent to other users may remain visible in their inboxes.
                </p>
                <button className="btn bg-ink-red text-ink-white" onClick={deleteAcc} disabled={isPending}>Delete my account</button>
            </div>
        </section>
    );
}

export default DeleteAccount;