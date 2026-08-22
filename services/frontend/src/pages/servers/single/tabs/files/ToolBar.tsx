import type { Dispatch, SetStateAction} from "react";
import { useRef } from "react";
import { RotateCw } from "lucide-react";
import {type FilesState} from "../../../../../types/files";
import { downloadFile, deleteFile, uploadFile, createDirectory, createFile, renameFile } from "../../../../../api/files";
import { useDialog } from "../../../../../context/DialogContext";
import DefaultButton from "../../../../../components/DefaultButton";
import AccentButton from "../../../../../components/AccentButton";


interface FilesToolBarProps {
    files: FilesState
    setFiles: Dispatch<SetStateAction<FilesState>>
    sessionId: string | null
    reloadDirectory: () => void
}


function FilesToolBar({files, setFiles, sessionId, reloadDirectory}: FilesToolBarProps) {
    const { showDialog, showInputDialog } = useDialog();
    const uploadInputRef = useRef<HTMLInputElement>(null);
    const onClickcreateFolder = async () => {
        if (!sessionId) {
            return;
        }

        const name = await showInputDialog({
            title: "Создать папку",
            description: "Введите название новой папки.",
            placeholder: "Название папки",
            confirmText: "Создать",
            cancelText: "Отмена",
        });

        if (!name?.trim()) {
            return;
        }

        await createDirectory({
            sessionId,
            path: files.currentPath,
            name: name.trim(),
        });

        await reloadDirectory();
    };

    const onClickCreateFile = async () => {
        if (!sessionId) {
            return;
        }

        const name = await showInputDialog({
            title: "Создать файл",
            description: "Введите название нового файла.",
            placeholder: "Название файла",
            confirmText: "Создать",
            cancelText: "Отмена",
        });

        if (!name?.trim()) {
            return;
        }

        await createFile({
            sessionId,
            path: files.currentPath,
            name: name.trim(),
        });

        await reloadDirectory();
    };

    const deleteSelected = async () => {
        if (!files.selected || sessionId == null) {
            return;
        }

        const confirmed = await showDialog({
                title: "Удалить?",
                description: "Это действие нельзя отменить.",
                confirmText: "Удалить",
                cancelText: "Отмена"
            })
        if (!confirmed) return;
        
        await deleteFile({sessionId, path: files.selected.path});
        setFiles((state) => ({
            ...state,
            selected: null
        }))
        reloadDirectory()
    };

    const renameSelected = async () => {
        const entry = files.selected;

        if (!entry || !sessionId) {
            return;
        }

        const name = await showInputDialog({
            title: "Переименовать",
            description: `Введите новое имя для «${entry.name}».`,
            placeholder: "Новое имя",
            defaultValue: entry.name,
            confirmText: "Переименовать",
            cancelText: "Отмена",
        });

        if (!name?.trim() || name.trim() === entry.name) {
            return;
        }

        await renameFile({
            sessionId,
            path: entry.path,
            name: name.trim(),
        });

        setFiles((state) => ({
            ...state,
            selected: null,
        }));

        await reloadDirectory();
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

    const handleUpload = async (
        event: React.ChangeEvent<HTMLInputElement>,
    ) => {
        console.log(`handleUpload start`)
        const selectedFile = event.target.files?.[0];

        if (!selectedFile || !sessionId) {
            return;
        }

        try {
            console.log(`handleUpload before upload`)
            await uploadFile({
                sessionId,
                path: files.currentPath,
                file: selectedFile,
            });
            console.log(`handleUpload after upload`)
            await reloadDirectory();
        } finally {
            event.target.value = "";
        }
    };
    const onUploadClick = () => {
        uploadInputRef.current?.click();
    };

    return (
        <div className="sticky top-0 z-20 flex shrink-0 items-center gap-2 border-b border-white/5 px-4 py-2">
            <AccentButton onClick={onUploadClick}>↑ Загрузить</AccentButton>

            <DefaultButton onClick={onClickcreateFolder}>+ Создать папку</DefaultButton>

            <DefaultButton onClick={onClickCreateFile}>+ Создать файл</DefaultButton>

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
                    onClick={reloadDirectory}
                    className="luxe-btn-ghost !h-9 !w-9 !rounded-lg !p-0 disabled:cursor-not-allowed disabled:opacity-30"
                    title="Обновить"
                >
                    <RotateCw size={15}/>
                </button>
            </div>
            <input
                ref={uploadInputRef}
                type="file"
                multiple
                className="hidden"
                onChange={handleUpload}
            />
        </div>
    )
}

export default FilesToolBar;
