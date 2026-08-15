function WorkFrameLayout({ children }: React.PropsWithChildren) {
    return (
        <div
            className="
                relative luxe-panel panel-glow ml-10 w-full overflow-hidden rounded-2xl
                shadow-2xl shadow-black/40 text-zinc-100
            "
        >
            <div className="pointer-events-none absolute inset-x-0 top-0 h-40 luxe-grid-bg" />

            <div className="relative z-10">
                {children}
            </div>
        </div>
    );
}

export default WorkFrameLayout;
