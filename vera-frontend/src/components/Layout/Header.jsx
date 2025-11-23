import React from 'react';

const Header = ({ onImport, onExport }) => {
    return (
        <header className="glass-panel" style={{ gridColumn: '1 / -1', flexDirection: 'row', alignItems: 'center', padding: '0 24px', justifyContent: 'space-between' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <div style={{ width: '12px', height: '12px', borderRadius: '50%', background: '#ff5f56' }}></div>
                <div style={{ width: '12px', height: '12px', borderRadius: '50%', background: '#ffbd2e' }}></div>
                <div style={{ width: '12px', height: '12px', borderRadius: '50%', background: '#27c93f' }}></div>
            </div>

            <div style={{ display: 'flex', gap: '24px', color: 'var(--text-muted)' }}>
                <span style={{ cursor: 'pointer', color: 'white' }}>Project</span>
                <span style={{ cursor: 'pointer' }} onClick={onImport}>Import</span>
                <span style={{ cursor: 'pointer' }} onClick={onExport}>Export</span>
                <span>Window</span>
                <span>Help</span>
            </div>

            <div style={{ display: 'flex', gap: '16px' }}>
                <button style={{ background: 'transparent', border: 'none', color: 'white', cursor: 'pointer' }}>
                    <svg width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
                </button>
            </div>
        </header>
    );
};

export default Header;
