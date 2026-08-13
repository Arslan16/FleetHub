import { createContext, useContext, useState } from "react";
import type { AgentInfo } from "../types/agentInfo";

interface AgentContextType {
    agent: AgentInfo | undefined;
    setAgent: React.Dispatch<React.SetStateAction<AgentInfo>>;
}


const AgentContext = createContext<AgentContextType | null>(null);


export function AgentProvider({ children }: { children: React.ReactNode }) {
    const [agent, setAgent] = useState<AgentInfo>({
        id: null,
        token: null,
    });

    return (
        <AgentContext.Provider
            value={{
                agent,
                setAgent
            }}
        >
            { children }
        </AgentContext.Provider>
    )
}


export function useAgent() {
    const context = useContext(AgentContext);
    if (!context) {
        throw new Error("useAgent должен использоваться внутри AgentContext")
    }
    return context;
}
