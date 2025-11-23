import React from 'react';

const Timeline = () => {
    return (
        <section className="glass-panel" style={{ gridColumn: '1 / -1', display: 'flex', flexDirection: 'column' }}>
            <div style={{ height: '30px', borderBottom: '1px solid rgba(255,255,255,0.05)', display: 'flex', alignItems: 'center', padding: '0 16px' }}>
                <span style={{ fontSize: '10px', color: 'var(--text-muted)' }}>00:00:00</span>
                <div style={{ flex: 1, height: '50%', borderLeft: '1px solid rgba(255,255,255,0.1)', marginLeft: '10px' }}></div>
            </div>

            <div style={{ flex: 1, position: 'relative', padding: '10px' }}>
                {/* Tracks */}
                {[1, 2, 3].map((track, i) => (
                    <div key={track} style={{ height: '40px', marginBottom: '8px', background: 'rgba(255,255,255,0.02)', borderRadius: '4px', position: 'relative', display: 'flex', alignItems: 'center' }}>
                        <div style={{ width: '30px', height: '100%', borderRight: '1px solid rgba(255,255,255,0.05)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '10px', color: 'var(--text-muted)' }}>
                            T{track}
                        </div>
                        {/* Clip */}
                        <div style={{ position: 'absolute', left: `${100 + i * 50}px`, width: '150px', height: '30px', background: i === 0 ? 'var(--accent-primary)' : 'var(--accent-secondary)', borderRadius: '4px', opacity: 0.8, border: '1px solid rgba(255,255,255,0.2)' }}></div>
                    </div>
                ))}

                {/* Playhead */}
                <div style={{ position: 'absolute', top: 0, bottom: 0, left: '250px', width: '2px', background: '#ff5f56', zIndex: 10 }}>
                    <div style={{ position: 'absolute', top: '-5px', left: '-4px', width: '10px', height: '10px', background: '#ff5f56', transform: 'rotate(45deg)' }}></div>
                </div>
            </div>
        </section>
    );
};

export default Timeline;
