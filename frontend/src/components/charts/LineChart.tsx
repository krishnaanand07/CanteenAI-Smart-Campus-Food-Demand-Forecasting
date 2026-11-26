import { useState } from 'react';
import { cn } from '@/utils/cn';

export interface LineChartPoint {
  label: string;
  value: number;
}

export interface LineChartProps {
  data: LineChartPoint[];
  color?: string;
  height?: number;
  valuePrefix?: string;
  valueSuffix?: string;
  className?: string;
}

export function LineChart({
  data,
  color = '#16865A', // Brand sage/emerald
  height = 220,
  valuePrefix = '',
  valueSuffix = '',
  className,
}: LineChartProps) {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  if (!data || data.length === 0) {
    return (
      <div
        style={{ height }}
        className="w-full flex items-center justify-center text-xs text-slate-400 border border-dashed border-slate-200 rounded-lg"
      >
        No chart data available
      </div>
    );
  }

  const paddingX = 40;
  const paddingY = 30;
  const width = 600;
  const graphWidth = width - paddingX * 2;
  const graphHeight = height - paddingY * 2;

  const values = data.map((d) => d.value);
  const minVal = Math.max(0, Math.min(...values) * 0.9);
  const maxVal = Math.max(...values) * 1.1 || 1;
  const range = maxVal - minVal || 1;

  const points = data.map((d, i) => {
    const x = paddingX + (i / (data.length - 1 || 1)) * graphWidth;
    const y = paddingY + graphHeight - ((d.value - minVal) / range) * graphHeight;
    return { x, y, label: d.label, value: d.value };
  });

  const pathD = points.reduce((acc, pt, i) => {
    return i === 0 ? `M ${pt.x} ${pt.y}` : `${acc} L ${pt.x} ${pt.y}`;
  }, '');

  const areaD = `${pathD} L ${points[points.length - 1].x} ${paddingY + graphHeight} L ${points[0].x} ${paddingY + graphHeight} Z`;

  return (
    <div className={cn('relative w-full select-none', className)}>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full h-auto overflow-visible"
        style={{ maxHeight: height }}
      >
        <defs>
          <linearGradient id={`lineGrad-${color}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={color} stopOpacity="0.18" />
            <stop offset="100%" stopColor={color} stopOpacity="0.0" />
          </linearGradient>
        </defs>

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
                {valuePrefix}
                {val >= 1000 ? `${(val / 1000).toFixed(1)}k` : val}
              </text>
            </g>
          );
        })}

        {/* Area fill */}
        <path d={areaD} fill={`url(#lineGrad-${color})`} />

        {/* Main Line */}
        <path
          d={pathD}
          fill="none"
          stroke={color}
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        {/* Points & Interactive Tooltip triggers */}
        {points.map((pt, idx) => {
          const isHovered = hoveredIdx === idx;
          return (
            <g key={idx} className="cursor-pointer">
              {/* Vertical Guide when hovered */}
              {isHovered && (
                <line
                  x1={pt.x}
                  y1={paddingY}
                  x2={pt.x}
                  y2={paddingY + graphHeight}
                  stroke="#CBD5E1"
                  strokeWidth="1"
                  strokeDasharray="2 2"
                />
              )}

              {/* Data Point circle */}
              <circle
                cx={pt.x}
                cy={pt.y}
                r={isHovered ? 5.5 : 3.5}
                fill={isHovered ? color : '#FFFFFF'}
                stroke={color}
                strokeWidth={isHovered ? 2.5 : 2}
                className="transition-all duration-150"
              />

              {/* Hover hitbox */}
              <circle
                cx={pt.x}
                cy={pt.y}
                r={16}
                fill="transparent"
                onMouseEnter={() => setHoveredIdx(idx)}
                onMouseLeave={() => setHoveredIdx(null)}
              />

              {/* X Axis Label */}
              <text
                x={pt.x}
                y={paddingY + graphHeight + 16}
                textAnchor="middle"
                className={cn(
                  'text-[10px] font-medium transition-colors',
                  isHovered ? 'fill-slate-900 font-bold' : 'fill-slate-400'
                )}
              >
                {pt.label}
              </text>
            </g>
          );
        })}
      </svg>

      {/* Floating Tooltip Box */}
      {hoveredIdx !== null && (
        <div
          className="absolute pointer-events-none transform -translate-x-1/2 -translate-y-full bg-slate-900 text-white text-[11px] font-medium py-1 px-2.5 rounded-md shadow-lg z-20 whitespace-nowrap"
          style={{
            left: `${(points[hoveredIdx].x / width) * 100}%`,
            top: `${(points[hoveredIdx].y / height) * 100 - 4}%`,
          }}
        >
          <span className="text-slate-300 block text-[9px] uppercase tracking-wider">
            {points[hoveredIdx].label}
          </span>
          <span className="font-bold">
            {valuePrefix}
            {points[hoveredIdx].value.toLocaleString()}
            {valueSuffix}
          </span>
        </div>
      )}
    </div>
  );
}

