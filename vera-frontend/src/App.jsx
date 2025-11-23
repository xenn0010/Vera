import React, { useState } from 'react';
import MainLayout from './components/Layout/MainLayout';
import Header from './components/Layout/Header';
import Sidebar from './components/Assets/Sidebar';
import Preview from './components/Preview/Preview';
import Timeline from './components/Timeline/Timeline';
import ChatPanel from './components/Features/ChatPanel';
import { ImportModal, ExportModal } from './components/Features/Modals';
import { AssetsProvider } from './context/AssetsContext';

function App() {
  const [isImportOpen, setIsImportOpen] = useState(false);
  const [isExportOpen, setIsExportOpen] = useState(false);

  return (
    <AssetsProvider>
      <MainLayout>
        <Header onImport={() => setIsImportOpen(true)} onExport={() => setIsExportOpen(true)} />
        <Sidebar />
        <Preview />
        <ChatPanel />
        <Timeline />

        <ImportModal isOpen={isImportOpen} onClose={() => setIsImportOpen(false)} />
        <ExportModal isOpen={isExportOpen} onClose={() => setIsExportOpen(false)} />
      </MainLayout>
    </AssetsProvider>
  );
}

export default App;
