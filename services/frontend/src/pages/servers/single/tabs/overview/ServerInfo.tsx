import { useQuery } from "@tanstack/react-query";
import { Pencil, Check, X, Info } from "lucide-react"
import { useState, useEffect } from "react";
import DefaultButton from "../../../../../components/DefaultButton";
import type { Field } from "../../../../../types/field";
import type { Server } from "../../../../../types/server";
import { useServer } from "../../../../../context/ServerContext";
import { getOverviewServerFileds, updateServerInfo } from "../../../../../api/fleet"
import ServerInfoField from "./ServerInfoField";


function ServerInfo() {
    let [editing, setEditing] = useState<boolean>(false);
    const { server, setServer } = useServer();
    const [temporaryFormData, setTemporaryFormData] = useState<Server | null>(null);

    const [ message, setMessage ] = useState<string>("");
    const {data: fields = []} = useQuery<Field[]>(
        {
            queryKey: ["overview-server-fields"],
            queryFn: getOverviewServerFileds,
            enabled: !!server
        }
    );
    async function onSaveClick() {
        if ( temporaryFormData ) {
            const response = await updateServerInfo(temporaryFormData)
            setEditing(false);
            if (!response.ok) {
                setMessage(response.error ?? "Ошибка! Обновление не удалось")
                if (server) setTemporaryFormData(server);
            } else {
                setServer(temporaryFormData);
                setMessage("Обновление успешно");
            };

            setTimeout(() => {
                setMessage("");
            }, 3000);
        }
    }
    useEffect(() => {
        if (server) setTemporaryFormData(server);
    }, [server]);

    return (
        <div className="luxe-card rounded-2xl p-6">
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                    <Info size={16} className="default-text-accent" />
                    <h2 className="font-display font-bold text-zinc-100">
                        Информация о сервере
                    </h2>
                </div>

                {
                    editing ?
                        <div className="flex gap-2">
                            <button
                                className="luxe-btn-ghost px-3! py-2! text-sm"
                                onClick={
                                    () => {
                                        setEditing(false);
                                        if (server) setTemporaryFormData(server);
                                    }
                                }
                            >
                                <X size={14} />
                                Отмена
                            </button>

                            <DefaultButton onClick={onSaveClick}>
                                <Check size={14} />
                                Сохранить
                            </DefaultButton>
                        </div>
                    :
                        <button
                            className="luxe-btn-ghost px-3! py-2!"
                            onClick={ () => {setEditing(!editing)}}
                        >
                            <Pencil size={15} />
                        </button>
                }
            </div>

            <div className="mt-5 flex flex-col divide-y divide-white/5">
                {
                    fields.map((field) => (
                        <ServerInfoField
                            key={field.name}
                            editing={editing}
                            field={field}
                            temporaryFormData={temporaryFormData}
                            setTemporaryFormData={setTemporaryFormData}
                        />
                    ))
                }
            </div>

            {
                message && (
                    <div className="mt-4 rounded-lg bg-[#e3b567]/10 border border-[#e3b567]/25 px-3 py-2 text-center text-sm font-medium default-text-accent">
                        { message }
                    </div>
                )
            }
        </div>
    )
}

export default ServerInfo;