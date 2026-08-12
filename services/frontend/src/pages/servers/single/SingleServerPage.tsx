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
        console: <div className="text-center">Здесь будет SSH консоль</div>,
        files: <div className="text-center">Здесь будут файлы по типу FileZilla</div>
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
            <div> Загрузка информации о сервере... </div>
    )}
    
    if (error || !server) {
        return (
        <div> Не удалось загрузить информацию о сервере </div>
    )}

    return (
        <div className="mx-5">
            <ServerHeader setActiveTab={setActiveTab}/>
            {
                tabs[activeTab]
            }
        </div>
    );
 }

export default SingleServerPage;
