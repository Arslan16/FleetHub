import { createContext, useContext, useState } from "react";


interface ServerContextType {
    serverId: number | undefined;
    setServerId: React.Dispatch<React.SetStateAction<number | undefined>>;
}


const ServerContext = createContext<ServerContextType | null>(null);


export function ServerProvider({ children }: { children: React.ReactNode }) {
    const [serverId, setServerId] = useState<number>();

    return (
        <ServerContext.Provider
            value={{
                serverId,
                setServerId
            }}
        >
            { children }
        </ServerContext.Provider>
    )
}


export function useServer() {
    const context = useContext(ServerContext);
    if (!context) {
        throw new Error("useServer должен использоваться внутри ServerContext")
    }
    return context;
}
