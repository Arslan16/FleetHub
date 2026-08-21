import { KeyRound } from "lucide-react"
import { useState, useEffect} from "react";
import AccentButton from "../../../../../components/AccentButton";
import DefaultButton from "../../../../../components/DefaultButton";
import { useServer } from "../../../../../context/ServerContext";
import { sendGenTokenRequest, sendRevokeTokenRequest } from "../../../../../api/agent-gateway";
import { useAgent } from "../../../../../context/AgentContex";
import { sendGetAgentInfo, downloadAgent } from "../../../../../api/agent-gateway";


function AgentInfo() {
    const { server } = useServer();
    const { agent, setAgent} = useAgent();
    let [ agentHasRegisteredToken, SetAgentHasRegisteredToken] = useState<boolean>(false);

    async function onDownloadAgentClick() {
        const agentFile = await downloadAgent();
        const url = URL.createObjectURL(agentFile);

        const link = document.createElement("a");
        link.href = url;
        link.download = "fleethub-agent";

        document.body.appendChild(link);
        link.click();
        link.remove();

        URL.revokeObjectURL(url);
    }

    async function onGenAgentTokenClick() {
        if (server == null) return;

        const token = await sendGenTokenRequest(server.static.id);

        setAgent(prev => ({
            ...prev,
            token,
        }));
    }

    async function onRevokeAgentToken() {
        if (server != null ) {
            const responseData = await sendRevokeTokenRequest(server.static.id)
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
        async function setExistedToken() {
            if ( server != null ) {
                let agentInfo = await sendGetAgentInfo(server.static.id)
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
        <div className="luxe-card rounded-2xl p-6">
            <div className="flex items-center gap-2.5 mb-5">
                <KeyRound size={16} className="default-text-accent" />
                <h2 className="font-display font-bold text-zinc-100">
                    Информация об агенте
                </h2>
            </div>

            <div className="flex gap-3 sm:flex-row sm:items-center">
                <input
                    value={ agent?.token ?? ""}
                    type="text" readOnly
                    className="luxe-input font-mono-luxe text-sm sm:flex-1"
                    placeholder="Авторизационный токен"
                    onChange={(e) => console.log(e)}
                />
                <div className="flex gap-3">
                {
                    agentHasRegisteredToken ? (
                        <AccentButton onClick={ onRevokeAgentToken }>
                            Отозвать токен
                        </AccentButton>
                    ) : (

                        <AccentButton onClick={ onGenAgentTokenClick }>
                            Сгенерировать токен
                        </AccentButton>
                    )
                }
                
                <DefaultButton onClick={ onDownloadAgentClick }>
                    Скачать агента
                </DefaultButton>
                </div>
            </div>
        </div>
    )
}


export default AgentInfo;
