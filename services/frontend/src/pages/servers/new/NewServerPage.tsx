import { useEffect, useState } from "react";
import axios from "axios";
import { ArrowLeft, PlusCircle } from "lucide-react";

import DefaultButton from "../../../components/DefaultButton";
import { usePage } from "../../../context/PageContext";
import type { Field } from "../../../types/field";


function NewServerPage() {
    const { setPage } = usePage();
    const [fields, setFields] = useState<Field[]>([]);
    const [formData, setFormData] = useState<Record<string, any>>({});

    async function createServer() {
        // Доделать обработку ответа от сервиса серверов и сделать отображение списка внутри приложения
        try {
            await axios.post(
                `${import.meta.env.VITE_FLEET_SERVICE_URL}/create`,
                formData,
                {
                    withCredentials: true
                }
            )
            setPage("servers");
        } catch (error) {
            console.error(error);
        }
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
        <div className="luxe-animate-in">
            <div className="flex items-center gap-4 border-b border-white/5 px-6 pt-6 pb-6">
                <button
                    className="luxe-btn-ghost !px-3 !py-2 text-sm"
                    onClick={ () => setPage("servers") }
                >
                    <ArrowLeft size={15} />
                    Назад
                </button>

                <div>
                    <p className="luxe-kicker">Новый узел</p>
                    <h2 className="font-display text-xl font-bold text-zinc-100">
                        Создание нового сервера
                    </h2>
                </div>
            </div>

            <div className="mx-auto flex max-w-xl flex-col gap-5 p-6">
                {
                    fields.map((field) => (
                        <div key={field.name}>
                            <label className="luxe-kicker mb-2 block">
                                {field.label}
                            </label>

                            <input
                                className="luxe-input"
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

            <div className="flex justify-center pb-8">
                <DefaultButton onClick={ createServer }>
                    <PlusCircle size={16} />
                    Создать сервер
                </DefaultButton>
            </div>
        </div>
    );
}


export default NewServerPage;
