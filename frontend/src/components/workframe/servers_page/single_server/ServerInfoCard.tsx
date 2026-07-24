import axios from "axios";
import { useState, useEffect } from "react";
import type { Server } from "../../../../types/server";
import type { Field } from "../../../../types/field";

interface ServerInfoCardProps {
    server: Server;
    editing: boolean;
}

function ServerInfoCard({ server, editing }: ServerInfoCardProps) {
    const [formData, setFormData] = useState<Record<string, any>>({});
    const [fields, setFields] = useState<Field[]>([]);

    useEffect(() => {
        async function getFields() {
            try {
                const response = await axios.get(
                    `${import.meta.env.VITE_FLEET_SERVICE_URL}/create`,
                    {
                        withCredentials: true
                    }
                );

                setFields(response.data.fields);

            } catch (error) {
                console.log(error);
            }
        }

        getFields();

    }, []);

    return (
        <>
            <div className="mx-10 flex flex-col">
            {
                fields.map((field) => (
                    <div
                        key={field.name}
                        className="grid grid-cols-2 py-2 border-b border-gray-100"
                    >
                        <span className="font-semibold">
                            {field.label}
                        </span>

                        {
                            editing
                                ? (
                                    <input
                                        className="border rounded px-2"
                                        value={server[field.name]}
                                        onChange={(e) =>
                                            setFormData({
                                                ...formData,
                                                [field.name]: e.target.value
                                            })
                                        }
                                    />
                                )
                                : (
                                    <span>
                                        {server[field.name]}
                                    </span>
                                )
                        }
                    </div>
                ))
            }
        </div>
    </>
    );
}

export default ServerInfoCard;