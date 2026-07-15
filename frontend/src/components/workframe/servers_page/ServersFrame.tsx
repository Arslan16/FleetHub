import { useEffect, useState } from "react";
import { usePage } from "../../../context/PageContext"
import DefaultButton from "../../DefaultButton";
import SingleServerCard from "./SingleServerCard";
import axios from "axios";


interface Server {
    domain: string
    ipv4: string
    ipv6: string
    os: string
    agent_id: string
    status: string
    created_at: string
}


function ServersFrame() {
    const { setPage } = usePage();
    const [servers, setServers] = useState<Server[]>([]);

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
                            domain={ server.domain }
                            status={ server.status }
                            ipv4={ server.ipv4 }
                            ipv6={ server.ipv6 }
                            os={ server.os }
                        />
                    ))
                }
            </div>
        </div>
    )
}

export default ServersFrame;