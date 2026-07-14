import axios from "axios";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import DefaultButton from "../components/DefaultButton";


function Register() {
    const [login, setLogin] = useState("");
    const [password, setPassword] = useState("");
    const [loginWarn, setLoginWarn] = useState("");
    const [passwordWarn, setPasswordWarn] = useState("");
    const navigate = useNavigate();

    async function register() {
        setLoginWarn("");
        setPasswordWarn("");
        let hasError: boolean = false;
        

        if (login.length <= 3) {
            setLoginWarn("Логин должен быть больше 3 символов!");
            hasError = true;
        }
        if (password.length <= 5) {
            setPasswordWarn("Пароль должен быть больше 5 символов!")
            hasError = true;
        }
        
        if (!hasError) {
            try {
                const response = await axios.post(
                    `${import.meta.env.VITE_AUTHORIZE_SERVICE_URL}/register`,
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
    }

    return (
        <>
            <div className="mx-60 mt-50 py-20 bg-white rounded-2xl">
                <h3 className="text-2xl font-bold text-center">Добро пожаловать</h3>

                <div className="flex flex-col gap-4 mx-30">
                    <label htmlFor="register">
                        Логин:
                    </label>
                    <input
                        id="register"
                        className="border rounded p-2"
                        value={login}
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
                        value={password}
                        onChange={(event) => setPassword(event.target.value)}
                    />
                    <p id="password-warn"> {passwordWarn} </p>

                    <Link to="/login" className="text-blue-700 text-center" >Логин</Link>
                    <DefaultButton onClick={register}>Зарегестрироваться</DefaultButton>
                </div>
            </div>
        </>
    );
}

export default Register;
