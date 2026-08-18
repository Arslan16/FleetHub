import { KeyRound } from "lucide-react"
import { useState, useEffect} from "react";
import DefaultButton from "../../../../../components/DefaultButton";
import { useServer } from "../../../../../context/ServerContext";
import { sendGenTokenRequest, sendRevokeTokenRequest } from "../../../../../api/agent-gateway";
import { useAgent } from "../../../../../context/AgentContex";
import { sendGetAgentInfo } from "../../../../../api/agent-gateway";


function AgentInfo() {
    const { server } = useServer();
    const { agent, setAgent} = useAgent();
    let [ agentHasRegisteredToken, SetAgentHasRegisteredToken] = useState<boolean>(false);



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
    )
}


export default AgentInfo;
