
export interface FileEntry {
    name: string;
    path: string;
    size: number;
    modifiedAt: string;
    isDirectory: boolean;
}

export interface FilesState {
    currentPath: string;
    entries: FileEntry[];
    selected: FileEntry | null;
}

export interface FilesResponse {
    path: string;
    entries: FileEntry[];
}