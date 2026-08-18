import type { Server } from "../../../../../types/server";


interface EditableFieldProps {
    editing: boolean;
    fieldName: string;
    fieldValue: string;
    setTemporaryFormData: React.Dispatch<React.SetStateAction<Server | null>>
}

function EditableField({editing, fieldName, fieldValue, setTemporaryFormData}: EditableFieldProps) {
    return (
        editing
    ? (
        <input
            className="luxe-input py-1.5! text-sm"
            value={fieldValue}
            onChange={(e) => {
            setTemporaryFormData(prev => {
                if (!prev) return prev;

            return {
                ...prev,
                editable: {
                    ...prev.editable,
                    [fieldName]: e.target.value
                }
            };

            });
                }
            }
        />
    )
    : (
        <span className="font-mono-luxe text-sm text-zinc-200">
            {fieldValue}
        </span>
    )
    )
}

export default EditableField;