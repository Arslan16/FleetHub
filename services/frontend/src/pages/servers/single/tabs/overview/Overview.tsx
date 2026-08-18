import ServerActions from "../../ServerActions";
import ServerInfo from "./ServerInfo";
import AgentInfo from "./AgentInfo";


function Overview() {
    return (
        <div className="flex flex-col gap-6">
            <ServerActions />

            <ServerInfo />

            <AgentInfo/>
        </div>
    )
}


export default Overview;
