"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Users,
  ShieldCheck,
  ListTodo,
  Linkedin,
  Zap,
  Globe,
  RefreshCw,
  Search,
  Download,
  Key,
  ShieldAlert,
  CheckCircle2,
  AlertCircle,
  ExternalLink,
  ChevronRight,
  Cpu,
  Chrome,
  Activity,
  ArrowUpRight,
  Clock,
  Sparkles,
} from "lucide-react";

interface LeadItem {
  id: number;
  company_name: string | null;
  website: string | null;
  email: string | null;
  email_status: string | null;
  mx_record_exists: boolean;
  deliverability_score: number | null;
  decision_makers?: any[] | null;
  created_at: string;
}

interface SecurityStatus {
  security_enabled: boolean;
  configured_key_preview: string;
  admin_key_preview: string;
  rate_limiting_enabled: boolean;
  rate_limit_per_minute: number;
  crawler_rate_limit_per_minute: number;
  telemetry: {
    active_clients: number;
    total_processed: number;
    total_throttled: number;
  };
}

export default function DashboardPage() {
  const [leads, setLeads] = useState<LeadItem[]>([]);
  const [activeJobsCount, setActiveJobsCount] = useState<number>(0);
  const [securityStatus, setSecurityStatus] = useState<SecurityStatus | null>(null);
  const [activeProfile, setActiveProfile] = useState<string>("profile_1 (account1@gmail.com)");
  const [loading, setLoading] = useState<boolean>(true);
  const [refreshing, setRefreshing] = useState<boolean>(false);
  const [lastUpdated, setLastUpdated] = useState<string>("");

  const fetchDashboardData = async () => {
    setRefreshing(true);
    try {
      // 1. Fetch Leads
      const leadsRes = await fetch("http://localhost:8000/api/v1/leads/");
      if (leadsRes.ok) {
        const leadsData = await leadsRes.json();
        setLeads(leadsData);
      }

      // 2. Fetch Jobs
      const jobsRes = await fetch("http://localhost:8000/api/v1/jobs/");
      if (jobsRes.ok) {
        const jobsData = await jobsRes.json();
        const active = jobsData.filter((j: any) => j.status === "RUNNING").length;
        setActiveJobsCount(active);
      }

      // 3. Fetch Security Status
      const secRes = await fetch("http://localhost:8000/api/v1/auth/status");
      if (secRes.ok) {
        const secData = await secRes.json();
        setSecurityStatus(secData);
      }

      // 4. Fetch Extension Profile
      const extRes = await fetch("http://localhost:8000/api/v1/extensions/profiles");
      if (extRes.ok) {
        const extData = await extRes.json();
        const cur = extData.profiles?.find((p: any) => p.id === extData.active_profile_id);
        if (cur) {
          setActiveProfile(`${cur.name} (${cur.account_email})`);
        }
      }

      setLastUpdated(new Date().toLocaleTimeString());
    } catch (err) {
      console.error("Dashboard fetch error:", err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
    const interval = setInterval(fetchDashboardData, 8000);
    return () => clearInterval(interval);
  }, []);

  // Compute metrics
  const totalLeads = leads.length;
  const verifiedLeads = leads.filter(
    (l) => l.email_status === "deliverable" || l.mx_record_exists
  ).length;
  const deliverabilityRate =
    totalLeads > 0 ? Math.round((verifiedLeads / totalLeads) * 100) : 100;
  const decisionMakersCount = leads.reduce(
    (acc, l) => acc + (l.decision_makers ? l.decision_makers.length : 0),
    0
  );

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      {/* Top Header & Credentials Alert Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-2xl font-bold text-slate-900 tracking-tight">
              Intelligence & Lead Generation Console
            </h2>
            <span className="inline-flex items-center gap-1 bg-emerald-50 text-emerald-700 text-xs font-semibold px-2.5 py-0.5 rounded-full border border-emerald-200">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              Live Production
            </span>
          </div>
          <p className="text-slate-500 text-sm mt-0.5">
            Real-time multi-engine harvesting, DNS MX verification, and profile quota orchestration.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* Security Status Tag */}
          <div className="bg-white border border-slate-200 px-3 py-1.5 rounded-lg shadow-xs flex items-center gap-2 text-xs text-slate-600">
            <Key className="w-3.5 h-3.5 text-brand-600" />
            <span>Key:</span>
            <span className="font-mono text-slate-800 font-semibold">
              {securityStatus?.configured_key_preview || "lh_live_••••8899"}
            </span>
          </div>

          <button
            onClick={fetchDashboardData}
            disabled={refreshing}
            className="bg-white hover:bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg shadow-xs text-slate-600 hover:text-slate-900 text-xs font-medium flex items-center gap-1.5 transition-all"
            title="Refresh Live Metrics"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? "animate-spin text-brand-600" : ""}`} />
            <span>{refreshing ? "Updating..." : "Refresh"}</span>
          </button>
        </div>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {/* Card 1: Total Leads */}
        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs hover:shadow-card transition-all relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-brand-600 to-indigo-400" />
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Total Leads Extracted
              </p>
              <h3 className="text-3xl font-extrabold text-slate-900 mt-2">
                {loading ? "..." : totalLeads}
              </h3>
            </div>
            <div className="p-2.5 bg-brand-50 text-brand-600 rounded-lg group-hover:scale-105 transition-transform">
              <Users className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-4 flex items-center justify-between text-xs text-slate-500 pt-3 border-t border-slate-100">
            <span className="flex items-center gap-1 text-emerald-600 font-medium">
              <CheckCircle2 className="w-3.5 h-3.5" />
              SQLite Persistent
            </span>
            <Link href="/leads" className="text-brand-600 hover:text-brand-700 font-medium flex items-center gap-0.5">
              View All <ArrowUpRight className="w-3 h-3" />
            </Link>
          </div>
        </div>

        {/* Card 2: MX Verified Rate */}
        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs hover:shadow-card transition-all relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-emerald-500 to-teal-400" />
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Deliverability Rate
              </p>
              <h3 className="text-3xl font-extrabold text-slate-900 mt-2">
                {loading ? "..." : `${deliverabilityRate}%`}
              </h3>
            </div>
            <div className="p-2.5 bg-emerald-50 text-emerald-600 rounded-lg group-hover:scale-105 transition-transform">
              <ShieldCheck className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-4 flex items-center justify-between text-xs text-slate-500 pt-3 border-t border-slate-100">
            <span>{verifiedLeads} Verified Deliverable</span>
            <span className="text-emerald-600 font-medium">DNS MX Tested</span>
          </div>
        </div>

        {/* Card 3: Active Jobs */}
        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs hover:shadow-card transition-all relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-amber-500 to-orange-400" />
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Scraping Jobs
              </p>
              <h3 className="text-3xl font-extrabold text-slate-900 mt-2">
                {loading ? "..." : activeJobsCount} Active
              </h3>
            </div>
            <div className="p-2.5 bg-amber-50 text-amber-600 rounded-lg group-hover:scale-105 transition-transform">
              <ListTodo className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-4 flex items-center justify-between text-xs text-slate-500 pt-3 border-t border-slate-100">
            <span className="flex items-center gap-1">
              <Clock className="w-3.5 h-3.5 text-slate-400" />
              Async Queue
            </span>
            <Link href="/jobs" className="text-brand-600 hover:text-brand-700 font-medium flex items-center gap-0.5">
              Manage <ArrowUpRight className="w-3 h-3" />
            </Link>
          </div>
        </div>

        {/* Card 4: LinkedIn Decision Makers */}
        <div className="bg-white border border-slate-200/90 rounded-xl p-5 shadow-xs hover:shadow-card transition-all relative overflow-hidden group">
          <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-blue-600 to-cyan-500" />
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Decision Makers Found
              </p>
              <h3 className="text-3xl font-extrabold text-slate-900 mt-2">
                {loading ? "..." : decisionMakersCount}
              </h3>
            </div>
            <div className="p-2.5 bg-blue-50 text-blue-600 rounded-lg group-hover:scale-105 transition-transform">
              <Linkedin className="w-5 h-5" />
            </div>
          </div>
          <div className="mt-4 flex items-center justify-between text-xs text-slate-500 pt-3 border-t border-slate-100">
            <span>CEOs, Owners & Directors</span>
            <span className="text-blue-600 font-medium">OSINT Enriched</span>
          </div>
        </div>
      </div>

      {/* Security Credentials & Anti-Bot Defense Radar */}
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-5">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-indigo-50 text-brand-600 rounded-lg">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <div>
              <h3 className="font-bold text-base text-slate-900">Security Credentials & Rate Limiting Guard</h3>
              <p className="text-xs text-slate-500">API Key Authentication, Token Bucket Limiter, and Anti-Bot Stealth Architecture</p>
            </div>
          </div>
          <Link
            href="/settings"
            className="text-xs font-semibold text-brand-600 hover:text-brand-700 bg-brand-50 hover:bg-brand-100/70 px-3 py-1.5 rounded-lg transition-all"
          >
            Configure Security
          </Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {/* Item 1: API Key Auth */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200/70 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-600 uppercase">Authentication</span>
              <span className="text-[10px] bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded-full">
                Active
              </span>
            </div>
            <p className="text-sm font-bold text-slate-900">API Key Enforced</p>
            <p className="text-xs text-slate-500 font-mono">
              Key: {securityStatus?.configured_key_preview || "lh_live_••••8899"}
            </p>
          </div>

          {/* Item 2: Rate Limiting */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200/70 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-600 uppercase">Rate Limiter</span>
              <span className="text-[10px] bg-blue-100 text-blue-800 font-bold px-2 py-0.5 rounded-full">
                120 req/m
              </span>
            </div>
            <p className="text-sm font-bold text-slate-900">Sliding Window Guard</p>
            <p className="text-xs text-slate-500">
              Processed: {securityStatus?.telemetry?.total_processed ?? 0} | Throttled: {securityStatus?.telemetry?.total_throttled ?? 0}
            </p>
          </div>

          {/* Item 3: Anti-Bot Stealth */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200/70 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-600 uppercase">Anti-Bot Shield</span>
              <span className="text-[10px] bg-purple-100 text-purple-800 font-bold px-2 py-0.5 rounded-full">
                Multi-Browser
              </span>
            </div>
            <p className="text-sm font-bold text-slate-900">Captcha Bypass Engine</p>
            <p className="text-xs text-slate-500">Chrome, Brave, Edge, Opera & Firefox</p>
          </div>

          {/* Item 4: Chrome Extension Quotas */}
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200/70 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-600 uppercase">Extension Rotator</span>
              <span className="text-[10px] bg-emerald-100 text-emerald-800 font-bold px-2 py-0.5 rounded-full">
                Connected
              </span>
            </div>
            <p className="text-sm font-bold text-slate-900 truncate">{activeProfile}</p>
            <p className="text-xs text-slate-500">ContactOut, SalesSQL & Apollo.io</p>
          </div>
        </div>
      </div>

      {/* Quick Launch Action Center */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Link
          href="/search"
          className="bg-white hover:bg-slate-50 border border-slate-200/90 rounded-xl p-4 shadow-xs flex items-center gap-3.5 group transition-all"
        >
          <div className="p-3 bg-brand-50 text-brand-600 rounded-xl group-hover:bg-brand-600 group-hover:text-white transition-colors">
            <Search className="w-5 h-5" />
          </div>
          <div>
            <h4 className="font-bold text-sm text-slate-900">Launch Search</h4>
            <p className="text-xs text-slate-500">Multi-engine lead harvesting</p>
          </div>
        </Link>

        <Link
          href="/leads"
          className="bg-white hover:bg-slate-50 border border-slate-200/90 rounded-xl p-4 shadow-xs flex items-center gap-3.5 group transition-all"
        >
          <div className="p-3 bg-emerald-50 text-emerald-600 rounded-xl group-hover:bg-emerald-600 group-hover:text-white transition-colors">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <div>
            <h4 className="font-bold text-sm text-slate-900">Verify Leads</h4>
            <p className="text-xs text-slate-500">DNS MX & Deliverability check</p>
          </div>
        </Link>

        <Link
          href="/settings"
          className="bg-white hover:bg-slate-50 border border-slate-200/90 rounded-xl p-4 shadow-xs flex items-center gap-3.5 group transition-all"
        >
          <div className="p-3 bg-purple-50 text-purple-600 rounded-xl group-hover:bg-purple-600 group-hover:text-white transition-colors">
            <Chrome className="w-5 h-5" />
          </div>
          <div>
            <h4 className="font-bold text-sm text-slate-900">Rotate Profiles</h4>
            <p className="text-xs text-slate-500">Shift Gmail & Chrome quota</p>
          </div>
        </Link>

        <Link
          href="/exports"
          className="bg-white hover:bg-slate-50 border border-slate-200/90 rounded-xl p-4 shadow-xs flex items-center gap-3.5 group transition-all"
        >
          <div className="p-3 bg-blue-50 text-blue-600 rounded-xl group-hover:bg-blue-600 group-hover:text-white transition-colors">
            <Download className="w-5 h-5" />
          </div>
          <div>
            <h4 className="font-bold text-sm text-slate-900">Export Outreach CSV</h4>
            <p className="text-xs text-slate-500">Instantly & Smartlead ready</p>
          </div>
        </Link>
      </div>

      {/* Recent Discovered Leads Preview */}
      <div className="bg-white border border-slate-200/90 rounded-xl shadow-xs overflow-hidden">
        <div className="p-5 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h3 className="font-bold text-base text-slate-900">Recent Discovered Leads</h3>
            <p className="text-xs text-slate-500">Fresh leads harvested with verified MX records and decision maker intelligence</p>
          </div>
          <Link
            href="/leads"
            className="text-xs font-semibold text-brand-600 hover:text-brand-700 flex items-center gap-1"
          >
            <span>View All Leads</span>
            <ChevronRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="overflow-x-auto">
          {leads.length === 0 ? (
            <div className="p-12 text-center space-y-3">
              <Users className="w-10 h-10 text-slate-300 mx-auto" />
              <p className="text-sm font-semibold text-slate-700">No leads extracted yet</p>
              <p className="text-xs text-slate-500 max-w-sm mx-auto">
                Launch an industry keyword search to automatically discover companies, verify DNS MX records, and extract decision makers.
              </p>
              <Link
                href="/search"
                className="inline-flex items-center gap-1.5 bg-brand-600 text-white font-semibold text-xs px-4 py-2 rounded-lg hover:bg-brand-500 shadow-sm"
              >
                <Search className="w-3.5 h-3.5" />
                Start Search Now
              </Link>
            </div>
          ) : (
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50/80 text-[11px] font-semibold text-slate-500 uppercase tracking-wider border-b border-slate-100">
                <tr>
                  <th className="py-3 px-5">Company / Business</th>
                  <th className="py-3 px-5">Website</th>
                  <th className="py-3 px-5">Primary Contact Email</th>
                  <th className="py-3 px-5">MX Verification</th>
                  <th className="py-3 px-5">Decision Makers</th>
                  <th className="py-3 px-5 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {leads.slice(0, 6).map((lead) => {
                  const dmCount = lead.decision_makers ? lead.decision_makers.length : 0;
                  const isVerified = lead.email_status === "deliverable" || lead.mx_record_exists;

                  return (
                    <tr key={lead.id} className="hover:bg-slate-50/70 transition-colors">
                      <td className="py-3.5 px-5 font-semibold text-slate-900">
                        {lead.company_name || `Lead #${lead.id}`}
                      </td>
                      <td className="py-3.5 px-5 text-slate-600">
                        {lead.website ? (
                          <a
                            href={lead.website.startsWith("http") ? lead.website : `https://${lead.website}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-brand-600 hover:text-brand-700 hover:underline flex items-center gap-1 text-xs font-mono"
                          >
                            <span>{lead.website.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "")}</span>
                            <ExternalLink className="w-3 h-3" />
                          </a>
                        ) : (
                          <span className="text-slate-400 text-xs">N/A</span>
                        )}
                      </td>
                      <td className="py-3.5 px-5 font-mono text-xs text-slate-700">
                        <div className="flex items-center gap-1.5 flex-wrap">
                          <span className="font-medium text-slate-800">{lead.primary_email || lead.email || "No email detected"}</span>
                          {lead.all_found_emails && lead.all_found_emails.length > 1 && (
                            <Link
                              href="/leads"
                              title={`Discovered Emails (${lead.all_found_emails.length}): ${lead.all_found_emails.join(", ")}`}
                              className="inline-flex items-center bg-emerald-50 text-emerald-700 border border-emerald-200 text-[10px] font-sans font-semibold px-1.5 py-0.2 rounded hover:bg-emerald-100 transition-colors"
                            >
                              +{lead.all_found_emails.length - 1} more
                            </Link>
                          )}
                        </div>
                      </td>
                      <td className="py-3.5 px-5">
                        {isVerified ? (
                          <span className="inline-flex items-center gap-1 bg-emerald-50 text-emerald-700 text-xs font-semibold px-2 py-0.5 rounded-full border border-emerald-200">
                            <CheckCircle2 className="w-3 h-3 text-emerald-500" />
                            Verified MX
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 bg-amber-50 text-amber-700 text-xs font-semibold px-2 py-0.5 rounded-full border border-amber-200">
                            <AlertCircle className="w-3 h-3 text-amber-500" />
                            Pending Check
                          </span>
                        )}
                      </td>
                      <td className="py-3.5 px-5">
                        {dmCount > 0 ? (
                          <span className="inline-flex items-center gap-1 bg-blue-50 text-blue-700 text-xs font-semibold px-2 py-0.5 rounded-full border border-blue-200">
                            <Linkedin className="w-3 h-3 text-blue-500" />
                            {dmCount} Identified
                          </span>
                        ) : (
                          <span className="text-slate-400 text-xs">Standard Role</span>
                        )}
                      </td>
                      <td className="py-3.5 px-5 text-right">
                        <Link
                          href="/leads"
                          className="text-xs font-medium text-slate-600 hover:text-brand-600 transition-colors"
                        >
                          Details →
                        </Link>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
