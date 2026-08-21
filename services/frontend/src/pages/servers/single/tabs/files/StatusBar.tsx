import type { FilesState } from "../../../../../types/files";


interface FilesStatusBarProps {
    files: FilesState
}


function FilesStatusBar({files}: FilesStatusBarProps) {
    return (
        <div className="flex h-7 shrink-0 items-center justify-between border-t border-white/5 px-4">
            <span className="font-mono-luxe text-[0.68rem] text-zinc-600">
                {files.entries.length}{" "}
                {files.entries.length === 1
                    ? "ITEM"
                    : "ITEMS"}
            </span>

            {files.selected && (
                <span className="font-mono-luxe max-w-[50%] truncate text-[0.68rem] text-zinc-600">
                    {files.selected.name}
                </span>
            )}
        </div>
    )
}

export default FilesStatusBar;
