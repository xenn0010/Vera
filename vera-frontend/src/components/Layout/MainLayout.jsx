import React from 'react';
import './Layout.css';

const MainLayout = ({ children }) => {
    return (
        <div className="main-layout">
            {children}
        </div>
    );
};

export default MainLayout;
