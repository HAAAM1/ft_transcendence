import { Outlet } from "react-router";
import SearchBar from "../components/ui/SearchBar";


function Settings() {
    return (
        <>
            <section
                tabIndex={0}
                className="w-full sm:w-150 max-w-full border-x border-rule-light dark:border-rule-dim"
            >
                <Outlet />
            </section>
            <SearchBar />
        </>
    );
}


export default Settings;
