import { useTranslation } from "react-i18next";
import { useCurrentAccount } from "../../hooks/accounts";
import { useLayoutContext } from "../../layouts/AppLayout";
import Avatar from "../ui/Avatar";


function MobileNavTrigger() {
    const { t } = useTranslation("sidenavbar");
    const { onOpenSideBar } = useLayoutContext();
    const { data } = useCurrentAccount();

    return (
        <button type="button" aria-label={t("Profile")} className="flex cursor-pointer" onClick={() => onOpenSideBar(true)}>
            <Avatar src={data?.profile?.avatar_url} />
        </button>
    );
}

export default MobileNavTrigger;