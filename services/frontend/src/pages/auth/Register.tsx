import axios from "axios";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Crown, Sparkles, ArrowRight } from "lucide-react";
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
        <div className="relative flex min-h-screen items-center justify-center overflow-hidden px-6 py-10">

            <div className="pointer-events-none absolute -top-40 right-1/4 h-96 w-96 rounded-full bg-[#e3b567]/10 blur-[120px]" />
            <div className="pointer-events-none absolute -bottom-40 left-1/4 h-96 w-96 rounded-full bg-[#4fb8e8]/10 blur-[120px]" />

            <div className="luxe-animate-in relative grid w-full max-w-4xl overflow-hidden rounded-3xl luxe-panel panel-glow md:grid-cols-2">

                <div className="relative hidden flex-col justify-between overflow-hidden bg-gradient-to-br from-[#171308] via-[#0f0d08] to-[#0b0d12] p-10 md:flex">
                    <div className="pointer-events-none absolute inset-0 luxe-grid-bg opacity-60" />

                    <div className="relative z-10 flex items-center gap-3">
                        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#f3cd8a] via-[#e3b567] to-[#a97d34] shadow-[0_8px_20px_-6px_rgba(227,181,103,0.6)]">
                            <Crown size={18} className="text-[#201302]" />
                        </div>
                        <span className="font-display text-xl font-extrabold luxe-shimmer-text">
                            FleetHub
                        </span>
                    </div>

                    <div className="relative z-10">
                        <p className="luxe-kicker mb-3">Добро пожаловать в клуб</p>
                        <h2 className="font-display text-2xl font-bold leading-snug text-zinc-100">
                            Создайте аккаунт и получите
                            <br />
                            полный контроль над инфраструктурой.
                        </h2>
                        <div className="mt-6 flex items-center gap-2 text-sm text-zinc-400">
                            <Sparkles size={16} className="text-[#e3b567]" />
                            Мониторинг, агенты и серверы — в одном месте
                        </div>
                    </div>

                    <p className="relative z-10 text-xs text-zinc-600">
                        © {new Date().getFullYear()} FleetHub. Все права защищены.
                    </p>
                </div>

                <div className="p-8 sm:p-10">
                    <h1 className="font-display text-3xl font-extrabold text-zinc-100 text-center md:text-left">
                        FleetHub
                    </h1>

                    <p className="text-zinc-400 text-center md:text-left mt-2 mb-8">
                        Создание аккаунта
                    </p>

                    <div className="flex flex-col gap-5">

                        <div>
                            <label
                                htmlFor="register"
                                className="luxe-kicker block mb-2"
                            >
                                Логин
                            </label>

                            <input
                                id="register"
                                value={login}
                                onChange={(e) => setLogin(e.target.value)}
                                className="luxe-input"
                            />

                            <p className="mt-2 text-sm text-red-400">
                                {loginWarn}
                            </p>
                        </div>

                        <div>
                            <label
                                htmlFor="password"
                                className="luxe-kicker block mb-2"
                            >
                                Пароль
                            </label>

                            <input
                                id="password"
                                type="password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                className="luxe-input"
                            />

                            <p className="mt-2 text-sm text-red-400">
                                {passwordWarn}
                            </p>
                        </div>

                        <Link
                            to="/login"
                            className="flex items-center justify-center gap-1.5 text-center default-text-accent hover:text-[#f3cd8a] transition text-sm"
                        >
                            Уже есть аккаунт?
                            <ArrowRight size={14} />
                        </Link>

                        <DefaultButton onClick={register}>
                            Зарегистрироваться
                        </DefaultButton>

                    </div>
                </div>
            </div>
        </div>
    );
}

export default Register;
