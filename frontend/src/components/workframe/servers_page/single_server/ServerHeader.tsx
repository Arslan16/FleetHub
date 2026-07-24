import { Pencil } from "lucide-react"
import { usePage } from "../../../../context/PageContext";
import DefaultButton from "../../../DefaultButton";


interface ServerHeaderProps {
    editing: boolean;
    setEditing: React.Dispatch<React.SetStateAction<boolean>>;
}


function ServerHeader( {editing, setEditing}: ServerHeaderProps) {
    const {setPage} = usePage();
    return (
        <div className="grid grid-cols-3 items-center py-5">
            <div className="pl-5 flex justify-start">
                <u className="cursor-pointer" onClick={ () => setPage("servers") }>Назад</u>
            </div>

            <h2 className="flex justify-center font-bold">
                Информация о сервере
            </h2>

            <div className="flex justify-end pr-5">
                {
                    editing ?
                        <div className="flex gap-4">
                            <DefaultButton onClick={() => {}}>Отмена</DefaultButton>
                            <DefaultButton onClick={() => {}}>Сохранить</DefaultButton>
                        </div>
                    :
                        <button onClick={ () => {setEditing(!editing)}}><Pencil/></button>
                }
            </div>
        </div>
    )
}

export default ServerHeader;