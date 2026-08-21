import type { Server } from "./server";


export interface Field {
    name: keyof Server['editable'] | keyof Server['static'];
    type: string;
    label: string;
    required?: boolean;
    default?: string | number;
    unit?: string
}
