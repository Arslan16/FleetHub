import { usePage } from "../../context/PageContext";
import ServersFrame from "./ServersFrame";
import WorkFrameBase from "./WorkFrameBase";
import NewServerFrame from "./NewServerFrame";
import SingleServerFrame from "./single_server/SingleServerFrame";


export function RootWorkFrame() {
    const pages = {
        servers: <ServersFrame />,
        add_server: <NewServerFrame />,
        single_server: <SingleServerFrame />,
        empty: <div></div>
    };
    const { page } = usePage();
    return (
        <WorkFrameBase>
            { pages[page] }
        </WorkFrameBase>
    )
}
