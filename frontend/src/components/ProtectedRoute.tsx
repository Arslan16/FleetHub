import { useEffect, useState } from "react";
import { Navigate, Outlet } from "react-router-dom";
import axios from "axios";


function ProtectedRoute() {
    const [authorized, setAuthorized] = useState<boolean | null>(null);
    useEffect(() => {

        async function checkAuth() {
            try {
                await axios.post(
                    `${import.meta.env.VITE_AUTHORIZE_SERVICE_URL}/check`,
                    {},
                    {
                        withCredentials: true
                    }
                );

                setAuthorized(true);

            } catch (error) {
                setAuthorized(false);
            }
        }
        checkAuth();

    }, []);

    if (authorized === null) {
        return <h1>Проверка авторизации...</h1>;
    }

    if (!authorized) {
        return <Navigate to="/login" replace />;
    }
    return <Outlet />;
}


export default ProtectedRoute;