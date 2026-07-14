import axios from "axios";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import DefaultButton from "../components/DefaultButton";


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
                    password
                },
                {
                    withCredentials: true
                }
            );
            if (response.status === 200) {
                navigate("/", {replace: true})
            }
        } catch (error) {
            if (axios.isAxiosError(error)) {
                setPasswordWarn(
                    error.response?.data.error
                );
            }
        }
    }

    return (
        <>
            <div className="mx-60 mt-50 py-20 bg-white rounded-2xl">
                <h3 className="text-2xl font-bold text-center">Добро пожаловать</h3>

                <div className="flex flex-col gap-4 mx-30">
                    <label htmlFor="login">
                        Логин:
                    </label>
                    <input
                        id="login"
                        className="border rounded p-2"
                        value={ login }
                        onChange={(event) => setLogin(event.target.value)}
                    />
                    <p id="login-warn"> {loginWarn} </p>

                    <label htmlFor="password">
                        Пароль:
                    </label>
                    <input 
                        id="password"
                        type="password"
                        className="border rounded p-2"
                        value={ password }
                        onChange={(event) => setPassword(event.target.value)}
                    />
                    <p id="password-warn"> {passwordWarn} </p>

                    <Link to="/register" className="text-blue-700 text-center">Регистрация</Link>
                    <DefaultButton onClick={log_in}>Войти</DefaultButton>
                </div>
            </div>
        </>
    );
}

export default Login;
