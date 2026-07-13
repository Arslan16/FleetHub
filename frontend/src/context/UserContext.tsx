import { createContext, useState, useContext } from "react";

export interface User {
    id: number;
    login: string;
    role: string;
}

interface UserContextType {
    user: User | null;
    setUser: React.Dispatch<React.SetStateAction<User | null>>;
}

interface UserProviderProps {
    children: React.ReactNode;
}


export const UserContext = createContext<UserContextType | null>(null);


export default function UserProvider({ children }: UserProviderProps) {

    const [user, setUser] = useState<User | null>(null);

    return (
        <UserContext.Provider
            value={{
                user,
                setUser
            }}
        >
            {children}
        </UserContext.Provider>
    );
}


export function useUser() {
    const context = useContext(UserContext);

    if (!context) {
        throw new Error("useUser должен использоваться внутри UserProvider");
    }

    return context;
}

