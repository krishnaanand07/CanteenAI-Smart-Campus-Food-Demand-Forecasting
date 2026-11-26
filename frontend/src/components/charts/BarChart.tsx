import { useState } from 'react';
import { cn } from '@/utils/cn';

export interface BarChartItem {
  label: string;
  value: number;
  sublabel?: string;
}

export interface BarChartProps {
  data: BarChartItem[];
  color?: string;
  height?: number;
  valueSuffix?: string;
  className?: string;
}

export function BarChart({
  data,
  color = '#16865A',
  height = 220,
  valueSuffix = ' servings',
  className,
}: BarChartProps) {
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

  const paddingX = 35;
  const paddingY = 25;
  const width = 600;
  const graphWidth = width - paddingX * 2;
  const graphHeight = height - paddingY * 2;

  const maxVal = Math.max(...data.map((d) => d.value)) * 1.15 || 1;
  const barWidth = Math.min(36, (graphWidth / data.length) * 0.55);

  return (
    <div className={cn('relative w-full select-none', className)}>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full h-auto overflow-visible"
        style={{ maxHeight: height }}
      >
        {/* Horizontal gridlines */}
        {[0, 0.33, 0.66, 1].map((pct, idx) => {
          const y = paddingY + graphHeight * (1 - pct);
          const val = Math.round(maxVal * pct);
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
                {val}
              </text>
            </g>
          );
        })}

        {/* Bars */}
        {data.map((item, idx) => {
          const barHeight = (item.value / maxVal) * graphHeight;
          const x =
            paddingX +
            (idx + 0.5) * (graphWidth / data.length) -
            barWidth / 2;
          const y = paddingY + graphHeight - barHeight;
          const isHovered = hoveredIdx === idx;

          return (
            <g
              key={idx}
              className="cursor-pointer"
              onMouseEnter={() => setHoveredIdx(idx)}
              onMouseLeave={() => setHoveredIdx(null)}
            >
              {/* Bar Rect */}
              <rect
                x={x}
                y={y}
                width={barWidth}
                height={barHeight}
                rx={4}
                fill={isHovered ? '#126E4A' : color}
                className="transition-colors duration-150"
              />

              {/* Value label on top of bar */}
              <text
                x={x + barWidth / 2}
                y={y - 5}
                textAnchor="middle"
                className={cn(
                  'text-[9px] font-bold font-mono transition-opacity',
                  isHovered ? 'fill-slate-900 opacity-100' : 'fill-slate-400 opacity-80'
                )}
              >
                {item.value}
              </text>

              {/* X Axis Label */}
              <text
                x={x + barWidth / 2}
                y={paddingY + graphHeight + 15}
                textAnchor="middle"
                className={cn(
                  'text-[10px] font-medium transition-colors',
                  isHovered ? 'fill-slate-900 font-bold' : 'fill-slate-500'
                )}
              >
                {item.label}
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
            left: `${
              ((paddingX + (hoveredIdx + 0.5) * (graphWidth / data.length)) / width) *
              100
            }%`,
            top: `${
              ((paddingY +
                graphHeight -
                (data[hoveredIdx].value / maxVal) * graphHeight) /
                height) *
                100 -
              6
            }%`,
          }}
        >
          <span className="text-slate-300 block text-[9px] uppercase tracking-wider">
            {data[hoveredIdx].label}
          </span>
          <span className="font-bold">
            {data[hoveredIdx].value.toLocaleString()}
            {valueSuffix}
          </span>
          {data[hoveredIdx].sublabel && (
            <span className="text-slate-400 block text-[9px]">
              {data[hoveredIdx].sublabel}
            </span>
          )}
        </div>
      )}
    </div>
  );
}

