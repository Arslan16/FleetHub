import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import './styles/index.css'
import App from './App.tsx'
import UserProvider from './context/UserContext.tsx'
import { PageProvider } from './context/PageContext.tsx'
import { ServerProvider } from './context/ServerContex.tsx'
import { DialogProvider } from './context/DialogContext.tsx';

const queryClient = new QueryClient();


createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <DialogProvider>
        <UserProvider>
            <PageProvider>
              <ServerProvider>
                <App />
              </ServerProvider>
            </PageProvider>
        </UserProvider>
      </DialogProvider>
    </QueryClientProvider>
  </StrictMode>,
)
