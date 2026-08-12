import NavigateBar from "../components/NavigateBar";
import WorkFrameLayout from "../layouts/WorkLayout";
import ServersFrame from "./servers/list/ServersPage";
import NewServerFrame from "./servers/new/NewServerPage";
import SingleServerPage from "./servers/single/SingleServerPage";
import { usePage } from "../context/PageContext";


function AuthorizedMain() {
    const pages = {
        servers: <ServersFrame />,
        add_server: <NewServerFrame />,
        single_server: <SingleServerPage />,
        empty: <div></div>,
    };

    const { page } = usePage();

    return (
        <div className="flex min-h-screen flex-col">
            <NavigateBar />

            <div className="flex min-h-0 flex-1 pb-10 mr-10">
                <WorkFrameLayout>
                    {pages[page]}
                </WorkFrameLayout>
            </div>
        </div>
    );
}

export default AuthorizedMain;
