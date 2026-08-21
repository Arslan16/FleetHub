import {
    useCallback,
    useEffect,
    useMemo,
    useRef,
    useState,
} from "react";

import type {
    FileEntry,
    FilesState,
} from "../../../../../types/files";

import FilesHeader from "./Header";
import FilesToolBar from "./ToolBar";
import FilesStatusBar from "./StatusBar";

import { getFiles } from "../../../../../api/files";


function formatSize(size: number): string {
    if (size === 0) {
        return "—";
    }

    if (size < 1024) {
        return `${size} B`;
    }

    if (size < 1024 * 1024) {
        return `${(size / 1024).toFixed(1)} KB`;
    }

    if (size < 1024 * 1024 * 1024) {
        return `${(size / 1024 / 1024).toFixed(1)} MB`;
    }

    return `${(size / 1024 / 1024 / 1024).toFixed(1)} GB`;
}


function formatDate(value: string): string {
    return new Intl.DateTimeFormat("ru-RU", {
        dateStyle: "short",
        timeStyle: "short",
    }).format(new Date(value));
}

function normalizePath(path: string): string {
    const parts = path.split("/");
    const result: string[] = [];

    for (const part of parts) {
        if (!part || part === ".") {
            continue;
        }

        if (part === "..") {
            result.pop();
            continue;
        }

        result.push(part);
    }

    return "/" + result.join("/");
}


interface FilesProps {
    sessionId: string | null;
}


function Files({
    sessionId,
}: FilesProps) {
    const [files, setFiles] = useState<FilesState>({
        currentPath: "/",
        entries: [],
        selected: null,
    });

    const [loading, setLoading] = useState(true);

    const uploadInputRef =
        useRef<HTMLInputElement>(null);

    const breadcrumbs = useMemo(() => {
        const parts = files.currentPath
            .split("/")
            .filter(Boolean);

        return parts.map((name, index) => ({
            name,
            path: `/${parts
                .slice(0, index + 1)
                .join("/")}`,
        }));
    }, [files.currentPath]);

    const sortedEntries = useMemo(() => {
        return [...files.entries].sort((a, b) => {
            if (a.isDirectory !== b.isDirectory) {
                return a.isDirectory ? -1 : 1;
            }

            return a.name.localeCompare(b.name);
        });
    }, [files.entries]);

    const loadDirectory = useCallback(
        async (path: string) => {
            if (sessionId == null) {
                return;
            }

            setLoading(true);

            try {
                const response = await getFiles({
                    sessionId,
                    path: normalizePath(path),
                });

                setFiles((state) => ({
                    ...state,
                    currentPath: response.path,
                    entries: response.entries,
                    selected: null,
                }));
            } finally {
                setLoading(false);
            }
        },
        [sessionId],
    );

    useEffect(() => {
        void loadDirectory("/");
    }, []);

    const openDirectory = (
        entry: FileEntry,
    ) => {
        if (!entry.isDirectory) {
            return;
        }

        void loadDirectory(entry.path);
    };

    const navigateTo = (path: string) => {
        void loadDirectory(path);
    };

    const handleUpload = (
        event: React.ChangeEvent<HTMLInputElement>,
    ) => {
        const selectedFiles =
            event.target.files;

        if (!selectedFiles?.length) {
            return;
        }

        // TODO:
        // upload files to files.currentPath

        event.target.value = "";
    };

    return (
        <div className="luxe-animate-in flex h-full min-h-0 w-full min-w-0">
            <div className="luxe-panel flex h-full min-h-0 w-full min-w-0 flex-col overflow-hidden">

                <FilesHeader
                    navigateTo={navigateTo}
                    breadcrumbs={breadcrumbs}
                />

                <FilesToolBar
                    files={files}
                    setFiles={setFiles}
                    sessionId={sessionId}
                    uploadInputRef={uploadInputRef}
                />

                <div className="min-h-0 flex-1 overflow-auto">
                    <div className="min-w-[600px]">

                        <div className="grid grid-cols-[minmax(280px,1fr)_120px_180px] border-b border-white/5 px-4">
                            <div className="luxe-kicker px-2 py-2">
                                Name
                            </div>

                            <div className="luxe-kicker px-2 py-2 text-right">
                                Size
                            </div>

                            <div className="luxe-kicker px-2 py-2">
                                Modified
                            </div>
                        </div>

                        {loading ? (
                            <div className="flex h-32 items-center justify-center">
                                <span className="luxe-kicker">
                                    Loading
                                </span>
                            </div>
                        ) : sortedEntries.length === 0 ? (
                            <div className="flex h-40 flex-col items-center justify-center gap-1">
                                <span className="text-sm text-zinc-500">
                                    Directory is empty
                                </span>

                                <span className="text-xs text-zinc-700">
                                    Upload a file or create a folder
                                </span>
                            </div>
                        ) : (
                            sortedEntries.map(
                                (entry) => {
                                    const isSelected =
                                        files.selected?.path ===
                                        entry.path;

                                    return (
                                        <div
                                            key={entry.path}
                                            onClick={() =>
                                                setFiles(
                                                    (state) => ({
                                                        ...state,
                                                        selected:
                                                            entry,
                                                    }),
                                                )
                                            }
                                            onDoubleClick={() =>
                                                openDirectory(
                                                    entry,
                                                )
                                            }
                                            className={[
                                                "grid cursor-default grid-cols-[minmax(280px,1fr)_120px_180px] border-b border-white/[0.025] px-4 transition",
                                                isSelected
                                                    ? "bg-[rgba(227,181,103,0.08)]"
                                                    : "hover:bg-white/[0.025]",
                                            ].join(" ")}
                                        >
                                            <div className="flex min-w-0 items-center gap-3 px-2 py-2.5">
                                                <span
                                                    className={[
                                                        "flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border text-xs",
                                                        entry.isDirectory
                                                            ? "border-[rgba(227,181,103,0.2)] bg-[rgba(227,181,103,0.06)] text-[var(--gold-400)]"
                                                            : "border-white/5 bg-white/[0.025] text-zinc-500",
                                                    ].join(" ")}
                                                >
                                                    {entry.isDirectory
                                                        ? "DIR"
                                                        : "FILE"}
                                                </span>

                                                <span
                                                    className={[
                                                        "truncate text-sm",
                                                        isSelected
                                                            ? "text-[var(--gold-200)]"
                                                            : "text-zinc-300",
                                                    ].join(" ")}
                                                >
                                                    {entry.name}
                                                </span>
                                            </div>

                                            <div className="font-mono-luxe px-2 py-2.5 text-right text-xs text-zinc-600">
                                                {entry.isDirectory
                                                    ? "—"
                                                    : formatSize(
                                                          entry.size,
                                                      )}
                                            </div>

                                            <div className="font-mono-luxe px-2 py-2.5 text-xs text-zinc-500">
                                                {formatDate(
                                                    entry.modifiedAt,
                                                )}
                                            </div>
                                        </div>
                                    );
                                },
                            )
                        )}
                    </div>
                </div>

                <FilesStatusBar
                    files={files}
                />

                <input
                    ref={uploadInputRef}
                    type="file"
                    multiple
                    className="hidden"
                    onChange={handleUpload}
                />
            </div>
        </div>
    );
}

export default Files;