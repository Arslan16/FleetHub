import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";

import { getFullServerInfo } from "../../../api/fleet";
import { useServer } from "../../../context/ServerContext";
import type { ServerTab } from "../../../types/serverTab";
import ServerHeader from "./ServerHeader";
import Overview from "./tabs/overview/Overview";
import Monitoring from "./tabs/monitoring/Monitoring";
import Terminal from "./tabs/terminal/Terminal";
import Files from "./tabs/files/Files";
import type { ConnectionData } from "../../../types/ssh";



function SingleServerPage() {
    const { server, setServer } = useServer();
    const [ sessionId, setSessionId] = useState<string | null>(null)
    const [connection, setConnection] = useState<ConnectionData | null>(null);

    const tabs = {
        overview: <Overview />,
        monitoring: <Monitoring />,
        console: <Terminal setSessionId={setSessionId} connection={connection} setConnection={setConnection}/>,
        files: <Files sessionId={sessionId}/>
    }
    const [activeTab, setActiveTab] = useState<ServerTab>("overview");

    const {
        data,
        isLoading,
        error
    } = useQuery(
        {
            queryKey: ["server", server?.static.id],
            queryFn: () => getFullServerInfo(server?.static.id),
            enabled: !!server
        }
    );

    useEffect(() => {
        if (data) {
            setServer(data);
        }
    }, [data, setServer]);

    if (isLoading) {
        return (
            <div className="flex flex-col items-center justify-center gap-3 py-24 text-zinc-400 text-center">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-[#e3b567]/30 border-t-[#e3b567] text-center" />
                Загрузка информации о сервере...
            </div>
    )}
    
    if (error || !server) {
        return (
        <div className="flex flex-col items-center justify-center gap-2 py-24 text-center">
            <span className="luxe-badge luxe-badge-offline">
                <span className="luxe-badge-dot" />
                Ошибка
            </span>
            <div className="text-zinc-400"> Не удалось загрузить информацию о сервере </div>
        </div>
    )}

    return (
        <div className="luxe-animate-in luxe-animate-in flex h-full min-h-0 flex-col">
            <ServerHeader activeTab={activeTab} setActiveTab={setActiveTab} connection={connection}/>
            <div className="p-6" id="tab-content-container">
                {
                    tabs[activeTab]
                }
            </div>
        </div>
    );
 }

export default SingleServerPage;
