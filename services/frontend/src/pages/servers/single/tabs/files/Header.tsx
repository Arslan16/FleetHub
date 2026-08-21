interface FilesHeaderProps {
    navigateTo: (arg0: string) => void;
    breadcrumbs: {
        name: string;
        path: string;
    }[]
}

function FilesHeader({navigateTo, breadcrumbs}: FilesHeaderProps) {
    return(
        <div className="flex shrink-0 items-center justify-between border-b border-white/5 px-4 py-3">
            <div className="flex min-w-0 items-center gap-3">
                <span className="luxe-badge luxe-badge-online">
                    <span className="luxe-badge-dot" />
                    SFTP
                </span>

                <div className="flex min-w-0 items-center gap-1 font-mono-luxe text-sm">
                    <button
                        type="button"
                        onClick={() => navigateTo("/")}
                        className="text-zinc-500 transition hover:text-zinc-200"
                    >
                        
                    </button>

                    {breadcrumbs.map((breadcrumb) => (
                        <div
                            key={breadcrumb.path}
                            className="flex min-w-0 items-center"
                        >
                            <span className="text-zinc-700">
                                /
                            </span>

                            <button
                                type="button"
                                onClick={() =>
                                    navigateTo(
                                        breadcrumb.path,
                                    )
                                }
                                className="max-w-48 truncate px-1 text-zinc-400 transition hover:text-[var(--gold-200)]"
                                title={breadcrumb.name}
                            >
                                {breadcrumb.name}
                            </button>
                        </div>
                    ))}
                </div>
            </div>

            <span className="luxe-kicker shrink-0">
                FILES
            </span>
        </div>
    )
}

export default FilesHeader;
