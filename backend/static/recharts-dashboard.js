import React from "https://esm.sh/react@18.2.0";
import { createRoot } from "https://esm.sh/react-dom@18.2.0/client";
import {
    Area,
    AreaChart,
    Bar,
    BarChart,
    CartesianGrid,
    Cell,
    ComposedChart,
    Legend,
    Line,
    LineChart,
    Pie,
    PieChart,
    Radar,
    RadarChart,
    RadialBar,
    RadialBarChart,
    ResponsiveContainer,
    Scatter,
    ScatterChart,
    PolarAngleAxis,
    PolarGrid,
    PolarRadiusAxis,
    Tooltip,
    Treemap,
    XAxis,
    YAxis,
    ZAxis
} from "https://esm.sh/recharts@2.12.7?deps=react@18.2.0,react-dom@18.2.0";

const COLORS = ["#0891b2", "#4f46e5", "#16a34a", "#f97316", "#db2777", "#7c3aed", "#0f766e", "#ca8a04"];

function tickFormatter(value) {
    const text = String(value ?? "");
    return text.length > 14 ? `${text.slice(0, 14)}...` : text;
}

function ChartShell({ payload }) {
    const chartType = payload.chart_type;
    const data = payload.data || [];
    const xKey = payload.x_column || "name";
    const series = payload.series?.length ? payload.series : [{ key: payload.y_column || "value", name: payload.y_column || "Value" }];
    const yLabel = series.map((item) => item.name || item.key).join(", ");

    if (chartType === "heatmap") {
        return React.createElement(HeatmapChart, { payload });
    }

    if (!data.length) {
        return React.createElement("div", { className: "flex h-full items-center justify-center text-sm text-slate-500" }, "No chart data available");
    }

    const common = [
        React.createElement(CartesianGrid, { key: "grid", stroke: "#e2e8f0", strokeDasharray: "3 3" }),
        React.createElement(XAxis, { key: "x", dataKey: xKey, tickFormatter, interval: 0, minTickGap: 16, height: 54, tick: { fontSize: 12, fill: "#475569" } }),
        React.createElement(YAxis, {
            key: "y",
            tick: { fontSize: 12, fill: "#475569" },
            width: 86,
            label: {
                value: yLabel,
                angle: -90,
                position: "insideLeft",
                style: { textAnchor: "middle", fill: "#334155", fontSize: 12, fontWeight: 700 }
            }
        }),
        React.createElement(Tooltip, { key: "tooltip" }),
        React.createElement(Legend, { key: "legend", wrapperStyle: { fontSize: 12 } })
    ];

    if (chartType === "pie") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(PieChart, null,
                React.createElement(Tooltip, null),
                React.createElement(Legend, { wrapperStyle: { fontSize: 12 } }),
                React.createElement(Pie, {
                    data,
                    dataKey: series[0].key,
                    nameKey: xKey,
                    innerRadius: 58,
                    outerRadius: 120,
                    paddingAngle: 2,
                    label: ({ name, percent }) => `${tickFormatter(name)} ${(percent * 100).toFixed(0)}%`
                }, data.map((_, index) => React.createElement(Cell, { key: index, fill: COLORS[index % COLORS.length] })))
            )
        );
    }

    if (chartType === "scatter") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(ScatterChart, { margin: { top: 12, right: 24, bottom: 18, left: 16 } },
                React.createElement(CartesianGrid, { stroke: "#e2e8f0", strokeDasharray: "3 3" }),
                React.createElement(XAxis, { dataKey: xKey, type: "number", name: xKey, tick: { fontSize: 12, fill: "#475569" } }),
                React.createElement(YAxis, {
                    dataKey: series[0].key,
                    type: "number",
                    name: series[0].name,
                    tick: { fontSize: 12, fill: "#475569" },
                    width: 86,
                    label: {
                        value: series[0].name,
                        angle: -90,
                        position: "insideLeft",
                        style: { textAnchor: "middle", fill: "#334155", fontSize: 12, fontWeight: 700 }
                    }
                }),
                React.createElement(ZAxis, { range: [60, 180] }),
                React.createElement(Tooltip, { cursor: { strokeDasharray: "3 3" } }),
                React.createElement(Scatter, { data, fill: COLORS[1], name: series[0].name })
            )
        );
    }

    if (chartType === "radar") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(RadarChart, { data, outerRadius: "72%" },
                React.createElement(PolarGrid, { stroke: "#cbd5e1" }),
                React.createElement(PolarAngleAxis, { dataKey: xKey, tick: { fontSize: 12, fill: "#475569" } }),
                React.createElement(PolarRadiusAxis, { tick: { fontSize: 11, fill: "#64748b" } }),
                React.createElement(Tooltip, null),
                React.createElement(Radar, { dataKey: series[0].key, name: series[0].name, fill: COLORS[2], fillOpacity: 0.35, stroke: COLORS[2], strokeWidth: 2 })
            )
        );
    }

    if (chartType === "radial") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(RadialBarChart, { data, innerRadius: "18%", outerRadius: "92%", startAngle: 90, endAngle: -270 },
                React.createElement(RadialBar, { dataKey: series[0].key, background: true, cornerRadius: 8 },
                    data.map((_, index) => React.createElement(Cell, { key: index, fill: COLORS[index % COLORS.length] }))
                ),
                React.createElement(Tooltip, null),
                React.createElement(Legend, { iconSize: 10, wrapperStyle: { fontSize: 12 } })
            )
        );
    }

    if (chartType === "treemap") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(Treemap, {
                data,
                dataKey: series[0].key,
                nameKey: xKey,
                stroke: "#fff",
                fill: COLORS[0],
                content: React.createElement(TreemapCell, null)
            })
        );
    }

    const margin = { top: 12, right: 24, bottom: 18, left: 16 };
    if (chartType === "line") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(LineChart, { data, margin }, common, series.map((item, index) =>
                React.createElement(Line, { key: item.key, dataKey: item.key, name: item.name, stroke: COLORS[index % COLORS.length], strokeWidth: 2.5, dot: false })
            ))
        );
    }

    if (chartType === "area") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(AreaChart, { data, margin }, common, series.map((item, index) =>
                React.createElement(Area, { key: item.key, dataKey: item.key, name: item.name, stroke: COLORS[index % COLORS.length], fill: COLORS[index % COLORS.length], fillOpacity: 0.2 })
            ))
        );
    }

    if (chartType === "composed") {
        return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
            React.createElement(ComposedChart, { data, margin }, common,
                React.createElement(Bar, { dataKey: series[0].key, name: series[0].name, fill: COLORS[0], radius: [5, 5, 0, 0] }),
                React.createElement(Line, { dataKey: series[0].key, name: `${series[0].name} trend`, stroke: COLORS[4], strokeWidth: 2.5, dot: false })
            )
        );
    }

    return React.createElement(ResponsiveContainer, { width: "100%", height: "100%" },
        React.createElement(BarChart, { data, margin }, common,
            series.map((item, index) => React.createElement(Bar, { key: item.key, dataKey: item.key, name: item.name, fill: COLORS[index % COLORS.length], radius: [5, 5, 0, 0] }))
        )
    );
}

function TreemapCell(props) {
    const { x, y, width, height, name, value, index } = props;
    if (width < 40 || height < 28) {
        return React.createElement("g", null,
            React.createElement("rect", { x, y, width, height, fill: COLORS[index % COLORS.length], stroke: "#fff" })
        );
    }
    return React.createElement("g", null,
        React.createElement("rect", { x, y, width, height, fill: COLORS[index % COLORS.length], stroke: "#fff" }),
        React.createElement("text", { x: x + 8, y: y + 18, fill: "#fff", fontSize: 12, fontWeight: 700 }, tickFormatter(name)),
        React.createElement("text", { x: x + 8, y: y + 34, fill: "#e0f2fe", fontSize: 11 }, value)
    );
}

function HeatmapChart({ payload }) {
    const matrix = payload.matrix || [];
    const min = -1;
    const max = 1;
    const color = (value) => {
        const pct = (Number(value) - min) / (max - min);
        const hue = 215 - (pct * 170);
        return `hsl(${hue}, 72%, 52%)`;
    };

    return React.createElement("div", { className: "h-full overflow-auto rounded-xl bg-white p-2" },
        React.createElement("div", { className: "inline-grid min-w-full gap-px", style: { gridTemplateColumns: `140px repeat(${matrix.length}, minmax(74px, 1fr))` } },
            React.createElement("div", null),
            matrix.map((row) => React.createElement("div", { key: `head-${row.column}`, className: "truncate px-2 py-2 text-xs font-semibold text-slate-600", title: row.column }, row.column)),
            matrix.flatMap((row) => [
                React.createElement("div", { key: `row-${row.column}`, className: "truncate px-2 py-2 text-xs font-semibold text-slate-600", title: row.column }, row.column),
                ...row.values.map((cell) => React.createElement("div", {
                    key: `${row.column}-${cell.column}`,
                    className: "flex h-12 items-center justify-center text-xs font-bold text-white",
                    title: `${row.column} / ${cell.column}: ${cell.value}`,
                    style: { backgroundColor: color(cell.value) }
                }, Number(cell.value).toFixed(2)))
            ])
        )
    );
}

window.renderRechartsChart = function renderRechartsChart(element, payload) {
    const root = createRoot(element);
    root.render(React.createElement(ChartShell, { payload }));
    return root;
};

window.rechartsDashboardReady = true;
window.dispatchEvent(new Event("recharts-dashboard-ready"));
