import React, { useState } from 'react';
import { useAssets } from '../../context/AssetsContext';
import { api } from '../../api/client';

const Preview = () => {
    const { activeAsset } = useAssets();
    const [isProcessing, setIsProcessing] = useState(false);
    const [workflowStep, setWorkflowStep] = useState(null);

    const handleGenerateImage = async () => {
        setIsProcessing(true);
        setWorkflowStep('Generating image with FLUX...');

        try {
            const prompt = "A photorealistic replacement object";
            const response = await fetch('http://localhost:8000/tools/generate_asset', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt })
            });

            const result = await response.json();
            setWorkflowStep(`Image generated: ${result}`);
            setTimeout(() => setWorkflowStep(null), 3000);
        } catch (error) {
            console.error('Image generation failed:', error);
            setWorkflowStep('Error generating image');
        } finally {
            setIsProcessing(false);
        }
    };

    const handleInpaintVideo = async () => {
        if (!activeAsset || activeAsset.type !== 'video') {
            alert('Please load a video first');
            return;
        }

        setIsProcessing(true);
        setWorkflowStep('Inpainting video with ProPainter...');

        try {
            const response = await fetch('http://localhost:8000/tools/inpaint_video', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    video_path: activeAsset.url,
                    mask_data: {}
                })
            });

            const result = await response.json();
            setWorkflowStep(result.success ? 'Video inpainted successfully' : `Error: ${result.error}`);
            setTimeout(() => setWorkflowStep(null), 3000);
        } catch (error) {
            console.error('Inpainting failed:', error);
            setWorkflowStep('Error inpainting video');
        } finally {
            setIsProcessing(false);
        }
    };

    return (
        <main className="glass-panel" style={{ position: 'relative', display: 'flex', flexDirection: 'column', background: 'black' }}>
            <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative' }}>
                <div style={{ width: '90%', height: '80%', background: '#111', borderRadius: '8px', overflow: 'hidden', position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    {activeAsset ? (
                        activeAsset.type === 'video' ? (
                            <video src={activeAsset.url} controls style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
                        ) : (
                            <img src={activeAsset.url} alt={activeAsset.name} style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
                        )
                    ) : (
                        <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#333' }}>
                            <h2 style={{ color: 'rgba(255,255,255,0.1)' }}>PREVIEW STAGE</h2>
                        </div>
                    )}

                    {workflowStep && (
                        <div style={{
                            position: 'absolute',
                            top: '20px',
                            left: '50%',
                            transform: 'translateX(-50%)',
                            background: 'rgba(124, 58, 237, 0.9)',
                            padding: '12px 24px',
                            borderRadius: '8px',
                            color: 'white',
                            fontWeight: 600,
                            backdropFilter: 'blur(10px)'
                        }}>
                            {workflowStep}
                        </div>
                    )}
                </div>
            </div>

            <div style={{
                padding: '20px',
                borderTop: '1px solid rgba(255, 255, 255, 0.1)',
                display: 'flex',
                gap: '12px',
                justifyContent: 'center',
                background: 'rgba(0, 0, 0, 0.5)'
            }}>
                <button
                    onClick={handleGenerateImage}
                    disabled={isProcessing}
                    style={{
                        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                        border: 'none',
                        padding: '12px 24px',
                        borderRadius: '8px',
                        color: 'white',
                        fontWeight: 600,
                        cursor: isProcessing ? 'not-allowed' : 'pointer',
                        opacity: isProcessing ? 0.6 : 1,
                        transition: 'transform 0.2s',
                        fontSize: '14px'
                    }}
                    onMouseEnter={(e) => !isProcessing && (e.target.style.transform = 'scale(1.05)')}
                    onMouseLeave={(e) => e.target.style.transform = 'scale(1)'}
                >
                    Generate Image (FLUX)
                </button>

                <button
                    onClick={handleInpaintVideo}
                    disabled={isProcessing || !activeAsset || activeAsset.type !== 'video'}
                    style={{
                        background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                        border: 'none',
                        padding: '12px 24px',
                        borderRadius: '8px',
                        color: 'white',
                        fontWeight: 600,
                        cursor: (isProcessing || !activeAsset || activeAsset.type !== 'video') ? 'not-allowed' : 'pointer',
                        opacity: (isProcessing || !activeAsset || activeAsset.type !== 'video') ? 0.6 : 1,
                        transition: 'transform 0.2s',
                        fontSize: '14px'
                    }}
                    onMouseEnter={(e) => (!isProcessing && activeAsset && activeAsset.type === 'video') && (e.target.style.transform = 'scale(1.05)')}
                    onMouseLeave={(e) => e.target.style.transform = 'scale(1)'}
                >
                    Inpaint Video (ProPainter)
                </button>
            </div>
        </main>
    );
};

export default Preview;
