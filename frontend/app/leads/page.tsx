"use client";

import { useEffect, useState } from "react";
import {
  Users,
  Mail,
  Phone,
  Globe,
  Search,
  Flame,
  Zap,
  Snowflake,
  ExternalLink,
  ShieldCheck,
  AlertTriangle,
  MessageSquare,
  Calendar,
  Check,
  Trash2,
  RefreshCw,
  CheckCircle2,
  XCircle,
  Loader2,
  Sparkles,
  Server,
  Linkedin,
  Briefcase,
  ShieldAlert,
  UserCheck,
  ChevronDown,
  Copy,
} from "lucide-react";

interface VerificationDetails {
  mx_records?: string[];
  mail_provider?: string;
  is_role_account?: boolean;
  reason?: string;
  smtp_details?: {
    deliverable?: boolean;
    smtp_code?: number;
    response?: string;
  };
}

interface DecisionMaker {
  name: string;
  first_name?: string;
  last_name?: string;
  title: string;
  linkedin_url?: string;
  primary_email?: string;
  generated_emails?: string[];
}

interface LeadData {
  id: number;
  company_name: string | null;
  website: string | null;
  email: string | null;
  primary_email: string | null;
  all_found_emails: string[] | null;
  generated_emails: string[] | null;
  email_source: string | null;
  email_confidence: number | null;
  mx_record_exists: boolean;
  email_status?: string | null;
  smtp_verified?: boolean | null;
  deliverability_score?: number | null;
  verification_details?: VerificationDetails | null;
  decision_makers?: DecisionMaker[] | null;
  company_linkedin?: string | null;
  crawler_strategy_used?: string | null;
  captcha_detected?: boolean;
  phone: string | null;
  contact_form: boolean;
  whatsapp: boolean;
  telegram: boolean;
  google_maps: boolean;
  contact_methods: string[] | null;
  contact_opportunity_score: number | null;
  linkedin: string | null;
  facebook: string | null;
  instagram: string | null;
  twitter: string | null;
  youtube: string | null;
  contact_page_found: boolean;
  contact_page_url: string | null;
  cms: string | null;
  business_category: string | null;
  company_size: string | null;
  country: string | null;
  website_score: number | null;
  seo_score: number | null;
  performance_score: number | null;
  lead_score: number | null;
  has_chatbot: boolean;
  has_booking_system: boolean;
  has_pixel: boolean;
  detected_opportunities: string[] | null;
  priority_level: string | null;
  priority_reason: string | null;
  outreach_angle: string | null;
  services_to_pitch: string[] | null;
  thumbnail_path: string | null;
  notes: string | null;
  created_at: string;
}

export default function LeadsPage() {
  const [leads, setLeads] = useState<LeadData[]>([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [loading, setLoading] = useState(false);
  const [verifyingId, setVerifyingId] = useState<number | null>(null);
  const [batchVerifying, setBatchVerifying] = useState(false);
  const [actionMessage, setActionMessage] = useState("");
  const [copiedEmail, setCopiedEmail] = useState<string | null>(null);

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedEmail(text);
    setTimeout(() => setCopiedEmail(null), 2000);
  };

  const fetchLeads = async () => {
    setLoading(true);
    try {
      let url = "http://localhost:8000/api/v1/leads/";
      const params = new URLSearchParams();
      if (search) params.append("search", search);
      if (statusFilter !== "all") params.append("status_filter", statusFilter);
      if (params.toString()) url += `?${params.toString()}`;

      const res = await fetch(url);
      if (res.ok) {
        const data = await res.json();
        setLeads(data);
      }
    } catch (err) {
      console.error("Failed to fetch leads:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeads();
  }, [search, statusFilter]);

  const handleVerifyLead = async (leadId: number) => {
    setVerifyingId(leadId);
    setActionMessage("");
    try {
      const res = await fetch(`http://localhost:8000/api/v1/leads/${leadId}/verify?check_smtp=true`, {
        method: "POST",
      });
      if (res.ok) {
        const updatedLead = await res.json();
        setLeads((prev) => prev.map((l) => (l.id === leadId ? updatedLead : l)));
        setActionMessage(`Lead #${leadId} verified: ${updatedLead.email_status} (${updatedLead.deliverability_score || 0}% score)`);
      } else {
        const err = await res.json();
        alert(err.detail || "Verification failed");
      }
    } catch {
      alert("Error verifying lead email");
    } finally {
      setVerifyingId(null);
      setTimeout(() => setActionMessage(""), 5000);
    }
  };

  const handleBatchVerify = async () => {
    setBatchVerifying(true);
    setActionMessage("");
    try {
      const res = await fetch("http://localhost:8000/api/v1/leads/batch-verify", {
        method: "POST",
      });
      if (res.ok) {
        const data = await res.json();
        setActionMessage(data.message);
        fetchLeads();
      }
    } catch {
      alert("Error running batch verification");
    } finally {
      setBatchVerifying(false);
      setTimeout(() => setActionMessage(""), 5000);
    }
  };

  const handleDeleteLead = async (leadId: number) => {
    if (!confirm("Are you sure you want to delete this lead?")) return;
    try {
      const res = await fetch(`http://localhost:8000/api/v1/leads/${leadId}`, {
        method: "DELETE",
      });
      if (res.ok) {
        setLeads((prev) => prev.filter((l) => l.id !== leadId));
      }
    } catch {
      alert("Error deleting lead");
    }
  };

  const handleClearAllLeads = async () => {
    if (!confirm("Are you sure you want to delete ALL leads in the database? This cannot be undone.")) return;
    try {
      const res = await fetch("http://localhost:8000/api/v1/leads/", {
        method: "DELETE",
      });
      if (res.ok) {
        setLeads([]);
        setActionMessage("All leads deleted from database.");
        setTimeout(() => setActionMessage(""), 5000);
      }
    } catch {
      alert("Error clearing leads");
    }
  };

  const getPriorityBadge = (priority: string | null) => {
    if (!priority) return null;
    if (priority.includes("Hot")) {
      return (
        <span className="flex items-center gap-1 text-xs bg-rose-50 text-rose-700 border border-rose-200 px-2.5 py-0.5 rounded-full font-bold">
          <Flame className="w-3.5 h-3.5 text-rose-500" />
          <span>Hot Lead</span>
        </span>
      );
    }
    if (priority.includes("Warm")) {
      return (
        <span className="flex items-center gap-1 text-xs bg-amber-50 text-amber-700 border border-amber-200 px-2.5 py-0.5 rounded-full font-bold">
          <Zap className="w-3.5 h-3.5 text-amber-500" />
          <span>Warm Lead</span>
        </span>
      );
    }
    return (
      <span className="flex items-center gap-1 text-xs bg-slate-100 text-slate-700 border border-slate-200 px-2.5 py-0.5 rounded-full font-bold">
        <Snowflake className="w-3.5 h-3.5 text-slate-500" />
        <span>Cold Lead</span>
      </span>
    );
  };

  const getEmailBadge = (lead: LeadData) => {
    const status = lead.email_status || (lead.email_source === "GENERATED" ? "generated_suggestion" : "verified_deliverable");
    const score = lead.deliverability_score || lead.email_confidence || 75;

    if (status === "verified_deliverable" || lead.mx_record_exists) {
      return (
        <span className="flex items-center gap-1 text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full font-mono font-medium">
          <CheckCircle2 className="w-3 h-3 text-emerald-600" />
          <span>Verified Deliverable ({score}%)</span>
        </span>
      );
    }
    if (status === "role_account") {
      return (
        <span className="flex items-center gap-1 text-[11px] bg-blue-50 text-blue-700 border border-blue-200 px-2.5 py-0.5 rounded-full font-mono font-medium">
          <ShieldCheck className="w-3 h-3 text-blue-600" />
          <span>Role Mailbox ({score}%)</span>
        </span>
      );
    }
    if (status === "disposable" || status === "bounced" || status === "no_mx_records" || status === "invalid_syntax") {
      return (
        <span className="flex items-center gap-1 text-[11px] bg-rose-50 text-rose-700 border border-rose-200 px-2.5 py-0.5 rounded-full font-mono font-medium">
          <XCircle className="w-3 h-3 text-rose-600" />
          <span>Invalid / Bounced ({status.replace("_", " ")})</span>
        </span>
      );
    }
    if (lead.email_source === "GENERATED") {
      return (
        <span className="flex items-center gap-1 text-[11px] bg-amber-50 text-amber-700 border border-amber-200 px-2.5 py-0.5 rounded-full font-mono font-medium">
          <AlertTriangle className="w-3 h-3 text-amber-600" />
          <span>Pattern Guess ({score}%)</span>
        </span>
      );
    }
    return (
      <span className="flex items-center gap-1 text-[11px] bg-slate-100 text-slate-700 border border-slate-200 px-2.5 py-0.5 rounded-full font-mono font-medium">
        <span>Found Unverified ({score}%)</span>
      </span>
    );
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-12">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5 tracking-tight">
            <div className="p-2 bg-brand-50 text-brand-600 rounded-lg">
              <Users className="w-5 h-5" />
            </div>
            Contact Intelligence & Lead Database
          </h2>
          <p className="text-slate-500 text-sm mt-0.5">
            Prioritized business prospects with live DNS MX verification, multi-channel contact methods, and sales hooks.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={handleBatchVerify}
            disabled={batchVerifying || leads.length === 0}
            className="bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white text-xs px-3.5 py-2 rounded-lg flex items-center gap-2 font-semibold transition-all shadow-xs"
            title="Run DNS MX verification on all unverified leads"
          >
            {batchVerifying ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <ShieldCheck className="w-3.5 h-3.5" />}
            <span>Batch Verify All</span>
          </button>

          <button
            type="button"
            onClick={handleClearAllLeads}
            disabled={leads.length === 0}
            className="bg-white hover:bg-rose-50 border border-slate-200 hover:border-rose-300 text-slate-600 hover:text-rose-700 text-xs px-3 py-2 rounded-lg flex items-center gap-1.5 transition-all shadow-xs"
            title="Clear all leads from database"
          >
            <Trash2 className="w-3.5 h-3.5 text-rose-500" />
            <span>Clear Leads</span>
          </button>

          <div className="relative w-full md:w-64">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search company, email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full bg-white border border-slate-300 rounded-lg pl-9 pr-4 py-2 text-xs text-slate-900 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs placeholder:text-slate-400"
            />
          </div>
        </div>
      </div>

      {actionMessage && (
        <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs px-4 py-3 rounded-lg flex items-center gap-2 shadow-xs">
          <Sparkles className="w-4 h-4 text-emerald-600 flex-shrink-0" />
          <span>{actionMessage}</span>
        </div>
      )}

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-200 pb-3 text-xs overflow-x-auto">
        <span className="text-slate-500 mr-2 font-semibold">Filter:</span>
        {[
          { id: "all", label: `All (${leads.length})` },
          { id: "verified_deliverable", label: "Verified Deliverable" },
          { id: "role_account", label: "Role Mailboxes" },
          { id: "generated_suggestion", label: "Pattern Guesses" },
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setStatusFilter(tab.id)}
            className={`px-3 py-1.5 rounded-lg transition-all font-medium ${
              statusFilter === tab.id
                ? "bg-brand-600 text-white shadow-xs"
                : "bg-white text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-5">
        {loading ? (
          <div className="bg-white border border-slate-200/90 rounded-xl p-12 text-center text-slate-500 space-y-3 shadow-xs">
            <Loader2 className="w-8 h-8 animate-spin mx-auto text-brand-600" />
            <p className="text-sm font-medium">Loading leads database...</p>
          </div>
        ) : leads.length === 0 ? (
          <div className="bg-white border border-slate-200/90 rounded-xl p-12 text-center text-slate-500 space-y-3 shadow-xs">
            <Users className="w-12 h-12 mx-auto text-slate-300" />
            <p className="font-semibold text-slate-800">No leads found</p>
            <p className="text-xs max-w-sm mx-auto">
              Go to the Search tab to harvest your first batch of qualified leads with verified MX records.
            </p>
          </div>
        ) : (
          leads.map((lead) => {
            const isVerifying = verifyingId === lead.id;
            const primaryEmail = lead.primary_email || lead.email;

            return (
              <div
                key={lead.id}
                className="bg-white border border-slate-200/90 hover:border-slate-300 rounded-xl p-6 transition-all space-y-5 shadow-xs hover:shadow-card relative"
              >
                <div className="flex flex-col md:flex-row justify-between gap-4 border-b border-slate-100 pb-4">
                  <div className="flex items-start space-x-4">
                    <div className="w-20 h-14 rounded-lg bg-slate-100 border border-slate-200 overflow-hidden flex-shrink-0 relative hidden sm:flex items-center justify-center">
                      {lead.thumbnail_path ? (
                        <img
                          src={`http://localhost:8000${lead.thumbnail_path}`}
                          alt={lead.company_name || "Thumbnail"}
                          className="w-full h-full object-cover"
                          onError={(e) => {
                            (e.target as HTMLElement).style.display = "none";
                          }}
                        />
                      ) : (
                        <Globe className="w-6 h-6 text-slate-400" />
                      )}
                    </div>

                    <div>
                      <div className="flex items-center space-x-3">
                        <h3 className="text-lg font-bold text-slate-900">{lead.company_name || "Unknown Company"}</h3>
                        {getPriorityBadge(lead.priority_level)}
                      </div>

                      <a
                        href={lead.website || "#"}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs text-brand-600 hover:text-brand-700 hover:underline flex items-center gap-1 font-mono mt-1 font-medium"
                      >
                        <Globe className="w-3.5 h-3.5" />
                        <span>{lead.website}</span>
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2.5 text-center">
                    <div className="bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg">
                      <p className="text-[10px] uppercase font-semibold text-slate-500">Opportunity</p>
                      <p className="text-base font-bold text-brand-600">{lead.contact_opportunity_score ?? 50}/100</p>
                    </div>
                    <div className="bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg">
                      <p className="text-[10px] uppercase font-semibold text-slate-500">Lead Score</p>
                      <p className="text-base font-bold text-emerald-600">{lead.lead_score ?? 50}/100</p>
                    </div>
                    <div className="bg-slate-50 border border-slate-200 px-3 py-1.5 rounded-lg">
                      <p className="text-[10px] uppercase font-semibold text-slate-500">Category</p>
                      <p className="text-xs font-semibold text-slate-800 mt-0.5">{lead.business_category || "Other"}</p>
                    </div>

                    <button
                      type="button"
                      onClick={() => handleDeleteLead(lead.id)}
                      className="p-2 rounded-lg bg-white border border-slate-200 text-slate-400 hover:text-rose-600 hover:border-rose-300 transition-all ml-1 shadow-xs"
                      title="Delete lead"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>

                {/* Multi-Channel & Verification Badges */}
                <div className="flex flex-wrap items-center gap-2">
                  {getEmailBadge(lead)}

                  {lead.mx_record_exists && (
                    <span className="flex items-center gap-1 text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full font-mono">
                      <Server className="w-3 h-3 text-emerald-600" />
                      <span>
                        MX: {lead.verification_details?.mail_provider || (lead.verification_details?.mx_records?.[0] ? "DNS Active" : "Active")}
                      </span>
                    </span>
                  )}

                  {lead.contact_form && (
                    <span className="flex items-center gap-1 text-[11px] bg-blue-50 text-blue-700 border border-blue-200 px-2.5 py-0.5 rounded-full font-mono">
                      <MessageSquare className="w-3 h-3 text-blue-600" />
                      <span>Contact Form</span>
                    </span>
                  )}

                  {lead.whatsapp && (
                    <span className="flex items-center gap-1 text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2.5 py-0.5 rounded-full font-mono">
                      <span>WhatsApp</span>
                    </span>
                  )}

                  {lead.has_booking_system && (
                    <span className="flex items-center gap-1 text-[11px] bg-orange-50 text-orange-700 border border-orange-200 px-2.5 py-0.5 rounded-full font-mono">
                      <Calendar className="w-3 h-3 text-orange-600" />
                      <span>Booking System</span>
                    </span>
                  )}

                  {lead.captcha_detected && (
                    <span className="flex items-center gap-1 text-[11px] bg-amber-50 text-amber-700 border border-amber-200 px-2.5 py-0.5 rounded-full font-mono">
                      <ShieldAlert className="w-3 h-3 text-amber-600" />
                      <span>OSINT Fallback (Anti-Bot Shielded)</span>
                    </span>
                  )}

                  {(lead.company_linkedin || lead.linkedin) && (
                    <a
                      href={lead.company_linkedin || lead.linkedin || "#"}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center gap-1 text-[11px] bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 px-2.5 py-0.5 rounded-full font-mono transition-colors"
                    >
                      <Linkedin className="w-3 h-3 text-blue-600" />
                      <span>Company LinkedIn</span>
                      <ExternalLink className="w-2.5 h-2.5" />
                    </a>
                  )}

                  {primaryEmail && (
                    <button
                      type="button"
                      onClick={() => handleVerifyLead(lead.id)}
                      disabled={isVerifying}
                      className="ml-auto bg-slate-50 hover:bg-brand-50 border border-slate-200 hover:border-brand-200 text-slate-700 hover:text-brand-700 text-[11px] font-semibold px-2.5 py-1 rounded-lg flex items-center gap-1 transition-all shadow-xs"
                    >
                      {isVerifying ? (
                        <>
                          <Loader2 className="w-3 h-3 animate-spin text-brand-600" />
                          <span>Verifying MX/SMTP...</span>
                        </>
                      ) : (
                        <>
                          <RefreshCw className="w-3 h-3 text-brand-600" />
                          <span>Verify Live</span>
                        </>
                      )}
                    </button>
                  )}
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                  <div className="space-y-3 bg-slate-50/70 p-4 rounded-lg border border-slate-200/80">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-700 uppercase tracking-wider text-[10px]">
                        Contact Details
                      </span>
                      {lead.all_found_emails && lead.all_found_emails.length > 0 && (
                        <span className="text-[10px] bg-emerald-50 text-emerald-700 px-2 py-0.5 rounded-full font-semibold border border-emerald-200">
                          {lead.all_found_emails.length} Discovered
                        </span>
                      )}
                    </div>

                    {/* Primary Email */}
                    <div className="flex items-center justify-between group">
                      <div className="flex items-center space-x-2 text-slate-800 truncate mr-2">
                        <Mail className="w-4 h-4 text-emerald-600 flex-shrink-0" />
                        <span className="font-mono text-xs font-medium truncate">{primaryEmail || "No email discovered"}</span>
                      </div>
                      {primaryEmail && (
                        <button
                          type="button"
                          onClick={() => copyToClipboard(primaryEmail)}
                          className="p-1 rounded hover:bg-slate-200/70 text-slate-400 hover:text-slate-700 transition-colors flex-shrink-0"
                          title="Copy email"
                        >
                          {copiedEmail === primaryEmail ? (
                            <span className="text-[10px] text-emerald-600 font-semibold flex items-center gap-0.5">
                              <Check className="w-3 h-3" /> Copied
                            </span>
                          ) : (
                            <Copy className="w-3.5 h-3.5" />
                          )}
                        </button>
                      )}
                    </div>

                    {/* All Discovered Emails (if multiple exist) */}
                    {lead.all_found_emails && lead.all_found_emails.length > 1 && (
                      <div className="pt-2 border-t border-slate-200/90 space-y-1.5">
                        <span className="text-[10px] font-semibold text-slate-600 block uppercase tracking-wide">
                          Additional Discovered Emails:
                        </span>
                        <div className="space-y-1 max-h-28 overflow-y-auto pr-1">
                          {lead.all_found_emails.filter((e) => e !== primaryEmail).map((altEmail, aIdx) => (
                            <div key={aIdx} className="flex items-center justify-between bg-white px-2 py-1 rounded border border-slate-200/90 text-xs shadow-2xs">
                              <span className="font-mono text-[11px] text-slate-700 truncate mr-2">{altEmail}</span>
                              <div className="flex items-center gap-1.5 flex-shrink-0">
                                <span className="text-[9px] bg-blue-50 text-blue-700 px-1.5 py-0.2 rounded font-medium border border-blue-200">
                                  Alternative
                                </span>
                                <button
                                  type="button"
                                  onClick={() => copyToClipboard(altEmail)}
                                  className="p-0.5 text-slate-400 hover:text-slate-700 transition-colors"
                                  title="Copy alternative email"
                                >
                                  {copiedEmail === altEmail ? (
                                    <Check className="w-3 h-3 text-emerald-600" />
                                  ) : (
                                    <Copy className="w-3 h-3" />
                                  )}
                                </button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Pattern Permutations (if no verified emails) */}
                    {(!lead.all_found_emails || lead.all_found_emails.length === 0) && lead.generated_emails && lead.generated_emails.length > 0 && (
                      <div className="pt-2 border-t border-slate-200/90 space-y-1.5">
                        <span className="text-[10px] font-semibold text-amber-700 block uppercase tracking-wide">
                          Pattern Permutations ({lead.generated_emails.length}):
                        </span>
                        <div className="space-y-1 max-h-24 overflow-y-auto pr-1">
                          {lead.generated_emails.slice(0, 3).map((genE, gIdx) => (
                            <div key={gIdx} className="flex items-center justify-between bg-amber-50/50 px-2 py-1 rounded border border-amber-200/80 text-xs">
                              <span className="font-mono text-[11px] text-slate-700 truncate mr-2">{genE}</span>
                              <button
                                type="button"
                                onClick={() => copyToClipboard(genE)}
                                className="text-slate-400 hover:text-slate-700"
                                title="Copy pattern"
                              >
                                {copiedEmail === genE ? <Check className="w-3 h-3 text-emerald-600" /> : <Copy className="w-3 h-3" />}
                              </button>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    <div className="flex items-center space-x-2 text-slate-800">
                      <Phone className="w-4 h-4 text-cyan-600 flex-shrink-0" />
                      <span className="font-mono text-xs">{lead.phone || "No phone listed"}</span>
                    </div>

                    {lead.verification_details?.reason && (
                      <div className="pt-2 border-t border-slate-200 text-[11px] text-slate-500">
                        <span className="font-medium text-slate-600">Verification Diagnostic:</span>{" "}
                        <span className="text-slate-700 font-mono">{lead.verification_details.reason}</span>
                      </div>
                    )}
                  </div>

                  <div className="space-y-2.5 bg-slate-50/70 p-4 rounded-lg border border-slate-200/80">
                    <span className="font-semibold text-slate-700 uppercase tracking-wider text-[10px]">
                      Sales Hook & Pitch Angle
                    </span>

                    <p className="text-slate-700 text-xs italic">
                      &quot;{lead.outreach_angle || "Lead identified for web optimization and direct digital outreach."}&quot;
                    </p>

                    {lead.services_to_pitch && lead.services_to_pitch.length > 0 && (
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {lead.services_to_pitch.map((srv, sIdx) => (
                          <span
                            key={sIdx}
                            className="bg-brand-50 border border-brand-200 text-brand-700 text-[10px] font-semibold px-2 py-0.5 rounded font-mono"
                          >
                            {srv}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                </div>

                {/* SECTION: Discovered Decision Makers / Executives */}
                {lead.decision_makers && lead.decision_makers.length > 0 && (
                  <div className="pt-3 border-t border-slate-100 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-slate-800 flex items-center gap-1.5">
                        <Users className="w-4 h-4 text-brand-600" />
                        Discovered Decision Makers & Executives ({lead.decision_makers.length}):
                      </span>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                      {lead.decision_makers.map((person, pIdx) => (
                        <div
                          key={pIdx}
                          className="bg-white border border-slate-200 rounded-lg p-3 space-y-1.5 text-xs hover:border-brand-300 transition-colors shadow-xs"
                        >
                          <div className="flex items-center justify-between">
                            <span className="font-bold text-slate-900">{person.name}</span>
                            {person.linkedin_url && (
                              <a
                                href={person.linkedin_url}
                                target="_blank"
                                rel="noreferrer"
                                className="text-blue-600 hover:text-blue-700 p-1 bg-blue-50 rounded"
                                title="Open LinkedIn Profile"
                              >
                                <Linkedin className="w-3.5 h-3.5" />
                              </a>
                            )}
                          </div>

                          <div className="text-[11px] text-brand-700 font-medium">
                            {person.title || "Executive"}
                          </div>

                          {person.primary_email && (
                            <div className="flex items-center gap-1 text-[11px] text-emerald-700 font-mono pt-1">
                              <Mail className="w-3 h-3 shrink-0" />
                              <span className="truncate">{person.primary_email}</span>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* SECTION: Generated Corporate Email Permutations */}
                {lead.generated_emails && lead.generated_emails.length > 0 && (
                  <div className="pt-2 border-t border-slate-100">
                    <details className="group">
                      <summary className="text-[11px] text-slate-500 hover:text-slate-800 cursor-pointer select-none flex items-center gap-1 font-medium">
                        <span>Generated Email Permutations ({lead.generated_emails.length}) — Role Mailboxes & Decision Makers</span>
                        <ChevronDown className="w-3 h-3 group-open:rotate-180 transition-transform" />
                      </summary>
                      <div className="mt-2 p-3 bg-slate-50 rounded-lg border border-slate-200 grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2 font-mono text-[11px] text-slate-700">
                        {lead.generated_emails.map((genE, gIdx) => (
                          <div key={gIdx} className="truncate bg-white px-2 py-1 rounded border border-slate-200 flex items-center justify-between shadow-xs">
                            <span className="truncate">{genE}</span>
                          </div>
                        ))}
                      </div>
                    </details>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
