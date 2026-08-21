import type { Dispatch, SetStateAction, RefObject } from "react";
import {type FilesState} from "../../../../../types/files";
import { downloadFile } from "../../../../../api/files";


interface FilesToolBarProps {
    files: FilesState
    setFiles: Dispatch<SetStateAction<FilesState>>
    uploadInputRef: RefObject<HTMLElement | null>
    sessionId: string | null
}


function FilesToolBar({files, setFiles, uploadInputRef, sessionId}: FilesToolBarProps) {
    const goBack = () => {
        if (files.currentPath === "/") {
            return;
        }
    };

    const createFolder = () => {
        const name = window.prompt("Название папки");

        if (!name?.trim()) {
            return;
        }

        // TODO: Create directory through SSH API.
        console.log("Create directory:", name);
    };

    const deleteSelected = () => {
        if (!files.selected) {
            return;
        }

        if (!window.confirm(`Удалить "${files.selected.name}"?`)) {
            return;
        }

        setFiles((state) => ({
            ...state,
            selected: null
        }))
    };

    const renameSelected = () => {
        if (!files.selected) {
            return;
        }

        const name = window.prompt(
            "Новое имя",
            files.selected.name,
        );

        if (!name?.trim() || name === files.selected.name) {
            return;
        }

        // TODO: Rename through SSH API.
        console.log(
            "Rename:",
            files.selected.path,
            "->",
            name,
        );
    };

    const downloadSelected = async () => {
        const entry = files.selected;

        if (!entry || !sessionId) {
            return;
        }

        try {
            const blob = await downloadFile({
                sessionId,
                path: entry.path,
            });

            const url = URL.createObjectURL(blob);

            const link = document.createElement("a");
            link.href = url;
            link.download = entry.name;

            document.body.appendChild(link);
            link.click();
            link.remove();

            URL.revokeObjectURL(url);
        } catch (error) {
            console.error(
                "Failed to download file:",
                error,
            );
        }
    };

    const upload = () => {
        if (uploadInputRef != null) uploadInputRef.current?.click();
    };
    return (
        <div className="sticky top-0 z-20 flex shrink-0 items-center gap-2 border-b border-white/5 px-4 py-2">
            <button
                type="button"
                onClick={upload}
                className="luxe-btn-primary !rounded-lg !px-3 !py-1.5 text-sm"
            >
                ↑ Загрузить
            </button>

            <button
                type="button"
                onClick={createFolder}
                className="luxe-btn-ghost !rounded-lg !px-3 !py-1.5 text-sm"
            >
                + Создать папку
            </button>

            <div className="mx-1 h-5 w-px bg-white/5" />

            <button
                type="button"
                onClick={downloadSelected}
                disabled={
                    !files.selected
                }
                className="luxe-btn-ghost !rounded-lg !px-3 !py-1.5 text-sm disabled:cursor-not-allowed disabled:opacity-30"
            >
                ↓ Скачать
            </button>

            <button
                type="button"
                onClick={renameSelected}
                disabled={!files.selected}
                className="luxe-btn-ghost !rounded-lg !px-3 !py-1.5 text-sm disabled:cursor-not-allowed disabled:opacity-30"
            >
                Переименовать
            </button>

            <button
                type="button"
                onClick={deleteSelected}
                disabled={!files.selected}
                className="luxe-btn-ghost !rounded-lg !px-3 !py-1.5 text-sm disabled:cursor-not-allowed disabled:opacity-30"
            >
                Удалить
            </button>

            <div className="ml-auto">
                <button
                    type="button"
                    onClick={goBack}
                    disabled={files.currentPath === "/"}
                    className="luxe-btn-ghost !h-9 !w-9 !rounded-lg !p-0 disabled:cursor-not-allowed disabled:opacity-30"
                    title="Назад"
                >
                    ←
                </button>
            </div>
        </div>
    )
}

export default FilesToolBar;
