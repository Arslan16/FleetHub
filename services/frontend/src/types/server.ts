export interface Server {
    editable : {
        domain: string,
        ipv4: string,
        ipv6: string
    },
    static: {
        id: number,
        os: string | null,
        status: string | null,
        cpu_cores: number | null,
        cpu_max_frequency_ghz: number | null,
        ram_total_bytes: number | null,
        disk_total_bytes: number | null,
        created_at: string | null,
    }
}
