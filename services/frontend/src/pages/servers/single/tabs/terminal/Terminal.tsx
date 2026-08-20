import { useState } from "react";

import ConnectionAuthorize from "./Authorize";
import Connection from "./Connection";


interface ConnectionData {
    host: string;
    port: number;
    username: string;
    password: string;
}


function Terminal() {
    const [connection, setConnection] =
        useState<ConnectionData | null>(null);

    function onConnect(
        host: string,
        port: number,
        username: string,
        password: string,
    ) {
        setConnection({
            host,
            port,
            username,
            password,
        });
    }

    if (!connection) {
        return (
            <ConnectionAuthorize
                onConnect={onConnect}
            />
        );
    }

    return (
        <Connection
            host={connection.host}
            port={connection.port}
            username={connection.username}
            password={connection.password}
        />
    );
}

export default Terminal;