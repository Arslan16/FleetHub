import { useQuery } from "@tanstack/react-query";
import { Pencil, KeyRound, Check, X, Info } from "lucide-react"
import { useState, useEffect } from "react";
import DefaultButton from "../../../../../components/DefaultButton";
import ServerActions from "../../ServerActions";
import type { Field } from "../../../../../types/field";
import type { Server } from "../../../../../types/server";
import { useServer } from "../../../../../context/ServerContext";
import { getCreateServerFileds, updateServerInfo } from "../../../../../api/fleet"
import { sendGenTokenRequest, sendGetAgentInfo, sendRevokeTokenRequest } from "../../../../../api/agent-gateway";
import { useAgent } from "../../../../../context/AgentContex";


interface ServerHeaderProps {
    editing: boolean;
    setEditing: React.Dispatch<React.SetStateAction<boolean>>;
}


function Overview({editing, setEditing}: ServerHeaderProps) {
    const [temporaryFormData, setTemporaryFormData] = useState<Server | null>(null);
    const { server, setServer } = useServer();
    const [ message, setMessage ] = useState<string>("");
    const { agent, setAgent} = useAgent();
    let [ agentHasRegisteredToken, SetAgentHasRegisteredToken] = useState<boolean>(false);

    const {
        data: fields = []
    } = useQuery<Field[]>(
        {
            queryKey: ["create-server-fields"],
            queryFn: getCreateServerFileds,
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

    async function onGenAgentTokenClick() {
        if (server == null) return;

        const token = await sendGenTokenRequest(server.id);

        setAgent(prev => ({
            ...prev,
            token,
        }));
    }

    async function onRevokeAgentToken() {
        if (server != null ) {
            const responseData = await sendRevokeTokenRequest(server.id)
            if (responseData.ok === true) {
                setAgent(prev => ({
                    ...prev,
                    token: null,
                }));
                SetAgentHasRegisteredToken(false);
            }
        }
    }

    useEffect(() => {
        if (server) setTemporaryFormData(server);
    }, [server]);

    useEffect(() => {
        async function setExistedToken() {
            if ( server != null ) {
                let agentInfo = await sendGetAgentInfo(server.id)
                if (agentInfo != null) {
                    setAgent(agentInfo);
                    SetAgentHasRegisteredToken(true);
                } else {
                    setAgent({id: null, token: null});
                    SetAgentHasRegisteredToken(false);
                }
            }
        }
        setExistedToken()
    }, [server]);

    return (
        <div className="flex flex-col gap-6">
            <ServerActions />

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
                                    className="luxe-btn-ghost !px-3 !py-2 text-sm"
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
                                className="luxe-btn-ghost !px-3 !py-2"
                                onClick={ () => {setEditing(!editing)}}
                            >
                                <Pencil size={15} />
                            </button>
                    }
                </div>

                <div className="mt-5 flex flex-col divide-y divide-white/5">
                    {
                        fields.map((field) => (
                            <div
                                key={field.name}
                                className="grid grid-cols-2 items-center py-3"
                            >
                                <span className="luxe-kicker !text-zinc-400 !normal-case !tracking-normal !text-sm !font-medium">
                                    {field.label}
                                </span>

                                {
                                    editing
                                        ? (
                                            <input
                                                className="luxe-input !py-1.5 text-sm"
                                                value={temporaryFormData?.[field.name] ?? ""}
                                            onChange={(e) => {
                                                setTemporaryFormData(prev => {
                                                    if (!prev) return prev;

                                                    return {
                                                        ...prev,
                                                        [field.name]: e.target.value
                                                    };
                                                });
                                            }}
                                            />
                                        )
                                        : (
                                            <span className="font-mono-luxe text-sm text-zinc-200">
                                                {server?.[field.name] ?? ""}
                                            </span>
                                        )
                                }
                            </div>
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

            <div className="luxe-card rounded-2xl p-6">
                <div className="flex items-center gap-2.5 mb-5">
                    <KeyRound size={16} className="default-text-accent" />
                    <h2 className="font-display font-bold text-zinc-100">
                        Информация об агенте
                    </h2>
                </div>

                <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                    <input
                        value={ agent?.token ?? ""}
                        type="text" readOnly
                        className="luxe-input font-mono-luxe text-sm sm:flex-1"
                        placeholder="Авторизационный токен"
                        onChange={(e) => console.log(e)}
                    />
                    {
                        agentHasRegisteredToken ? (
                            <button
                                className="luxe-btn-ghost !px-4 !py-2.5 text-sm hover:!border-[#f2596b]/40 hover:!text-[#f2596b] hover:!bg-[#f2596b]/10 shrink-0"
                                onClick={ onRevokeAgentToken }
                            >
                                Отозвать токен
                            </button>
                        ) : (
                            <div className="shrink-0">
                                <DefaultButton onClick={ onGenAgentTokenClick }>
                                    Сгенерировать токен
                                </DefaultButton>
                            </div>
                        )
                    }
                </div>
            </div>
        </div>
    )
}


export default Overview;
