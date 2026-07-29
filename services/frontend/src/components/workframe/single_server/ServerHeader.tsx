import type React from "react";
import { usePage } from "../../../context/PageContext";
import type { ServerTab } from "../../../types/serverTab";



interface ServerHeaderProps {
    setActiveTab: React.Dispatch<React.SetStateAction<ServerTab>>;
}


function ServerHeader({ setActiveTab }: ServerHeaderProps) {
    const {setPage} = usePage();
    return (
        <div className="grid grid-cols-5 items-center py-5">
            <div className="text-center">
                <u className="cursor-pointer" onClick={ () => setPage("servers") }>Назад</u>
            </div>
            <div className="text-center border-x">
                <span className="cursor-pointer" onClick={ () => setActiveTab("overview") }>Обзор</span>
            </div>
            <div className="text-center border-x">
                <span className="cursor-pointer" onClick={ () => setActiveTab("monitoring") }>Мониторинг</span>
            </div>
            <div className="text-center border-x">
                <span className="cursor-pointer" onClick={ () => setActiveTab("console") }>Консоль</span>
            </div>
            <div className="text-center border-x">
                <span className="cursor-pointer" onClick={ () => setActiveTab("files") }>Файлы</span>
            </div>
        </div>
    )
}

export default ServerHeader;