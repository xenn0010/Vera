import React, { useState, useRef } from 'react';
import Modal from '../UI/Modal';
import { useAssets } from '../../context/AssetsContext';

export const ImportModal = ({ isOpen, onClose }) => {
    const { addAsset } = useAssets();
    const fileInputRef = useRef(null);

    const handleFileChange = (e) => {
        const files = Array.from(e.target.files);
        files.forEach(file => addAsset(file));
        onClose();
    };

    return (
        <Modal isOpen={isOpen} onClose={onClose} title="Import Assets">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div
                    onClick={() => fileInputRef.current.click()}
                    style={{ border: '2px dashed rgba(255,255,255,0.1)', borderRadius: '8px', padding: '40px', textAlign: 'center', color: 'var(--text-muted)', cursor: 'pointer', transition: 'border-color 0.2s' }}
                    onMouseOver={(e) => e.currentTarget.style.borderColor = 'var(--accent-primary)'}
                    onMouseOut={(e) => e.currentTarget.style.borderColor = 'rgba(255,255,255,0.1)'}
                >
                    <input
                        type="file"
                        ref={fileInputRef}
                        onChange={handleFileChange}
                        style={{ display: 'none' }}
                        multiple
                        accept="image/*,video/*,.obj,.fbx"
                    />
                    <p>Drag & Drop files here</p>
                    <p style={{ fontSize: '12px', marginTop: '8px' }}>or click to browse</p>
                </div>
                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
                    <button onClick={onClose} style={{ padding: '8px 16px', background: 'transparent', border: '1px solid rgba(255,255,255,0.1)', color: 'white', borderRadius: '4px', cursor: 'pointer' }}>Cancel</button>
                </div>
            </div>
        </Modal>
    );
};

export const ExportModal = ({ isOpen, onClose }) => {
    const [isExporting, setIsExporting] = useState(false);
    const [progress, setProgress] = useState(0);

    const { activeAsset } = useAssets();

    const handleExport = () => {
        setIsExporting(true);
        setProgress(0);
        const interval = setInterval(() => {
            setProgress(prev => {
                if (prev >= 100) {
                    clearInterval(interval);
                    setTimeout(() => {
                        setIsExporting(false);
                        onClose();

                        // Trigger Download
                        if (activeAsset && activeAsset.url) {
                            const link = document.createElement('a');
                            link.href = activeAsset.url;
                            link.download = activeAsset.name || 'export.mp4';
                            document.body.appendChild(link);
                            link.click();
                            document.body.removeChild(link);
                        }

                    }, 500);
                    return 100;
                }
                return prev + 5;
            });
        }, 100);
    };

    return (
        <Modal isOpen={isOpen} onClose={onClose} title="Export Video">
            {isExporting ? (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', alignItems: 'center', padding: '20px' }}>
                    <p>Rendering Video...</p>
                    <div style={{ width: '100%', height: '8px', background: 'rgba(255,255,255,0.1)', borderRadius: '4px', overflow: 'hidden' }}>
                        <div style={{ width: `${progress}%`, height: '100%', background: 'var(--accent-primary)', transition: 'width 0.1s linear' }}></div>
                    </div>
                    <p style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{progress}%</p>
                </div>
            ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                    <div>
                        <label style={{ display: 'block', marginBottom: '8px', fontSize: '12px', color: 'var(--text-muted)' }}>Format</label>
                        <select style={{ width: '100%', padding: '8px', background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(255,255,255,0.1)', color: 'white', borderRadius: '4px' }}>
                            <option>MP4 (H.264)</option>
                            <option>MOV (ProRes)</option>
                            <option>GIF</option>
                        </select>
                    </div>
                    <div>
                        <label style={{ display: 'block', marginBottom: '8px', fontSize: '12px', color: 'var(--text-muted)' }}>Resolution</label>
                        <select style={{ width: '100%', padding: '8px', background: 'rgba(0,0,0,0.3)', border: '1px solid rgba(255,255,255,0.1)', color: 'white', borderRadius: '4px' }}>
                            <option>4K (3840x2160)</option>
                            <option>1080p (1920x1080)</option>
                            <option>720p (1280x720)</option>
                        </select>
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px', marginTop: '16px' }}>
                        <button onClick={onClose} style={{ padding: '8px 16px', background: 'transparent', border: '1px solid rgba(255,255,255,0.1)', color: 'white', borderRadius: '4px', cursor: 'pointer' }}>Cancel</button>
                        <button onClick={handleExport} style={{ padding: '8px 16px', background: 'var(--accent-secondary)', border: 'none', color: 'white', borderRadius: '4px', cursor: 'pointer' }}>Export</button>
                    </div>
                </div>
            )}
        </Modal>
    );
};
