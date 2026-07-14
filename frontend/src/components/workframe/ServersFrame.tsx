import { usePage } from "../../context/PageContext"
import DefaultButton from "../DefaultButton"


function ServersFrame() {
    const { setPage } = usePage();
    return (
        <div className="">
            <div className="flex justify-end pt-5 pr-5">
                <DefaultButton onClick={() => setPage("add_server")}>Добавить сервер</DefaultButton>
            </div>
        </div>
    )
}

export default ServersFrame;