import ConnectionAuthorize from "./Authorize";
import Connection from "./Connection";
import type { ConnectionData } from "../../../../../types/ssh";
import type React from "react";

interface TerminalProps {
    setSessionId: (arg0: string) => void
    connection: ConnectionData | null,
    setConnection: React.Dispatch<ConnectionData>
}


function Terminal({setSessionId, connection, setConnection}: TerminalProps) {

    function onConnect(
        host: string,
        port: number,
        username: string,
        password: string,
    ) {
        setConnection(
            {
                host,
                port,
                username,
                password,
            }
        );
    }

    if (!connection) {
        return (
            <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-white/10 text-center text-zinc-500"> 
                <ConnectionAuthorize
                    onConnect={onConnect}
                />
            </div>
        );
    }

    return (
        <div className="flex flex-col items-center gap-2 rounded-2xl border border-dashed border-white/10 text-center text-zinc-500"> 
            <Connection
                setSessionId={setSessionId}
                host={connection.host}
                port={connection.port}
                username={connection.username}
                password={connection.password}
            />
        </div>
    );
}

export default Terminal;