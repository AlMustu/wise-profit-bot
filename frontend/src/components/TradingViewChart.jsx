import React, { useEffect, useRef } from 'react';
import { createChart } from 'lightweight-charts';

const TradingViewChart = ({ data, markers, colors = {} }) => {
    const chartContainerRef = useRef();
    const chartRef = useRef();
    const seriesRef = useRef();

    useEffect(() => {
        if (!chartContainerRef.current) return;

        // Initialize Chart
        try {
            const chart = createChart(chartContainerRef.current, {
                width: chartContainerRef.current.clientWidth,
                height: 400,
                layout: {
                    background: { type: 'solid', color: colors.backgroundColor || '#0a0a0f' },
                    textColor: colors.textColor || '#d1d4dc',
                },
                grid: {
                    vertLines: { color: colors.gridColor || 'rgba(42, 46, 57, 0.5)' },
                    horzLines: { color: colors.gridColor || 'rgba(42, 46, 57, 0.5)' },
                },
                timeScale: {
                    timeVisible: true,
                    secondsVisible: false,
                },
            });

            // Create Candlestick Series
            const candlestickSeries = chart.addCandlestickSeries({
                upColor: colors.upColor || '#00ff88',
                downColor: colors.downColor || '#ff4757',
                borderVisible: false,
                wickUpColor: colors.upColor || '#00ff88',
                wickDownColor: colors.downColor || '#ff4757',
            });

            // Set Data
            if (data && data.length > 0) {
                candlestickSeries.setData(data);
            }

            // Set Markers (Buy/Sell signals)
            if (markers && markers.length > 0) {
                candlestickSeries.setMarkers(markers);
            }

            chartRef.current = chart;
            seriesRef.current = candlestickSeries;

            // Handle Resize
            const handleResize = () => {
                if (chartRef.current && chartContainerRef.current) {
                    chartRef.current.applyOptions({ width: chartContainerRef.current.clientWidth });
                }
            };

            window.addEventListener('resize', handleResize);

            return () => {
                window.removeEventListener('resize', handleResize);
                if (chartRef.current) {
                    chartRef.current.remove();
                }
            };
        } catch (error) {
            console.error("Error creating TradingView chart:", error);
        }
    }, [data, markers, colors]);

    // Cleanup when component unmounts
    useEffect(() => {
        return () => {
            if (chartRef.current) {
                try {
                    chartRef.current.remove();
                    chartRef.current = null;
                } catch (e) {
                    console.error("Error destroying chart instance", e);
                }
            }
        };
    }, []);

    return (
        <div style={{ position: 'relative', width: '100%', height: '400px' }}>
            <div 
                ref={chartContainerRef} 
                style={{ width: '100%', height: '100%', borderRadius: '8px', overflow: 'hidden' }}
            />
            {(!data || data.length === 0) && (
                 <div style={{ 
                    position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, 
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    background: 'rgba(0,0,0,0.5)', color: '#888', borderRadius: '8px' 
                }}>
                    Awaiting historical market data...
                </div>
            )}
        </div>
    );
};

export default TradingViewChart;
