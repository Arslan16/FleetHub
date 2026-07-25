import { RotateCw, PauseCircle, Trash } from "lucide-react"
import DefaultButton from "../../DefaultButton";


function ServerActions() {
    return (
        <div className="flex justify-end gap-4">
            <DefaultButton onClick={() => {}}><Trash/></DefaultButton>
            <DefaultButton onClick={ () => {}}><PauseCircle/></DefaultButton>
            <DefaultButton onClick={ () => {}}><RotateCw/></DefaultButton>
        </div>
    )
}

export default ServerActions;
