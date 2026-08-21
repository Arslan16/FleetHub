import type { Field } from "../../../../../types/field";
import type { Server } from "../../../../../types/server";
import EditableField from "./EditableField";
import { useServer } from "../../../../../context/ServerContext";


function isEditableField(
    name: Field["name"],
    editable: Server["editable"]
): name is keyof Server["editable"] {
    return name in editable;
}

interface ServerInfoFieldProps {
    editing: boolean,
    field: Field,
    temporaryFormData: Server | null
    setTemporaryFormData: React.Dispatch<React.SetStateAction<Server | null>>
}


function ServerInfoField({editing,field, temporaryFormData, setTemporaryFormData}: ServerInfoFieldProps ) {
    const { server } = useServer();
    return (
        <div
            className="grid grid-cols-2 items-center py-3"
        >
            <span className="luxe-kicker !text-zinc-400! normal-case! tracking-normal! text-sm! font-medium!">
                {field.label}
            </span>

            {
                temporaryFormData?.editable && isEditableField(field.name, temporaryFormData.editable)
                ?
                    <EditableField 
                        editing={editing}
                        fieldName={field.name}
                        fieldValue={temporaryFormData?.editable[field.name]}
                        setTemporaryFormData={setTemporaryFormData}
                    />
            
                : <></>
            }
            {
                temporaryFormData?.static && ! isEditableField(field.name, temporaryFormData.editable)
                ?
                    <span className="font-mono-luxe text-sm text-zinc-200">
                        {server?.static[field.name] ?? "Доступно после регистрации агента"}
                    </span>
                :
                <></>
            }
        </div>
    )
}

export default ServerInfoField;
