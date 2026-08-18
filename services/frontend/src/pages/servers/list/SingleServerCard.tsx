import { Globe, Network, HardDrive, ChevronRight } from "lucide-react";
import type { Server } from "../../../types/server";


type SingleServerCardProps = {
    server: Server
    onClick: (id: number) => void
};


function getStatusBadgeClass(status: string) {
    const value = status?.toLowerCase() ?? "";

    if (value.includes("online") || value.includes("active") || value.includes("running")) {
        return "luxe-badge-online";
    }

    if (value.includes("offline") || value.includes("error") || value.includes("down")) {
        return "luxe-badge-offline";
    }

    return "luxe-badge-neutral";
}


function SingleServerCard({
    server,
    onClick
}: SingleServerCardProps) {
    return (
        <div
            className="luxe-card group flex cursor-pointer flex-col gap-4 rounded-xl px-6 py-4 sm:flex-row sm:items-center sm:gap-6"
            onClick={ () => { onClick(server.static.id) }}
        >
            <div className="flex items-center gap-3 sm:min-w-55">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-white/5 border border-white/5">
                    <Globe size={16} className="text-zinc-400" />
                </div>

                <div className="min-w-0">
                    <div className="truncate font-display font-semibold text-zinc-100">
                        {server.editable.domain}
                    </div>
                    <div className={`luxe-badge mt-1 ${getStatusBadgeClass(server.static.status ?? "")}`}>
                        <span className="luxe-badge-dot" />
                        {server.static.status}
                    </div>
                </div>
            </div>

            <div className="grid flex-1 grid-cols-3 gap-3 text-sm sm:grid-cols-4">
                <div className="flex flex-col">
                    <span className="luxe-kicker text-[0.6rem]!">Домен</span>
                    <span className="font-mono-luxe text-zinc-300">{server.editable.domain || "—"}</span>
                </div>

                <div className="flex flex-col">
                    <span className="luxe-kicker text-[0.6rem]!">IPv4</span>
                    <span className="font-mono-luxe text-zinc-300">{server.editable.ipv4 || "—"}</span>
                </div>

                <div className="flex flex-col">
                    <span className="luxe-kicker text-[0.6rem]!">IPv6</span>
                    <span className="font-mono-luxe truncate text-zinc-300">{server.editable.ipv6 || "—"}</span>
                </div>

                <div className="flex items-center gap-2">
                    <HardDrive size={14} className="text-zinc-600" />
                    <span className="text-zinc-300">{server.static.os}</span>
                </div>
            </div>

            <div className="hidden items-center gap-2 text-zinc-600 sm:flex">
                <Network size={14} />
            </div>

            <ChevronRight
                size={18}
                className="ml-auto text-zinc-600 transition group-hover:translate-x-0.5 group-hover:text-[#e3b567]"
            />
        </div>
    );
}

export default SingleServerCard;
