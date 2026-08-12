import axios from "axios";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import DefaultButton from "../../components/DefaultButton";


function Register() {
    const [login, setLogin] = useState("");
    const [password, setPassword] = useState("");
    const [loginWarn, setLoginWarn] = useState("");
    const [passwordWarn, setPasswordWarn] = useState("");

    const navigate = useNavigate();

    async function register() {
        setLoginWarn("");
        setPasswordWarn("");

        let hasError = false;

        if (login.length <= 3) {
            setLoginWarn("Логин должен быть больше 3 символов!");
            hasError = true;
        }

        if (password.length <= 5) {
            setPasswordWarn("Пароль должен быть больше 5 символов!");
            hasError = true;
        }

        if (hasError) return;

        try {
            const response = await axios.post(
                `${import.meta.env.VITE_AUTHORIZE_SERVICE_URL}/register`,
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
                    Создание аккаунта
                </p>

                <div className="flex flex-col gap-5">

                    <div>
                        <label
                            htmlFor="register"
                            className="block mb-2 text-sm text-zinc-300"
                        >
                            Логин
                        </label>

                        <input
                            id="register"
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
                        to="/login"
                        className="text-center text-indigo-400 hover:text-indigo-300 transition"
                    >
                        Уже есть аккаунт?
                    </Link>

                    <DefaultButton onClick={register}>
                        Зарегистрироваться
                    </DefaultButton>

                </div>
            </div>
        </div>
    );
}

export default Register;