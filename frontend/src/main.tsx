import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './styles/index.css'
import App from './App.tsx'
import UserProvider from './context/UserContext.tsx'
import { PageProvider } from './context/PageContext.tsx'
import { ServerProvider } from './context/ServerContex.tsx'


createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <UserProvider>
        <PageProvider>
          <ServerProvider>
            <App />
          </ServerProvider>
        </PageProvider>
    </UserProvider>
  </StrictMode>,
)
