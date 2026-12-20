import { useCurrentAccount } from "../../hooks/accounts";
import { useLayoutContext } from "../../layouts/AppLayout";
import Avatar from "../ui/Avatar";


function MobileNavTrigger() {
    const { onOpenSideBar } = useLayoutContext();
    const { data } = useCurrentAccount();

    return (
        <div className="flex cursor-pointer" onClick={() => onOpenSideBar(true)}>
            <Avatar src={data?.profile?.avatar_url} />
        </div>
    );
}

export default MobileNavTrigger;