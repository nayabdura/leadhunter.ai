"use client";

import { useEffect, useState } from "react";
import { ListTodo, Play, RefreshCw, CheckCircle2, AlertCircle, Clock, Search } from "lucide-react";
import Link from "next/link";

interface JobData {
  id: number;
  name: string;
  target_url: string;
  scraper_type: string;
  status: string;
  total_leads: number;
  error_message: string | null;
  created_at: string;
}

export default function JobsPage() {
  const [jobs, setJobs] = useState<JobData[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchJobs = async () => {
    setLoading(true);
    try {
      const res = await fetch("http://localhost:8000/api/v1/jobs/");
      if (res.ok) {
        const data = await res.json();
        setJobs(data);
      }
    } catch (err) {
      console.error("Failed to fetch jobs:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleStartJob = async (jobId: number) => {
    try {
      await fetch(`http://localhost:8000/api/v1/jobs/${jobId}/start`, { method: "POST" });
      fetchJobs();
    } catch (err) {
      console.error("Failed to start job:", err);
    }
  };

  useEffect(() => {
    fetchJobs();
    const interval = setInterval(fetchJobs, 4000);
    return () => clearInterval(interval);
  }, []);

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "COMPLETED":
      case "Completed":
        return (
          <span className="inline-flex items-center gap-1 text-xs bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full font-semibold">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
            <span>Completed</span>
          </span>
        );
      case "RUNNING":
      case "Running":
        return (
          <span className="inline-flex items-center gap-1 text-xs bg-brand-50 text-brand-700 border border-brand-200 px-2.5 py-0.5 rounded-full font-semibold animate-pulse">
            <RefreshCw className="w-3.5 h-3.5 animate-spin text-brand-600" />
            <span>Running</span>
          </span>
        );
      case "FAILED":
      case "Failed":
        return (
          <span className="inline-flex items-center gap-1 text-xs bg-rose-50 text-rose-700 border border-rose-200 px-2.5 py-0.5 rounded-full font-semibold">
            <AlertCircle className="w-3.5 h-3.5 text-rose-600" />
            <span>Failed</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 text-xs bg-amber-50 text-amber-700 border border-amber-200 px-2.5 py-0.5 rounded-full font-semibold">
            <Clock className="w-3.5 h-3.5 text-amber-600" />
            <span>{status}</span>
          </span>
        );
    }
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5 tracking-tight">
            <div className="p-2 bg-brand-50 text-brand-600 rounded-lg">
              <ListTodo className="w-5 h-5" />
            </div>
            Scrape Jobs Management
          </h2>
          <p className="text-slate-500 text-sm mt-0.5">
            Monitor, start, and audit background multi-engine lead generation tasks.
          </p>
        </div>

        <button
          onClick={fetchJobs}
          className="self-start sm:self-auto flex items-center space-x-2 bg-white hover:bg-slate-50 border border-slate-200 px-3.5 py-2 rounded-lg text-xs font-semibold text-slate-700 shadow-xs transition-all"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-brand-600" : ""}`} />
          <span>Refresh Queue</span>
        </button>
      </div>

      <div className="bg-white border border-slate-200/90 rounded-xl overflow-hidden shadow-xs">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-700">
            <thead className="bg-slate-50/80 text-slate-500 text-[11px] font-semibold uppercase tracking-wider border-b border-slate-100">
              <tr>
                <th className="px-6 py-3.5">Job Title</th>
                <th className="px-6 py-3.5">Target Query / URL</th>
                <th className="px-6 py-3.5">Status</th>
                <th className="px-6 py-3.5">Extracted Leads</th>
                <th className="px-6 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {jobs.length === 0 ? (
                <tr>
                  <td colSpan={5} className="text-center py-12 text-slate-500">
                    <ListTodo className="w-10 h-10 text-slate-300 mx-auto mb-2" />
                    <p className="font-semibold text-slate-700">No jobs queued</p>
                    <p className="text-xs text-slate-400 mt-1">Go to the Search tab to launch your first extraction job!</p>
                    <Link
                      href="/search"
                      className="inline-flex items-center gap-1.5 bg-brand-600 text-white font-semibold text-xs px-3.5 py-1.5 rounded-lg hover:bg-brand-500 shadow-xs mt-3"
                    >
                      <Search className="w-3.5 h-3.5" />
                      Create New Search
                    </Link>
                  </td>
                </tr>
              ) : (
                jobs.map((job) => (
                  <tr key={job.id} className="hover:bg-slate-50/70 transition-all">
                    <td className="px-6 py-4 font-bold text-slate-900">{job.name}</td>
                    <td className="px-6 py-4 text-xs font-mono text-slate-600 truncate max-w-xs">
                      {job.target_url}
                    </td>
                    <td className="px-6 py-4">{getStatusBadge(job.status)}</td>
                    <td className="px-6 py-4 font-bold text-emerald-700">{job.total_leads} leads</td>
                    <td className="px-6 py-4 text-right">
                      {job.status === "QUEUED" && (
                        <button
                          onClick={() => handleStartJob(job.id)}
                          className="bg-brand-600 hover:bg-brand-700 text-white text-xs px-3 py-1.5 rounded-md transition-all flex items-center gap-1 ml-auto shadow-xs font-semibold"
                        >
                          <Play className="w-3 h-3 fill-current" />
                          <span>Start</span>
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
