import { useState } from 'react';
import { cn } from '@/utils/cn';

export interface ComparisonPoint {
  label: string;
  seriesA: number; // e.g. Actual
  seriesB: number; // e.g. Predicted
}

export interface ComparisonChartProps {
  data: ComparisonPoint[];
  seriesAName?: string;
  seriesBName?: string;
  seriesAColor?: string;
  seriesBColor?: string;
  height?: number;
  valueSuffix?: string;
  className?: string;
}

export function ComparisonChart({
  data,
  seriesAName = 'Actual Demand',
  seriesBName = 'Predicted Demand',
  seriesAColor = '#16865A', // Emerald
  seriesBColor = '#64748B', // Slate
  height = 240,
  valueSuffix = ' servings',
  className,
}: ComparisonChartProps) {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  if (!data || data.length === 0) {
    return (
      <div
        style={{ height }}
        className="w-full flex items-center justify-center text-xs text-slate-400 border border-dashed border-slate-200 rounded-lg"
      >
        No comparison data available
      </div>
    );
  }

  const paddingX = 40;
  const paddingY = 30;
  const width = 600;
  const graphWidth = width - paddingX * 2;
  const graphHeight = height - paddingY * 2;

  const allVals = data.flatMap((d) => [d.seriesA, d.seriesB]);
  const minVal = Math.max(0, Math.min(...allVals) * 0.85);
  const maxVal = Math.max(...allVals) * 1.15 || 1;
  const range = maxVal - minVal || 1;

  const pointsA = data.map((d, i) => {
    const x = paddingX + (i / (data.length - 1 || 1)) * graphWidth;
    const y = paddingY + graphHeight - ((d.seriesA - minVal) / range) * graphHeight;
    return { x, y, value: d.seriesA };
  });

  const pointsB = data.map((d, i) => {
    const x = paddingX + (i / (data.length - 1 || 1)) * graphWidth;
    const y = paddingY + graphHeight - ((d.seriesB - minVal) / range) * graphHeight;
    return { x, y, value: d.seriesB };
  });

  const pathA = pointsA.reduce((acc, pt, i) => (i === 0 ? `M ${pt.x} ${pt.y}` : `${acc} L ${pt.x} ${pt.y}`), '');
  const pathB = pointsB.reduce((acc, pt, i) => (i === 0 ? `M ${pt.x} ${pt.y}` : `${acc} L ${pt.x} ${pt.y}`), '');

  return (
    <div className={cn('relative w-full select-none', className)}>
      {/* Legend */}
      <div className="flex items-center justify-end gap-5 text-xs font-medium mb-3 pr-2">
        <span className="flex items-center gap-1.5 text-slate-700">
          <span className="w-3 h-1 rounded-full bg-[#16865A]" />
          <span>{seriesAName}</span>
        </span>
        <span className="flex items-center gap-1.5 text-slate-500">
          <span className="w-3 h-0.5 border-t border-dashed border-slate-500" />
          <span>{seriesBName}</span>
        </span>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full h-auto overflow-visible"
        style={{ maxHeight: height }}
      >
        {/* Horizontal gridlines */}
        {[0, 0.25, 0.5, 0.75, 1].map((pct, idx) => {
          const y = paddingY + graphHeight * pct;
          const val = Math.round(maxVal - pct * range);
          return (
            <g key={idx}>
              <line
                x1={paddingX}
                y1={y}
                x2={width - paddingX}
                y2={y}
                stroke="#F1F5F9"
                strokeWidth="1"
              />
              <text
                x={paddingX - 8}
                y={y + 3.5}
                textAnchor="end"
                className="text-[9px] fill-slate-400 font-mono"
              >
                {val >= 1000 ? `${(val / 1000).toFixed(1)}k` : val}
              </text>
            </g>
          );
        })}

        {/* Series B (Predicted) - Dashed */}
        <path
          d={pathB}
          fill="none"
          stroke={seriesBColor}
          strokeWidth="2"
          strokeDasharray="4 4"
          strokeLinecap="round"
        />

        {/* Series A (Actual) - Solid Line */}
        <path
          d={pathA}
          fill="none"
          stroke={seriesAColor}
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        {/* Points & Interactive Guides */}
        {data.map((d, idx) => {
          const ptA = pointsA[idx];
          const ptB = pointsB[idx];
          const isHovered = hoveredIdx === idx;

          return (
            <g key={idx} className="cursor-pointer">
              {isHovered && (
                <line
                  x1={ptA.x}
                  y1={paddingY}
                  x2={ptA.x}
                  y2={paddingY + graphHeight}
                  stroke="#CBD5E1"
                  strokeWidth="1"
                  strokeDasharray="2 2"
                />
              )}

              {/* Point A */}
              <circle
                cx={ptA.x}
                cy={ptA.y}
                r={isHovered ? 5 : 3.5}
                fill={isHovered ? seriesAColor : '#FFFFFF'}
                stroke={seriesAColor}
                strokeWidth="2"
              />

              {/* Point B */}
              <circle
                cx={ptB.x}
                cy={ptB.y}
                r={isHovered ? 4.5 : 3}
                fill="#FFFFFF"
                stroke={seriesBColor}
                strokeWidth="1.5"
              />

              {/* Hover hitbox */}
              <rect
                x={ptA.x - 15}
                y={paddingY}
                width={30}
                height={graphHeight}
                fill="transparent"
                onMouseEnter={() => setHoveredIdx(idx)}
                onMouseLeave={() => setHoveredIdx(null)}
              />

              {/* X Axis Label */}
              <text
                x={ptA.x}
                y={paddingY + graphHeight + 16}
                textAnchor="middle"
                className={cn(
                  'text-[10px] font-medium transition-colors',
                  isHovered ? 'fill-slate-900 font-bold' : 'fill-slate-400'
                )}
              >
                {d.label}
              </text>
            </g>
          );
        })}
      </svg>

      {/* Floating Tooltip Box */}
      {hoveredIdx !== null && (
        <div
          className="absolute pointer-events-none transform -translate-x-1/2 -translate-y-full bg-slate-900 text-white text-[11px] font-medium py-1.5 px-3 rounded-lg shadow-lg z-20 whitespace-nowrap space-y-1"
          style={{
            left: `${(pointsA[hoveredIdx].x / width) * 100}%`,
            top: `${(Math.min(pointsA[hoveredIdx].y, pointsB[hoveredIdx].y) / height) * 100 - 8}%`,
          }}
        >
          <span className="text-slate-300 block text-[9px] uppercase tracking-wider font-semibold border-b border-slate-800 pb-0.5">
            {data[hoveredIdx].label}
          </span>
          <div className="flex items-center justify-between gap-4">
            <span className="text-emerald-400">{seriesAName}:</span>
            <span className="font-bold">{data[hoveredIdx].seriesA.toLocaleString()}{valueSuffix}</span>
          </div>
          <div className="flex items-center justify-between gap-4">
            <span className="text-slate-300">{seriesBName}:</span>
            <span className="font-bold">{data[hoveredIdx].seriesB.toLocaleString()}{valueSuffix}</span>
          </div>
          <div className="text-[10px] text-slate-400 border-t border-slate-800 pt-0.5">
            Variance: {Math.abs(data[hoveredIdx].seriesA - data[hoveredIdx].seriesB)} servings
          </div>
        </div>
      )}
    </div>
  );
}

