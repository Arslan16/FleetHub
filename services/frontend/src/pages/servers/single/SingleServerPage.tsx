import { useState, useEffect } from "react";
import { useQuery } from "@tanstack/react-query";

import { getFullServerInfo } from "../../../api/fleet";
import { useServer } from "../../../context/ServerContext";
import type { ServerTab } from "../../../types/serverTab";
import ServerHeader from "./ServerHeader";
import Overview from "./tabs/overview/Overview";
import Monitoring from "./tabs/monitoring/Monitoring";


function SingleServerPage() {
    const { server, setServer } = useServer();
    const [ editing, setEditing ] = useState(false);

    const tabs = {
        overview: <Overview editing={editing} setEditing={setEditing} />,
        monitoring: <Monitoring />,
        console: (
            <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-white/10 py-20 text-center text-zinc-500">
                Здесь будет SSH консоль
            </div>
        ),
        files: (
            <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-white/10 py-20 text-center text-zinc-500">
                Здесь будут файлы по типу FileZilla
            </div>
        )
    }
    const [activeTab, setActiveTab] = useState<ServerTab>("overview");

    const {
        data,
        isLoading,
        error
    } = useQuery(
        {
            queryKey: ["server", server?.id],
            queryFn: () => getFullServerInfo(server?.id),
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
            <div className="flex flex-col items-center justify-center gap-3 py-24 text-zinc-400">
                <div className="h-8 w-8 animate-spin rounded-full border-2 border-[#e3b567]/30 border-t-[#e3b567]" />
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
        <div className="luxe-animate-in">
            <ServerHeader activeTab={activeTab} setActiveTab={setActiveTab}/>
            <div className="p-6">
                {
                    tabs[activeTab]
                }
            </div>
        </div>
    );
 }

export default SingleServerPage;
