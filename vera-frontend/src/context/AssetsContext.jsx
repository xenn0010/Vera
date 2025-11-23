import React, { createContext, useState, useContext } from 'react';

const AssetsContext = createContext();

export const useAssets = () => useContext(AssetsContext);

export const AssetsProvider = ({ children }) => {
    const [assets, setAssets] = useState([
        { id: 1, type: 'image', name: 'Background.jpg', url: '' },
        { id: 2, type: 'video', name: 'Scene_01.mp4', url: '' },
        { id: 3, type: '3d', name: 'Hero_Model.obj', url: '' },
    ]);
    const [activeAsset, setActiveAsset] = useState(null);

    const addAsset = (file) => {
        const newAsset = {
            id: Date.now(),
            type: file.type.startsWith('video') ? 'video' : 'image', // Simplified type detection
            name: file.name,
            url: URL.createObjectURL(file),
        };
        setAssets((prev) => [...prev, newAsset]);
        // Auto-select the new asset
        setActiveAsset(newAsset);
    };

    return (
        <AssetsContext.Provider value={{ assets, addAsset, activeAsset, setActiveAsset }}>
            {children}
        </AssetsContext.Provider>
    );
};
