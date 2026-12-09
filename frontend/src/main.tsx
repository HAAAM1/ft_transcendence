import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App'
import { BrowserRouter } from 'react-router-dom';
import { Suspense } from 'react';
import LanguageProvider from './providers/LanguageProvider';

createRoot(document.getElementById('root')).render(
  <Suspense fallback={<div>Loading...</div>}>
   <StrictMode>
    <LanguageProvider>
        <BrowserRouter>
          <App />
        </BrowserRouter>
    </LanguageProvider>
     </StrictMode>
  </Suspense>
)
