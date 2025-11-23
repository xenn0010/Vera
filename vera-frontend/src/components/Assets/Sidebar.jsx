import React from 'react';
import { useAssets } from '../../context/AssetsContext';

const Sidebar = () => {
    const { assets, setActiveAsset } = useAssets();

    return (
        <aside className="glass-panel" style={{ padding: '16px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <h3 style={{ fontSize: '12px', textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--text-muted)' }}>Assets</h3>
                <div style={{ display: 'flex', gap: '8px' }}>
                    <button style={{ flex: 1, padding: '8px', background: 'rgba(255,255,255,0.1)', border: 'none', borderRadius: '6px', color: 'white', cursor: 'pointer' }}>All</button>
                    <button style={{ flex: 1, padding: '8px', background: 'transparent', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '6px', color: 'var(--text-muted)', cursor: 'pointer' }}>3D</button>
                </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', overflowY: 'auto' }}>
                {assets.map((asset) => (
                    <div key={asset.id} style={{ aspectRatio: '1', background: 'rgba(0,0,0,0.3)', borderRadius: '8px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', border: '1px solid transparent', cursor: 'pointer', transition: 'all 0.2s', overflow: 'hidden', position: 'relative' }}
                        onMouseOver={(e) => e.currentTarget.style.borderColor = 'var(--accent-primary)'}
                        onMouseOut={(e) => e.currentTarget.style.borderColor = 'transparent'}
                        onClick={() => setActiveAsset(asset)}
                    >
                        {asset.url ? (
                            asset.type === 'video' ?
                                <video src={asset.url} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> :
                                <img src={asset.url} alt={asset.name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                        ) : (
                            <span style={{ fontSize: '24px', opacity: 0.5 }}>{asset.type === '3d' ? '🧊' : '🖼️'}</span>
                        )}
                        <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, background: 'rgba(0,0,0,0.7)', padding: '4px', fontSize: '10px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {asset.name}
                        </div>
                    </div>
                ))}
            </div>
        </aside>
    );
};

export default Sidebar;
