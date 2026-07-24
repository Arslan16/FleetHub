import axios from "axios";
import { useEffect, useState } from "react";
import type { Server } from "../../../types/server";
import { usePage } from "../../../context/PageContext"
import { useServer } from "../../../context/ServerContex";
import DefaultButton from "../../DefaultButton";
import SingleServerCard from "./SingleServerCard";


function ServersFrame() {
    const { setPage } = usePage();
    const [servers, setServers] = useState<Server[]>([]);
    const { setServerId } = useServer();

    useEffect(() => {
        async function getServers() {
            const response = await axios.get(
                `${import.meta.env.VITE_FLEET_SERVICE_URL}/list`,
                {
                    withCredentials: true
                }
            )
            setServers(response.data)
        }
        getServers()
    }, [])
    return (
        <div>
            <div className="pb-5">
                <div className="flex justify-end pt-5 pr-5">
                    <DefaultButton onClick={() => setPage("add_server")}>Добавить сервер</DefaultButton>
                </div>
            </div>
            <div className="flex flex-col gap-4">
                {
                    servers.map((server) => (
                        <SingleServerCard
                            key={ server.id }
                            server={ server }
                            onClick={ () => { 
                                    console.log(`onClick SingleServerCard ${server.id}`)
                                    setServerId(server.id);
                                    setPage("single_server");
                                } 
                            }
                        />
                    ))
                }
            </div>
        </div>
    )
}

export default ServersFrame;