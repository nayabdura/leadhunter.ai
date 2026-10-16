"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import {
  Search,
  Building2,
  MapPin,
  Globe2,
  Play,
  CheckCircle2,
  Loader2,
  Sparkles,
  RefreshCw,
  Trash2,
  Cpu,
  ShieldCheck,
  Zap,
} from "lucide-react";

const INDUSTRIES = [
  "Roofing",
  "HVAC",
  "Plumber",
  "Taxi",
  "Dentist",
  "Law Firm",
  "Restaurant",
  "Electrician",
  "Cleaning",
  "Moving",
  "Construction",
];

const CITIES = [
  "Houston",
  "Austin",
  "Dallas",
  "Miami",
  "Chicago",
  "Phoenix",
  "Los Angeles",
  "New York",
  "Orlando",
  "Atlanta",
];

const COUNTRIES = ["USA", "Canada", "UK", "Australia"];

const PROVIDERS = [
  { id: "google_maps", label: "Google Maps (Local Businesses & Verified Phones)" },
  { id: "duckduckgo", label: "DuckDuckGo (Fast Organic Web Results)" },
  { id: "bing", label: "Bing Search (Enterprise Organic Fallback)" },
  { id: "brave", label: "Brave Search (Independent Anti-Bot Index)" },
  { id: "google", label: "Google Search (Web Waterfall)" },
];

export default function SearchPage() {
  const router = useRouter();
  const [industry, setIndustry] = useState("Roofing");
  const [city, setCity] = useState("Houston");
  const [country, setCountry] = useState("USA");
  const [provider, setProvider] = useState("google_maps");
  const [maxResults, setMaxResults] = useState(25);
  const [bypassCache, setBypassCache] = useState(true);
  const [customKeyword, setCustomKeyword] = useState("");
  const [loading, setLoading] = useState(false);
  const [clearingCache, setClearingCache] = useState(false);
  const [cacheMessage, setCacheMessage] = useState("");
  const [activeJobId, setActiveJobId] = useState<number | null>(null);
  const [currentStage, setCurrentStage] = useState(0);

  const STAGES = [
    "Searching Provider Waterfall (Google Maps → DDG → Bing → Brave)...",
    "Collecting Fresh Business URLs with Feed Scrolling & Pagination...",
    "Filtering Non-Client Directories (Yelp, Angi, YellowPages, Social)...",
    "Deep-Crawling Websites (Homepage → Contact → About → Team)...",
    "Extracting Multi-Channel Contacts & Verifying DNS MX Mail Servers...",
    "Scoring Contact Opportunities & Generating Sales Hooks...",
    "Completed Cleanly!",
  ];

  const handleClearCache = async () => {
    setClearingCache(true);
    setCacheMessage("");
    try {
      const res = await fetch("http://localhost:8000/api/v1/search/clear-cache", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({}),
      });
      if (res.ok) {
        const data = await res.json();
        setCacheMessage(data.message || "Search cache cleared successfully!");
      } else {
        setCacheMessage("Failed to clear cache.");
      }
    } catch {
      setCacheMessage("Error connecting to backend API.");
    } finally {
      setClearingCache(false);
      setTimeout(() => setCacheMessage(""), 5000);
    }
  };

  const handleStartSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setCurrentStage(0);

    const customList = customKeyword.trim() ? [customKeyword.trim()] : undefined;

    try {
      const res = await fetch("http://localhost:8000/api/v1/jobs/industry-search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          industry,
          city,
          country,
          provider,
          max_results: maxResults,
          bypass_cache: bypassCache,
          custom_keywords: customList,
        }),
      });

      if (res.ok) {
        const job = await res.json();
        setActiveJobId(job.id);
      } else {
        alert("Failed to start industry search");
        setLoading(false);
      }
    } catch (err) {
      console.error(err);
      alert("Error connecting to backend API");
      setLoading(false);
    }
  };

  // Poll active job status & update stage progress
  useEffect(() => {
    if (!activeJobId) return;

    const interval = setInterval(async () => {
      try {
        const res = await fetch(`http://localhost:8000/api/v1/jobs/${activeJobId}`);
        if (res.ok) {
          const job = await res.json();

          if (job.status === "RUNNING") {
            setCurrentStage((prev) => (prev < 5 ? prev + 1 : prev));
          } else if (job.status === "COMPLETED") {
            setCurrentStage(6);
            setLoading(false);
            clearInterval(interval);
            setTimeout(() => {
              router.push("/leads");
            }, 1200);
          } else if (job.status === "FAILED") {
            alert(`Job failed: ${job.error_message}`);
            setLoading(false);
            clearInterval(interval);
          }
        }
      } catch (err) {
        console.error("Error polling job status:", err);
      }
    }, 2500);

    return () => clearInterval(interval);
  }, [activeJobId, router]);

  return (
    <div className="max-w-4xl mx-auto space-y-8 pb-12">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5 tracking-tight">
            <div className="p-2 bg-brand-50 text-brand-600 rounded-lg">
              <Search className="w-5 h-5" />
            </div>
            Live Search & Multi-Engine Lead Harvester
          </h2>
          <p className="text-slate-500 text-sm mt-1">
            Query real local business websites, filter directory aggregators, extract verified emails, and score opportunities.
          </p>
        </div>

        <button
          type="button"
          onClick={handleClearCache}
          disabled={clearingCache || loading}
          className="self-start md:self-auto bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 text-xs font-medium px-3.5 py-2 rounded-lg flex items-center gap-2 shadow-xs transition-all hover:text-slate-900"
          title="Purge 24h search engine cache to force fresh discoveries"
        >
          {clearingCache ? (
            <Loader2 className="w-3.5 h-3.5 animate-spin text-brand-600" />
          ) : (
            <Trash2 className="w-3.5 h-3.5 text-rose-500" />
          )}
          <span>Purge Search Cache</span>
        </button>
      </div>

      {cacheMessage && (
        <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs px-4 py-3 rounded-lg flex items-center gap-2 shadow-xs">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
          <span>{cacheMessage}</span>
        </div>
      )}

      <div className="bg-white border border-slate-200/90 rounded-xl p-8 shadow-xs space-y-6">
        <form onSubmit={handleStartSearch} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Industry Selector */}
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                <Building2 className="w-4 h-4 text-brand-600" />
                Select Industry
              </label>
              <select
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
                disabled={loading}
                className="w-full bg-white border border-slate-300 rounded-lg px-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs"
              >
                {INDUSTRIES.map((ind) => (
                  <option key={ind} value={ind}>
                    {ind}
                  </option>
                ))}
              </select>
            </div>

            {/* City Selector / Input */}
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                <MapPin className="w-4 h-4 text-cyan-600" />
                Target City
              </label>
              <input
                type="text"
                value={city}
                onChange={(e) => setCity(e.target.value)}
                placeholder="e.g. Houston, Austin"
                disabled={loading}
                className="w-full bg-white border border-slate-300 rounded-lg px-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs placeholder:text-slate-400"
              />
            </div>

            {/* Country Selector */}
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                <Globe2 className="w-4 h-4 text-emerald-600" />
                Country
              </label>
              <select
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                disabled={loading}
                className="w-full bg-white border border-slate-300 rounded-lg px-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs"
              >
                {COUNTRIES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-4 border-t border-slate-100">
            {/* Primary Search Provider */}
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                <Cpu className="w-4 h-4 text-purple-600" />
                Primary Search Engine Provider
              </label>
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                disabled={loading}
                className="w-full bg-white border border-slate-300 rounded-lg px-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs"
              >
                {PROVIDERS.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Custom Search Query Override */}
            <div className="space-y-2">
              <label className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-2">
                <Search className="w-4 h-4 text-amber-600" />
                Custom Query / Keyword (Optional)
              </label>
              <input
                type="text"
                value={customKeyword}
                onChange={(e) => setCustomKeyword(e.target.value)}
                placeholder="Leave blank for automatic variations, or type custom"
                disabled={loading}
                className="w-full bg-white border border-slate-300 rounded-lg px-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs placeholder:text-slate-400"
              />
            </div>
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-4 border-t border-slate-100">
            <div className="flex items-center gap-6">
              <div className="text-xs text-slate-600">
                Max Targets:{" "}
                <select
                  value={maxResults}
                  onChange={(e) => setMaxResults(Number(e.target.value))}
                  disabled={loading}
                  className="bg-white border border-slate-300 rounded px-2.5 py-1 text-slate-900 font-mono text-xs ml-1 shadow-xs"
                >
                  <option value={10}>10 websites</option>
                  <option value={20}>20 websites</option>
                  <option value={30}>30 websites</option>
                  <option value={50}>50 websites</option>
                </select>
              </div>

              <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={bypassCache}
                  onChange={(e) => setBypassCache(e.target.checked)}
                  disabled={loading}
                  className="rounded border-slate-300 text-brand-600 focus:ring-brand-500"
                />
                <span className="flex items-center gap-1 font-medium">
                  <RefreshCw className="w-3.5 h-3.5 text-brand-600" />
                  Bypass Cache (Force Fresh Crawl)
                </span>
              </label>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white font-semibold text-sm px-6 py-2.5 rounded-lg flex items-center justify-center gap-2 transition-all shadow-sm hover:shadow"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Harvesting Leads Live...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-current" />
                  <span>Start Live Industry Search</span>
                </>
              )}
            </button>
          </div>
        </form>

        {/* Live Progress Stage Stepper */}
        {loading && (
          <div className="bg-slate-50 border border-brand-200 rounded-xl p-6 space-y-4 shadow-xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-brand-700 uppercase tracking-wider flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-brand-600" />
                Live Execution Progress Tracker
              </span>
              <span className="text-xs text-slate-600 font-mono">Stage {currentStage + 1} of 7</span>
            </div>

            <div className="space-y-2">
              {STAGES.map((stageText, idx) => {
                const isDone = idx < currentStage;
                const isCurrent = idx === currentStage;

                return (
                  <div
                    key={idx}
                    className={`flex items-center space-x-3 text-xs p-2.5 rounded-lg transition-all ${
                      isCurrent
                        ? "bg-white text-brand-700 font-bold border border-brand-300 shadow-xs"
                        : isDone
                        ? "text-emerald-700 bg-emerald-50/50"
                        : "text-slate-400"
                    }`}
                  >
                    {isDone ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
                    ) : isCurrent ? (
                      <Loader2 className="w-4 h-4 text-brand-600 animate-spin flex-shrink-0" />
                    ) : (
                      <div className="w-4 h-4 rounded-full border border-slate-300 flex-shrink-0" />
                    )}
                    <span>{stageText}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
