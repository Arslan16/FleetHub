import { createContext, useContext, useState } from "react";
import type { Server } from "../types/server";

interface ServerContextType {
    server: Server | undefined;
    setServer: React.Dispatch<React.SetStateAction<Server | undefined>>;
}


const ServerContext = createContext<ServerContextType | null>(null);


export function ServerProvider({ children }: { children: React.ReactNode }) {
    const [server, setServer] = useState<Server | undefined>();

    return (
        <ServerContext.Provider
            value={{
                server,
                setServer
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
