import { usePage } from "../../context/PageContext";
import ServersFrame from "./servers_page/ServersFrame";
import MonitoringFrame from "./MonitoringFrame";
import WorkFrameBase from "./WorkFrameBase";
import NewServerFrame from "./servers_page/NewServerFrame";


export function RootWorkFrame() {
    const pages = {
        servers: <ServersFrame />,
        monitoring: <MonitoringFrame />,
        add_server: <NewServerFrame />,
        empty: <div></div>
    };
    const { page } = usePage();
    return (
        <WorkFrameBase>
            { pages[page] }
        </WorkFrameBase>
    )
}
