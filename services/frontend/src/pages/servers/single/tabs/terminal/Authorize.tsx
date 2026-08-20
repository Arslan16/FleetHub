import { useState, useEffect } from "react";
import { KeyRound } from "lucide-react";

import DefaultButton from "../../../../../components/DefaultButton";
import { useServer } from "../../../../../context/ServerContext";


interface ConnectionAuthorizeProps {
    onConnect: (
        host: string,
        port: number,
        username: string,
        password: string,
    ) => void;
}

function ConnectionAuthorize({
    onConnect,
}: ConnectionAuthorizeProps) {
    const {server} = useServer();
    const [host, setHost] = useState("");
    const [port, setPort] = useState("22");
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    useEffect(() => {
        if (!server) {
            return;
        }

        setHost(server.editable.domain);
    }, [server]);
    function handleConnect() {
        if (!host || !username || !password || !port) {
            return;
        }

        onConnect(host, Number(port), username, password);
    }

    return (
        <div className="luxe-animate-in">
            <div className="border-b border-white/5 px-6 pb-6">
                <p className="luxe-kicker">
                    SSH-подключение
                </p>

                <h2 className="font-display text-xl font-bold text-zinc-100">
                    Подключение к серверу
                </h2>
            </div>

            <div className="mx-auto flex max-w-xl flex-col gap-5 p-6">
                <div>
                    <label
                        htmlFor="ssh-host"
                        className="luxe-kicker mb-2 block"
                    >
                        Host
                    </label>

                    <input
                        id="ssh-host"
                        className="luxe-input"
                        type="text"
                        placeholder="Host"
                        value={host}
                        onChange={(event) =>
                            setHost(event.target.value)
                        }
                        autoComplete="off"
                    />
                </div>

                <div>
                    <label
                        htmlFor="ssh-port"
                        className="luxe-kicker mb-2 block"
                    >
                        Port
                    </label>

                    <input
                        id="ssh-port"
                        className="luxe-input"
                        placeholder="22"
                        value={port}
                        onChange={(event) =>
                            setPort(event.target.value)
                        }
                    />
                </div>

                <div>
                    <label
                        htmlFor="ssh-username"
                        className="luxe-kicker mb-2 block"
                    >
                        Username
                    </label>

                    <input
                        id="ssh-username"
                        className="luxe-input"
                        type="text"
                        placeholder="username"
                        value={username}
                        onChange={(event) =>
                            setUsername(event.target.value)
                        }
                        autoComplete="username"
                    />
                </div>

                <div>
                    <label
                        htmlFor="ssh-password"
                        className="luxe-kicker mb-2 block"
                    >
                        Password
                    </label>

                    <input
                        id="ssh-password"
                        className="luxe-input"
                        type="password"
                        placeholder="Пароль"
                        value={password}
                        onChange={(event) =>
                            setPassword(event.target.value)
                        }
                        autoComplete="current-password"
                    />
                </div>
            </div>

            <div className="flex justify-center pb-8">
                <DefaultButton onClick={handleConnect}>
                    <KeyRound size={16} />
                    Подключиться
                </DefaultButton>
            </div>
        </div>
    );
}

export default ConnectionAuthorize;