import { RotateCw, PauseCircle, Trash } from "lucide-react"
import DefaultButton from "../../../components/DefaultButton";
import { deleteServerInfo } from "../../../api/fleet";
import { useServer } from "../../../context/ServerContext";
import { usePage } from "../../../context/PageContext";
import { useDialog } from "../../../context/DialogContext";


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

            const response = await deleteServerInfo(server.id);
            if (response.ok) {
                setPage("servers");
            }
        }
    }

    return (
        <div className="flex justify-end gap-4">
            <DefaultButton onClick={ onDeleteClick }><Trash/></DefaultButton>
            <DefaultButton onClick={ () => {}}><PauseCircle/></DefaultButton>
            <DefaultButton onClick={ () => {}}><RotateCw/></DefaultButton>
        </div>
    )
}

export default ServerActions;
