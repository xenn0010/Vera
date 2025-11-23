import React from 'react';

const PropertiesPanel = () => {
    return (
        <aside className="glass-panel" style={{ padding: '16px' }}>
            <h3 style={{ fontSize: '12px', textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--text-muted)', marginBottom: '16px' }}>Properties</h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div>
                    <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-muted)', marginBottom: '4px' }}>Opacity</label>
                    <input type="range" style={{ width: '100%' }} />
                </div>

                <div>
                    <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-muted)', marginBottom: '4px' }}>Scale</label>
                    <div style={{ display: 'flex', gap: '8px' }}>
                        <input type="number" defaultValue="100" style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(255,255,255,0.1)', color: 'white', padding: '4px', borderRadius: '4px', width: '100%' }} />
                        <span style={{ color: 'var(--text-muted)' }}>%</span>
                    </div>
                </div>

                <div>
                    <label style={{ display: 'block', fontSize: '11px', color: 'var(--text-muted)', marginBottom: '4px' }}>Rotation</label>
                    <div style={{ width: '40px', height: '40px', borderRadius: '50%', border: '2px solid var(--accent-secondary)', margin: '0 auto' }}></div>
                </div>
            </div>
        </aside>
    );
};

export default PropertiesPanel;
