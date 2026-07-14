import { usePage } from "../../context/PageContext";
import ServersFrame from "./ServersFrame";
import MonitoringFrame from "./MonitoringFrame";
import WorkFrameBase from "./WorkFrameBase";
import NewServerFrame from "./NewServerFrame";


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
