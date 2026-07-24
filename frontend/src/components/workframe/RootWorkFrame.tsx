import { usePage } from "../../context/PageContext";
import ServersFrame from "./servers_page/ServersFrame";
import MonitoringFrame from "./MonitoringFrame";
import WorkFrameBase from "./WorkFrameBase";
import NewServerFrame from "./servers_page/NewServerFrame";
import SingleServerFrame from "./servers_page/single_server/SingleServerFrame";


export function RootWorkFrame() {
    const pages = {
        servers: <ServersFrame />,
        monitoring: <MonitoringFrame />,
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
