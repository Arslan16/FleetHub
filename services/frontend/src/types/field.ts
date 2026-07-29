import type { Server } from "./server";


export interface Field {
    name: keyof Server;
    type: string;
    label: string;
    required?: boolean;
    default?: string | number;
}