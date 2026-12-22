import { Outlet } from "react-router";
import { useLayoutContext } from "../layouts/AppLayout";


function Settings() {
    const layoutContext = useLayoutContext();
    return (
        <>
            <section
                tabIndex={0}
                className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim"
            >
                <Outlet context={layoutContext} />
            </section>
        </>
    );
}


export default Settings;
