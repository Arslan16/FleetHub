import axios from "axios";
import { useEffect, useState } from "react";

import type { Server } from "../../../types/server";
import { usePage } from "../../../context/PageContext";
import { useServer } from "../../../context/ServerContext";

import DefaultButton from "../../../components/DefaultButton";
import SingleServerCard from "./SingleServerCard";


function ServersFrame() {
    const { setPage } = usePage();
    const { setServer } = useServer();

    const [servers, setServers] = useState<Server[]>([]);
    const [search, setSearch] = useState("");


    useEffect(() => {
        async function getServers() {
            try {
                const response = await axios.get(
                    `${import.meta.env.VITE_FLEET_SERVICE_URL}/list`,
                    {
                        withCredentials: true
                    }
                );

                setServers(response.data);

            } catch (error) {
                console.error(error);
            }
        }

        getServers();

    }, []);


    const filteredServers = servers.filter((server) => {
        const query = search.toLowerCase();

        return [
            server.domain,
            server.ipv4,
            server.ipv6,
            server.os,
            server.status
        ]
        .filter(Boolean)
        .some(field => field.toLowerCase().includes(query));
    });

    return (
        <div>

            <div className="flex gap-4 justify-between items-center pt-5 px-5 pb-5">

                <input
                    className="default-border py-1 w-[150vh] px-2"
                    placeholder="Поиск сервера..."
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />

                <DefaultButton
                    onClick={() => setPage("add_server")}
                >
                    Добавить сервер
                </DefaultButton>

            </div>


            <div className="flex flex-col gap-4">

                {
                    filteredServers.length > 0
                        ?
                        filteredServers.map((server) => (
                            <SingleServerCard
                                key={server.id}
                                server={server}
                                onClick={() => {
                                    setServer(server);
                                    setPage("single_server");
                                }}
                            />
                        ))
                        :
                        (
                            <div className="text-center text-gray-500 py-10">
                                Серверы не найдены
                            </div>
                        )
                }

            </div>
        </div>
    )
}


export default ServersFrame;