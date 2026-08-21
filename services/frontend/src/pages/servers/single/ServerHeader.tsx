import type React from "react";
import { ArrowLeft, LayoutDashboard, Activity, Terminal, FolderClosed } from "lucide-react";
import { usePage } from "../../../context/PageContext";
import type { ServerTab } from "../../../types/serverTab";
import { type ConnectionData } from "../../../types/ssh";


interface ServerHeaderProps {
    activeTab: ServerTab;
    setActiveTab: React.Dispatch<React.SetStateAction<ServerTab>>;
    connection: ConnectionData | null;
}


function ServerHeader({ activeTab, setActiveTab, connection }: ServerHeaderProps) {
    const {setPage} = usePage();

    const tabs: { key: ServerTab; label: string; icon: React.ReactNode }[] = [
        { key: "overview", label: "Обзор", icon: <LayoutDashboard size={15} /> },
        { key: "monitoring", label: "Мониторинг", icon: <Activity size={15} /> },
        { key: "console", label: "Консоль", icon: <Terminal size={15} /> },
        { key: "files", label: "Файлы", icon: <FolderClosed size={15} /> },
    ];

    return (
        <div className="flex flex-wrap items-center gap-3 border-b border-white/5 px-6 py-5">
            <button
                className="luxe-btn-ghost !px-3 !py-2 text-sm"
                onClick={ () => setPage("servers") }
            >
                <ArrowLeft size={15} />
                Назад
            </button>

            <div className="luxe-divider !w-px !h-6 hidden sm:block" />

            <div className="flex flex-wrap gap-1 rounded-xl bg-black/20 p-1">
                {
                    tabs.map((tab) => (
                        <span
                            title={tab.key == "files" && connection == null ? "Сначала подключитесь по SSH во вкладке Консоль" : tab.label}
                            key={tab.key}
                            className={`luxe-tab flex items-center gap-1.5 ${activeTab === tab.key ? "luxe-tab-active" : ""}`}
                            onClick={ () => tab.key == "files" && connection == null ? {} : setActiveTab(tab.key) }
                        >
                            {tab.icon}
                            {tab.key == "files" && connection == null ? `${tab.label} (Необходимо подключение консоли)` : tab.label}
                        </span>
                    ))
                }
            </div>
        </div>
    )
}

export default ServerHeader;
