import type { Server } from "../../../types/server";


type SingleServerCardProps = {
    server: Server
    onClick: (id: number) => void
};


function SingleServerCard({
    server,
    onClick
}: SingleServerCardProps) {
    return (
        <div
            className="flex items-center gap-6 rounded-xl default-border default-accent mx-5 px-5 py-3 shadow-sm transition hover:shadow-md"
            onClick={ () => { onClick(server.id) }}
        >
            <div>
                <span className="font-semibold">Domain:</span> {server.domain}
            </div>

            <div>
                <span className="font-semibold">Status:</span> {server.status}
            </div>

            <div>
                <span className="font-semibold">IPv4:</span> {server.ipv4}
            </div>

            <div>
                <span className="font-semibold">IPv6:</span> {server.ipv6}
            </div>

            <div>
                <span className="font-semibold">OS:</span> {server.os}
            </div>
        </div>
    );
}

export default SingleServerCard;