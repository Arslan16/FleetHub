import { createContext, useContext, useState } from "react";

export type Page =
    | "servers"
    | "monitoring"
    | "add_server"
    | "single_server"
    | "empty";

interface PageContextType {
    page: Page
    setPage: React.Dispatch<React.SetStateAction<Page>>;
}


const PageContext = createContext<PageContextType | null>(null);


export function PageProvider({ children }: { children: React.ReactNode }) {
    const [page, setPage] = useState<Page>("empty");

    return (
        <PageContext.Provider
            value={{
                page,
                setPage
            }}
        >
            { children }
        </PageContext.Provider>
    )
}


export function usePage() {
    const context = useContext(PageContext);
    if (!context) {
        throw new Error("usePage должен использоваться внутри PageProvider")
    }
    return context;
}
