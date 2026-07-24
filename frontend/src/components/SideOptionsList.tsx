import { usePage } from "../context/PageContext"
import { SideOption } from "./SideOptionListSingleOption"


export default function SideOptionsList () {
    const { setPage } = usePage();

    return (
        <>
        <div className="bg-white rounded-2xl h-[75vh] w-1/6">
            <div className="flex flex-col gap-2 text-center font-bold">
                <SideOption onClick={() => setPage("servers")}>
                    Серверы
                </SideOption>
                <SideOption onClick={() => setPage("monitoring")}>
                    Мониторинг
                </SideOption>
            </div>
        </div>
        </>
    )
}
