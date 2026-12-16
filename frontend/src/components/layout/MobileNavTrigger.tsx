import { useLayoutContext } from "../../layouts/AppLayout";
import Avatar from "../ui/Avatar";


function MobileNavTrigger() {
    const { onOpenSideBar } = useLayoutContext();

    return (
        <div className="flex cursor-pointer" onClick={() => onOpenSideBar(true)}>
            <Avatar />
        </div>
    );
}

export default MobileNavTrigger;