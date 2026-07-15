type SingleServerCardProps = {
    domain: string;
    status: string;
    ipv4: string;
    ipv6: string;
    os: string;
};

function SingleServerCard({
    domain,
    status,
    ipv4,
    ipv6,
    os
}: SingleServerCardProps) {
    return (
        <div className="flex items-center gap-6 rounded-xl border border-gray-200 bg-white mx-5 px-5 py-3 shadow-sm transition hover:shadow-md">
            <div>
                <span className="font-semibold">Domain:</span> {domain}
            </div>

            <div>
                <span className="font-semibold">Status:</span> {status}
            </div>

            <div>
                <span className="font-semibold">IPv4:</span> {ipv4}
            </div>

            <div>
                <span className="font-semibold">IPv6:</span> {ipv6}
            </div>

            <div>
                <span className="font-semibold">OS:</span> {os}
            </div>
        </div>
    );
}

export default SingleServerCard;