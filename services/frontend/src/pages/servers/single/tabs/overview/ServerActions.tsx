import { RotateCw, PauseCircle, Trash } from "lucide-react"
import { deleteServerInfo } from "../../../../../api/fleet";
import { useServer } from "../../../../../context/ServerContext";
import { usePage } from "../../../../../context/PageContext";
import { useDialog } from "../../../../../context/DialogContext";


function ServerActions() {
    const { server } = useServer()
    const { setPage } = usePage()
    const { showDialog } = useDialog();
    async function onDeleteClick() {
        
        if (server) {
            const confirmed = await showDialog({
                title: "Удалить сервер?",
                description: "Это действие нельзя отменить.",
                confirmText: "Удалить",
                cancelText: "Отмена"
            })
            if (!confirmed) return;

            const response = await deleteServerInfo(server.static.id);
            if (response.ok) {
                setPage("servers");
            }
        }
    }

    return (
        <div className="flex justify-end gap-2">
            <button
                title="Приостановить"
                className="luxe-btn-ghost !px-3 !py-2.5"
                onClick={ () => {}}
            >
                <PauseCircle size={17} />
            </button>

            <button
                title="Перезагрузить"
                className="luxe-btn-ghost !px-3 !py-2.5"
                onClick={ () => {}}
            >
                <RotateCw size={17} />
            </button>

            <button
                title="Удалить"
                className="luxe-btn-ghost !px-3 !py-2.5 hover:!border-[#f2596b]/40 hover:!text-[#f2596b] hover:!bg-[#f2596b]/10"
                onClick={ onDeleteClick }
            >
                <Trash size={17} />
            </button>
        </div>
    )
}

export default ServerActions;
