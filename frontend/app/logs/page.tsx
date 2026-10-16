"use client";

import { useState, useEffect } from "react";
import { Terminal, RefreshCw, FileText, AlertCircle, Loader2, Download, Search } from "lucide-react";

const LOG_FILES = [
  { id: "backend.log", label: "Backend Service (FastAPI)" },
  { id: "browser.log", label: "Browser Stealth Engine" },
  { id: "scraper.log", label: "Scraper & Contact Extractor" },
  { id: "errors.log", label: "System Errors & Exceptions" },
];

export default function LogsPage() {
  const [selectedLog, setSelectedLog] = useState("backend.log");
  const [lines, setLines] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState("");
  const [autoRefresh, setAutoRefresh] = useState(true);

  const fetchLogContent = async () => {
    setLoading(true);
    try {
      const res = await fetch(`http://localhost:8000/api/v1/logs/${selectedLog}?lines=150`);
      if (res.ok) {
        const data = await res.json();
        setLines(data.lines || []);
      }
    } catch (err) {
      console.error("Failed to fetch log content:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogContent();
  }, [selectedLog]);

  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(fetchLogContent, 5000);
    return () => clearInterval(interval);
  }, [selectedLog, autoRefresh]);

  const filteredLines = filter.trim()
    ? lines.filter((l) => l.toLowerCase().includes(filter.toLowerCase()))
    : lines;

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5 tracking-tight">
            <div className="p-2 bg-brand-50 text-brand-600 rounded-lg">
              <Terminal className="w-5 h-5" />
            </div>
            System Log Inspector
          </h2>
          <p className="text-slate-500 text-sm mt-0.5">
            Real-time multi-file streaming logs from FastAPI, Playwright stealth pools, and scrapers.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <label className="flex items-center gap-1.5 text-xs text-slate-600 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={autoRefresh}
              onChange={(e) => setAutoRefresh(e.target.checked)}
              className="rounded border-slate-300 text-brand-600 focus:ring-brand-500"
            />
            <span className="font-medium">Auto-Stream (5s)</span>
          </label>

          <button
            onClick={fetchLogContent}
            disabled={loading}
            className="flex items-center space-x-1.5 bg-white hover:bg-slate-50 border border-slate-200 px-3.5 py-2 rounded-lg text-xs font-semibold text-slate-700 shadow-xs transition-all"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-brand-600" : ""}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {/* Log Selector Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3 text-xs">
        {LOG_FILES.map((f) => (
          <button
            key={f.id}
            onClick={() => setSelectedLog(f.id)}
            className={`px-3.5 py-1.5 rounded-lg font-medium transition-all flex items-center gap-2 ${
              selectedLog === f.id
                ? "bg-brand-600 text-white shadow-xs"
                : "bg-white text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200"
            }`}
          >
            <FileText className="w-3.5 h-3.5" />
            <span>{f.label}</span>
          </button>
        ))}
      </div>

      {/* Search Filter Bar */}
      <div className="relative">
        <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
        <input
          type="text"
          placeholder="Filter log stream by keyword (e.g. error, 200, MX, rate_limit, captcha)..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="w-full bg-white border border-slate-300 rounded-lg pl-9 pr-4 py-2 text-xs text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs placeholder:text-slate-400"
        />
      </div>

      {/* Terminal View Container */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-card">
        <div className="px-4 py-2.5 bg-slate-950 border-b border-slate-800 flex items-center justify-between text-xs text-slate-400">
          <div className="flex items-center gap-2 font-mono">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
            <span className="text-slate-300 font-semibold">{selectedLog}</span>
            <span>({filteredLines.length} lines shown)</span>
          </div>
          <span className="text-[11px] text-slate-500">UTF-8 • Tail 150</span>
        </div>

        <div className="p-4 font-mono text-xs text-slate-300 max-h-[500px] overflow-y-auto space-y-1 select-text">
          {loading && lines.length === 0 ? (
            <div className="py-12 text-center text-slate-500 flex items-center justify-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin text-brand-400" />
              <span>Streaming logs...</span>
            </div>
          ) : filteredLines.length === 0 ? (
            <div className="py-12 text-center text-slate-500">
              No matching log entries found.
            </div>
          ) : (
            filteredLines.map((line, idx) => {
              const isError = line.includes("ERROR") || line.includes("Exception") || line.includes("FAILED");
              const isWarning = line.includes("WARNING") || line.includes("Throttled");
              const isSuccess = line.includes("SUCCESS") || line.includes("200 OK") || line.includes("verified");

              return (
                <div
                  key={idx}
                  className={`leading-relaxed py-0.5 px-1 rounded transition-colors hover:bg-slate-800/60 ${
                    isError
                      ? "text-rose-400 bg-rose-500/10"
                      : isWarning
                      ? "text-amber-300 bg-amber-500/10"
                      : isSuccess
                      ? "text-emerald-300"
                      : "text-slate-300"
                  }`}
                >
                  <span className="text-slate-600 select-none mr-3 text-[10px]">
                    {String(idx + 1).padStart(3, "0")}
                  </span>
                  <span>{line}</span>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}
