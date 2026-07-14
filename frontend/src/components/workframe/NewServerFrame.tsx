import { useEffect, useState } from "react";
import axios from "axios";

import DefaultButton from "../DefaultButton";
import { usePage } from "../../context/PageContext";


interface Field {
    name: string;
    type: string;
    label: string;
    required?: boolean;
    default?: string | number;
}

function NewServerFrame() {
    const { setPage } = usePage();
    const [fields, setFields] = useState<Field[]>([]);
    const [formData, setFormData] = useState<Record<string, any>>({});

    async function createServer() {
        // Доделать обработку ответа от сервиса серверов и сделать отображение списка внутри приложения
        // try {
        //     const response = await axios.post(
        //         `${import.meta.env.VITE_FLEET_SERVICE_URL}/create`,
        //         formData,
        //         {
        //             withCredentials: true
        //         }
        //     )
        // } catch (error) {
        //     console.error(error);
        // }
    }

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
        <div>
            <div className="grid grid-cols-3 items-center pt-5">
                <div className="pl-5">
                    <u className="cursor-pointer" onClick={ () => setPage("servers") }>Назад</u>
                </div>

                <h2 className="text-center font-bold">
                    Создание нового сервера
                </h2>
            </div>

            <div className="flex flex-col gap-4 p-5">
                {
                    fields.map((field) => (
                        <div key={field.name}>
                            <label>
                                {field.label}
                            </label>

                            <input
                                className="border rounded p-2 w-full"
                                type={field.type}
                                required={field.required}
                                defaultValue={field.default}
                                onChange={(event) =>
                                    setFormData({
                                        ...formData,
                                        [field.name]: event.target.value
                                    })
                                }
                            />
                        </div>
                    ))
                }
            </div>
            <div className="flex justify-center pb-4">
                <DefaultButton onClick={ createServer }>Создать сервер</DefaultButton>
            </div>
        </div>
    );
}


export default NewServerFrame;
