import { useQuery } from "@tanstack/react-query";
import { Pencil } from "lucide-react"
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
    let [ agentHasToken, SetAgentHasToken] = useState<boolean>(false);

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
        if (server != null ) {
            let token = await sendGenTokenRequest(server.id)
            setAgent(prev => {
                if (!prev) return prev;
                return {
                    ...prev,
                    token: token
                }
            });
        }
    }

    async function onRevokeAgentToken() {
        if (server != null ) {
            const responseData = await sendRevokeTokenRequest(server.id)
            if (responseData.ok === true) {
                setAgent(prev => {
                    if (!prev) return prev;
                    return {
                        ...prev,
                        token: ""
                    }
                });
                SetAgentHasToken(false);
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
                    SetAgentHasToken(true);
                }
            }
        }
        setExistedToken()
    }, [server]);

    return (
        <div>
            <ServerActions />
            <h2 className="flex justify-center font-bold">
                Информация о сервере
            </h2>

            <div className="flex justify-end">
                {
                    editing ?
                        <div className="flex gap-4">
                            <DefaultButton onClick={
                                () => {
                                    setEditing(false);
                                    if (server) setTemporaryFormData(server);
                                }
                            }>Отмена</DefaultButton>
                            <DefaultButton onClick={onSaveClick}>Сохранить</DefaultButton>
                        </div>
                    :
                        <button className="cursor-pointer py-2" onClick={ () => {setEditing(!editing)}}><Pencil/></button>
                }
            </div>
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
                                            className="default-border rounded px-2 py-1 my-1"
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
                                        <span className="px-2 py-1 my-1">
                                            {server?.[field.name] ?? ""}
                                        </span>
                                    )
                            }
                        </div>
                    ))
                }
                <span className="text-center font-bold">{ message }</span>
                <h2 className="flex justify-center font-bold my-5">
                    Информация об агенте
                </h2>
                <div className="flex gap-4 justify-between items-center">
                    <input
                        value={ agent?.token ?? ""}
                        type="text" readOnly
                        className="border rounded py-1 w-[70%]"
                        placeholder="Авторизационный токен"
                        onChange={(e) => console.log(e)}
                    />
                    {
                        agentHasToken ? (
                            <DefaultButton onClick={ onRevokeAgentToken }>Отозвать токен</DefaultButton>
                            
                        ) : (
                            <DefaultButton onClick={ onGenAgentTokenClick }>Сгенерировать авторизационный токен агента</DefaultButton>
                        )
                    }
                </div>
            </div>
        </div>
    )
}


export default Overview;