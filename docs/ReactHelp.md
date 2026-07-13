# React помощник
## Установка npm

```bash
sudo apt install npm
```

## Создание папки проекта

```bash
npm create vite@latest frontend
```
`frontend` - название папки

в `frontend`:

```bash
npm install
npm install react-router-dom axios
```

## Структура React приложения

1. `index.html` — единственная HTML-страница приложения. Она содержит контейнер (`<div id="root"></div>`), в который React затем "монтирует" всё приложение.
2. `main.tsx` — точка входа приложения. Здесь React подключается к `<div id="root">` и запускает главный компонент `<App />`.
3. `<App />` это вызов функции из файла `App.tsx` и по совместительству главный компонент приложения
4. `App.tsx` содержит функцию `App()`, которая возвращает JSX (похоже на HTML). Именно этот JSX React отображает в браузере.

Вывод:

На начальном этапе вся логика находится в `App.tsx`.

По мере роста проекта создаются собственные компоненты (`Button.tsx`, `LoginForm.tsx`, `ServerList.tsx` и т.д.), которые импортируются в `App.tsx` или в другие компоненты.

## Жизненный цикл приложения

Браузер
    ↓
index.html
    ↓
main.tsx
    ↓
<App />
    ↓
Другие компоненты

## Установка Tailwind

```bash
npm install tailwindcss @tailwindcss/vite
```

## Работа с путями(Routes)

Для каждого пути устанваливается своя страница:

```tsx
import { BrowserRouter, Routes, Route } from "react-router-dom";

import Login from "./pages/Login";
import Register from "./pages/Register";


function App() {
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
            </Routes>
        </BrowserRouter>
    );
}

export default App;
```

Для перехода на другие страницы вместо тега `<a></a>` используется компонент `Link` из `"react-router-dom"`:

```tsx
<Link to="/register" className="text-blue-700 text-center">Регистрация</Link>
```

