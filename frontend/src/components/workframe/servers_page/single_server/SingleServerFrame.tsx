import { useEffect, useState } from "react";
import axios from "axios";

import ServerHeader from "./ServerHeader";
import ServerInfoCard from "./ServerInfoCard";
import ServerActions from "./ServerActions";
import { useServer } from "../../../../context/ServerContex";
import type { Server } from "../../../../types/server";


function SingleServerFrame() {
    const { serverId } = useServer();
    const [server, setServer] = useState<Server | null>(null);
    const [editing, setEditing] = useState(false);

    useEffect(() => {
        async function getServer() {
            if (serverId === null) {
                return;
            }

            try {
                const response = await axios.post(
                    `${import.meta.env.VITE_FLEET_SERVICE_URL}/get-full-info`,
                    {
                        id: serverId
                    },
                    {
                        withCredentials: true
                    }
                );

                setServer(response.data.server);

            } catch (error) {
                console.error(error);
            }
        }

        getServer();

    }, [serverId]);


    if (!server) {
        return (
            <div>
                Загрузка информации о сервере...
            </div>
        );
    }

    return (
        <>
            <ServerHeader editing={editing} setEditing={setEditing}/>

            <ServerInfoCard  server={ server } editing={ editing }/>

            <ServerActions />
        </>
    );
}

export default SingleServerFrame;