function WorkFrameLayout({ children }: React.PropsWithChildren) {
    return (
        <div
            className="
                default-background ml-10 w-full rounded-2xl
                shadow-2xl shadow-black/40 text-zinc-100
            "
        >
            {children}
        </div>
    );
}

export default WorkFrameLayout;
