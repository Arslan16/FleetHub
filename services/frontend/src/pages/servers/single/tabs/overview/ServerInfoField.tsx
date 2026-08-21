import type { Field } from "../../../../../types/field";
import type { Server } from "../../../../../types/server";
import EditableField from "./EditableField";
import { useServer } from "../../../../../context/ServerContext";
import { bytesToMB } from "../monitoring/LineChart";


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

function normalizeStaticValue(temporaryFormData: Server | null, server: Server | undefined, field: Field) {
    if (temporaryFormData?.static && ! isEditableField(field.name, temporaryFormData.editable)) {
        let value = server?.static[field.name];
        if (value == null) return "Доступно после регистрации агента"
        if (field.unit == "Byte") {
            return bytesToMB(Number(value)).toFixed(0) + " MB";
        } else {
            return `${value} ${field.unit ?? ""}`
        }
    }
    return <></>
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
                <span className="font-mono-luxe text-sm text-zinc-200">
                    {
                        normalizeStaticValue(temporaryFormData, server, field)
                    }
                </span>
            }
        </div>
    )
}

export default ServerInfoField;
