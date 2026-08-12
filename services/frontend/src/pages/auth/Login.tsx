import axios from "axios";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import DefaultButton from "../../components/DefaultButton";


function Login() {
    const [login, setLogin] = useState("");
    const [password, setPassword] = useState("");
    const [loginWarn, setLoginWarn] = useState("");
    const [passwordWarn, setPasswordWarn] = useState("");

    const navigate = useNavigate();

    async function log_in() {
        setLoginWarn("");
        setPasswordWarn("");

        try {
            const response = await axios.post(
                `${import.meta.env.VITE_AUTHORIZE_SERVICE_URL}/login`,
                {
                    login,
                    password,
                },
                {
                    withCredentials: true,
                }
            );

            if (response.status === 200) {
                navigate("/", { replace: true });
            }
        } catch (error) {
            if (axios.isAxiosError(error)) {
                setPasswordWarn(error.response?.data.error);
            }
        }
    }

    return (
        <div className="flex justify-center items-center min-h-screen">
            <div
                className="w-110 rounded-2xl default-background shadow-2xl shadow-black/50 p-10"
            >
                <h1 className="text-3xl font-bold text-zinc-100 text-center">
                    FleetHub
                </h1>

                <p className="text-zinc-400 text-center mt-2 mb-8">
                    Войдите в систему
                </p>

                <div className="flex flex-col gap-5">

                    <div>
                        <label
                            htmlFor="login"
                            className="block mb-2 text-sm text-zinc-300"
                        >
                            Логин
                        </label>

                        <input
                            id="login"
                            value={login}
                            onChange={(e) => setLogin(e.target.value)}
                            className="
                                default-accent w-full rounded-xl px-4
                                py-3 text-zinc-100 outline-none transition focus:border-indigo-500
                                focus:ring-2 focus:ring-indigo-500/20"
                        />

                        <p className="mt-2 text-sm text-red-400">
                            {loginWarn}
                        </p>
                    </div>

                    <div>
                        <label
                            htmlFor="password"
                            className="block mb-2 text-sm text-zinc-300"
                        >
                            Пароль
                        </label>

                        <input
                            id="password"
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            className="
                                default-accent w-full rounded-xl px-4
                                py-3 text-zinc-100 outline-none transition focus:border-indigo-500
                                focus:ring-2 focus:ring-indigo-500/20"
                        />

                        <p className="mt-2 text-sm text-red-400">
                            {passwordWarn}
                        </p>
                    </div>

                    <Link
                        to="/register"
                        className="text-center text-indigo-400 hover:text-indigo-300 transition"
                    >
                        Создать аккаунт
                    </Link>

                    <DefaultButton onClick={log_in}>
                        Войти
                    </DefaultButton>

                </div>
            </div>
        </div>
    );
}

export default Login;
