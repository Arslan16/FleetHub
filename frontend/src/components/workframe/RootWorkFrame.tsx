import { ServersFrame } from "./ServersFrame";
import { MonitoringFrame } from "./MonitoringFrame";

interface RootWorkFrameProps {
    page: string;
}

export function RootWorkFrame({ page }: RootWorkFrameProps) {
    if (page === "servers") {
        return (
            <div className="bg-white rounded-2xl h-100 ml-20 w-full">
                <ServersFrame />
            </div>
        )
    }

    if (page === "monitoring") {
        return (
            <div className="bg-white rounded-2xl h-100 ml-20 w-full">
                <MonitoringFrame />
            </div>
        )
    }

    return (
        <div className="bg-white rounded-2xl h-100 ml-20 w-full">    
        </div>
    )
}
