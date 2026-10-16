"use client";

import { useEffect, useState } from "react";
import { Globe, RefreshCw, Activity, Monitor, ShieldCheck, Cpu, CheckCircle2 } from "lucide-react";

interface HealthData {
  status: string;
  connected: boolean;
  uptime_seconds: number;
  active_contexts_count: number;
  active_tabs_count: number;
  headless: boolean;
}

interface TabData {
  tab_id: string;
  title: string;
  url: string;
  screenshot_url: string;
}

export default function LiveBrowserPage() {
  const [health, setHealth] = useState<HealthData | null>(null);
  const [tabs, setTabs] = useState<TabData[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchLiveState = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/v1/browser/live");
      if (res.ok) {
        const data = await res.json();
        setHealth(data.engine);
        setTabs(data.tabs || []);
      }
    } catch (err) {
      console.error("Failed to fetch live browser state:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveState();
    const interval = setInterval(fetchLiveState, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5 tracking-tight">
            <div className="p-2 bg-brand-50 text-brand-600 rounded-lg">
              <Globe className="w-5 h-5" />
            </div>
            Live Browser & Anti-Bot Engine
          </h2>
          <p className="text-slate-500 text-sm mt-0.5">
            Real-time Playwright session health, active tab tracking, and live screenshots.
          </p>
        </div>
        <button
          onClick={fetchLiveState}
          disabled={loading}
          className="self-start sm:self-auto flex items-center space-x-2 bg-white hover:bg-slate-50 border border-slate-200 px-3.5 py-2 rounded-lg text-xs font-semibold text-slate-700 shadow-xs transition-all"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-brand-600" : ""}`} />
          <span>Refresh View</span>
        </button>
      </div>

      {/* Engine Health Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-2">
          <div className="flex justify-between items-center text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Engine Status</span>
            <Activity className="w-4 h-4 text-emerald-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900 capitalize flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            {health?.status || "Ready"}
          </p>
          <p className="text-[11px] text-slate-500">Chromium Stealth Initialized</p>
        </div>

        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-2">
          <div className="flex justify-between items-center text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Active Tabs</span>
            <Monitor className="w-4 h-4 text-brand-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900">
            {health?.active_tabs_count ?? 0} Tabs
          </p>
          <p className="text-[11px] text-slate-500">Concurrent browsing contexts</p>
        </div>

        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-2">
          <div className="flex justify-between items-center text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Active Contexts</span>
            <ShieldCheck className="w-4 h-4 text-cyan-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900">
            {health?.active_contexts_count ?? 1} Contexts
          </p>
          <p className="text-[11px] text-slate-500">Isolated cookies & cache</p>
        </div>

        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs space-y-2">
          <div className="flex justify-between items-center text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Execution Mode</span>
            <Cpu className="w-4 h-4 text-amber-600" />
          </div>
          <p className="text-2xl font-extrabold text-slate-900">
            {health?.headless ? "Headless" : "Headful"}
          </p>
          <p className="text-[11px] text-slate-500">Anti-detection user agents</p>
        </div>
      </div>

      {/* Active Tabs Live View */}
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-6">
        <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <span>Active Open Browser Tabs</span>
          <span className="text-xs bg-brand-50 text-brand-700 border border-brand-200 px-2 py-0.5 rounded-full font-semibold">
            {tabs.length} Active
          </span>
        </h3>

        {tabs.length === 0 ? (
          <div className="text-center py-12 border border-dashed border-slate-200 rounded-xl text-slate-500 space-y-2">
            <Globe className="w-10 h-10 mx-auto text-slate-300" />
            <p className="font-semibold text-slate-700">No active browser tabs currently open</p>
            <p className="text-xs text-slate-400 max-w-sm mx-auto">
              Tabs will automatically appear here when an industry search or lead scraping job is navigating websites.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {tabs.map((tab) => (
              <div
                key={tab.tab_id}
                className="bg-slate-50 border border-slate-200 rounded-xl overflow-hidden space-y-3 p-4 shadow-xs"
              >
                <div className="flex justify-between items-center text-xs text-slate-500 border-b border-slate-200 pb-2">
                  <span className="font-mono truncate max-w-[200px]">{tab.tab_id}</span>
                  <span className="text-emerald-700 font-semibold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                    Active
                  </span>
                </div>
                <h4 className="font-bold text-slate-900 truncate text-sm">{tab.title}</h4>
                <p className="text-xs text-brand-600 font-mono truncate">{tab.url}</p>

                {/* Screenshot Frame */}
                <div className="relative rounded-lg overflow-hidden border border-slate-200 bg-slate-900 aspect-video flex items-center justify-center shadow-inner">
                  <img
                    src={`http://localhost:8000${tab.screenshot_url}`}
                    alt={tab.title}
                    className="w-full h-full object-cover"
                    onError={(e) => {
                      (e.target as HTMLElement).style.display = "none";
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
