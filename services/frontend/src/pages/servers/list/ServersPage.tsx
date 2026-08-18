import axios from "axios";
import { useEffect, useState } from "react";
import { Search, ServerCog } from "lucide-react";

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
            server.editable.domain,
            server.editable.ipv4,
            server.editable.ipv6,
            server.static.os ?? "",
            server.static.status ?? ""
        ]
        .filter(Boolean)
        .some(field => field.toLowerCase().includes(query));
    });

    return (
        <div className="luxe-animate-in">

            <div className="flex flex-col gap-5 border-b border-white/5 px-6 pt-6 pb-6 sm:flex-row sm:items-center sm:justify-between">

                <div className="flex items-center gap-3">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-linear-to-br from-[#e3b567]/20 to-transparent border border-[#e3b567]/25">
                        <ServerCog size={20} className="default-text-accent" />
                    </div>

                    <div>
                        <p className="luxe-kicker">Флот</p>
                        <h1 className="font-display text-xl font-bold text-zinc-100">
                            Серверы
                            <span className="ml-2 align-middle text-sm font-medium text-zinc-500">
                                {servers.length}
                            </span>
                        </h1>
                    </div>
                </div>

                <div className="flex flex-1 items-center gap-3 sm:justify-end">

                    <div className="relative w-full max-w-md">
                        <Search
                            size={16}
                            className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-zinc-500"
                        />

                        <input
                            className="luxe-input pl-10! text-sm"
                            placeholder="Поиск сервера..."
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                        />
                    </div>

                    <DefaultButton
                        onClick={() => setPage("add_server")}
                    >
                        + Добавить сервер
                    </DefaultButton>

                </div>

            </div>


            <div className="flex flex-col gap-3 p-6">

                {
                    filteredServers.length > 0
                        ?
                        filteredServers.map((server) => (
                            <SingleServerCard
                                key={server.static.id}
                                server={server}
                                onClick={() => {
                                    setServer(server);
                                    setPage("single_server");
                                }}
                            />
                        ))
                        :
                        (
                            <div className="flex flex-col items-center gap-3 rounded-2xl border border-dashed border-white/10 py-16 text-center text-zinc-500">
                                <ServerCog size={28} className="text-zinc-700" />
                                Серверы не найдены
                            </div>
                        )
                }

            </div>
        </div>
    )
}


export default ServersFrame;
