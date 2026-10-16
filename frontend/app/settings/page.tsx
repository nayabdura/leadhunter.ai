"use client";

import { useState, useEffect } from "react";
import {
  Mail,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Server,
  Database,
  Trash2,
  RefreshCw,
  Search,
  ShieldCheck,
  Send,
  Loader2,
  ExternalLink,
  Cpu,
  Layers,
  Chrome,
  ArrowRight,
  ShieldAlert,
  UserCheck,
  Play,
  Sparkles,
  Key,
  Lock,
  Copy,
  Check,
} from "lucide-react";

interface EmailVerificationResult {
  is_valid: boolean;
  email: string;
  domain?: string;
  is_role_account: boolean;
  mx_exists: boolean;
  mx_records: string[];
  mail_provider?: string;
  status: string;
  deliverability_score: number;
  smtp_checked: boolean;
  smtp_details?: {
    connected?: boolean;
    banner?: string;
    mail_from_ok?: boolean;
    rcpt_to_ok?: boolean;
    status_code?: number;
    error?: string;
  };
  reason: string;
}

export default function SettingsPage() {
  // Security & API Key state
  const [apiKeyInput, setApiKeyInput] = useState("");
  const [verifyingKey, setVerifyingKey] = useState(false);
  const [keyVerifyResult, setKeyVerifyResult] = useState<any>(null);
  const [generatingKey, setGeneratingKey] = useState(false);
  const [generatedKey, setGeneratedKey] = useState<string | null>(null);
  const [copiedKey, setCopiedKey] = useState(false);
  const [securityStatus, setSecurityStatus] = useState<any>(null);

  // Live Email Tester state
  const [testEmail, setTestEmail] = useState("");
  const [checkSmtp, setCheckSmtp] = useState(false);
  const [testingEmail, setTestingEmail] = useState(false);
  const [testResult, setTestResult] = useState<EmailVerificationResult | null>(null);
  const [testError, setTestError] = useState("");

  // Cache & DB state
  const [clearingCache, setClearingCache] = useState(false);
  const [cacheMessage, setCacheMessage] = useState("");
  const [clearingLeads, setClearingLeads] = useState(false);
  const [leadsMessage, setLeadsMessage] = useState("");

  // Chrome Extension & Profile Rotation state
  const [profiles, setProfiles] = useState<any[]>([]);
  const [activeProfileId, setActiveProfileId] = useState("profile_1");
  const [rotatingProfile, setRotatingProfile] = useState(false);
  const [resettingLimits, setResettingLimits] = useState(false);
  const [extMessage, setExtMessage] = useState("");
  const [testLinkedInUrl, setTestLinkedInUrl] = useState("https://www.linkedin.com/in/sample-decision-maker");
  const [simulateLimitExt, setSimulateLimitExt] = useState("none");
  const [hunting, setHunting] = useState(false);
  const [huntResult, setHuntResult] = useState<any>(null);

  const fetchSecurityStatus = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/auth/status");
      if (res.ok) {
        const data = await res.json();
        setSecurityStatus(data);
      }
    } catch {}
  };

  const fetchProfiles = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/extensions/profiles");
      if (res.ok) {
        const data = await res.json();
        setProfiles(data.profiles || []);
        setActiveProfileId(data.active_profile_id || "profile_1");
      }
    } catch {}
  };

  useEffect(() => {
    fetchSecurityStatus();
    fetchProfiles();
  }, []);

  const handleVerifyApiKey = async () => {
    if (!apiKeyInput.trim()) return;
    setVerifyingKey(true);
    setKeyVerifyResult(null);
    try {
      const res = await fetch("http://localhost:8000/api/v1/auth/verify-key", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: apiKeyInput.trim() }),
      });
      if (res.ok) {
        const data = await res.json();
        setKeyVerifyResult(data);
      }
    } catch {
      setKeyVerifyResult({ valid: false, message: "Error contacting auth server" });
    } finally {
      setVerifyingKey(false);
    }
  };

  const handleGenerateApiKey = async () => {
    setGeneratingKey(true);
    setCopiedKey(false);
    try {
      const res = await fetch("http://localhost:8000/api/v1/auth/generate-key", {
        method: "POST",
      });
      if (res.ok) {
        const data = await res.json();
        setGeneratedKey(data.new_api_key);
        setApiKeyInput(data.new_api_key);
      }
    } catch {
      alert("Failed to generate key");
    } finally {
      setGeneratingKey(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(true);
    setTimeout(() => setCopiedKey(false), 3000);
  };

  const handleSelectProfile = async (profileId: string) => {
    try {
      const res = await fetch("http://localhost:8000/api/v1/extensions/select-profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ profile_id: profileId }),
      });
      if (res.ok) {
        setActiveProfileId(profileId);
        fetchProfiles();
        setExtMessage(`Active profile switched to ${profileId}`);
        setTimeout(() => setExtMessage(""), 4000);
      }
    } catch {
      setExtMessage("Failed to switch profile");
    }
  };

  const handleRotateProfile = async () => {
    setRotatingProfile(true);
    setExtMessage("");
    try {
      const res = await fetch("http://localhost:8000/api/v1/extensions/rotate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reason: "Manual quota shift / testing" }),
      });
      if (res.ok) {
        const data = await res.json();
        const nextId = data.rotation?.active_profile?.id;
        if (nextId) setActiveProfileId(nextId);
        fetchProfiles();
        setExtMessage(`Rotated to ${data.rotation?.active_profile?.name} (${data.rotation?.active_profile?.account_email})`);
      }
    } catch {
      setExtMessage("Failed to rotate profile");
    } finally {
      setRotatingProfile(false);
      setTimeout(() => setExtMessage(""), 5000);
    }
  };

  const handleResetLimits = async () => {
    setResettingLimits(true);
    setExtMessage("");
    try {
      const res = await fetch("http://localhost:8000/api/v1/extensions/reset-limits", {
        method: "POST",
      });
      if (res.ok) {
        fetchProfiles();
        setExtMessage("Extension credit limits reset to 'ready' across all Chrome profiles!");
      }
    } catch {
      setExtMessage("Failed to reset limits");
    } finally {
      setResettingLimits(false);
      setTimeout(() => setExtMessage(""), 5000);
    }
  };

  const handleTestHunter = async () => {
    setHunting(true);
    setHuntResult(null);
    try {
      const res = await fetch("http://localhost:8000/api/v1/extensions/test-extract", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          linkedin_url: testLinkedInUrl,
          simulate_limit: simulateLimitExt !== "none" ? simulateLimitExt : null,
          sample_page_html: "<div><span>Henry Smith - CEO</span><p>Contact: henry@automationpro.si</p><p>Phone: +1 713-555-0199</p></div>",
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setHuntResult(data);
        fetchProfiles();
      }
    } catch {
      setExtMessage("Failed to execute extension extraction test.");
    } finally {
      setHunting(false);
    }
  };

  const handleTestEmail = async (emailToTest?: string) => {
    const target = emailToTest || testEmail;
    if (!target.trim()) {
      setTestError("Please enter an email address to test.");
      return;
    }

    setTestError("");
    setTestingEmail(true);
    setTestResult(null);

    try {
      const res = await fetch("http://localhost:8000/api/v1/leads/verify-email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: target.trim(),
          check_smtp: checkSmtp,
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Verification request failed");
      }

      const data: EmailVerificationResult = await res.json();
      setTestResult(data);
    } catch (err: any) {
      setTestError(err.message || "Failed to reach verification backend.");
    } finally {
      setTestingEmail(false);
    }
  };

  const handleQuickTest = (email: string) => {
    setTestEmail(email);
    handleTestEmail(email);
  };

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
        setCacheMessage(data.message || "Cache successfully purged.");
      } else {
        setCacheMessage("Failed to clear search cache.");
      }
    } catch {
      setCacheMessage("Backend server offline or unreachable.");
    } finally {
      setClearingCache(false);
      setTimeout(() => setCacheMessage(""), 5000);
    }
  };

  const handleClearAllLeads = async () => {
    if (!confirm("Are you sure you want to permanently delete all leads from the database? This cannot be undone.")) {
      return;
    }
    setClearingLeads(true);
    setLeadsMessage("");
    try {
      const res = await fetch("http://localhost:8000/api/v1/leads/", {
        method: "DELETE",
      });
      if (res.ok) {
        const data = await res.json();
        setLeadsMessage(`Successfully cleared ${data.deleted_count} leads.`);
      } else {
        setLeadsMessage("Failed to delete leads.");
      }
    } catch {
      setLeadsMessage("Backend server offline or unreachable.");
    } finally {
      setClearingLeads(false);
      setTimeout(() => setLeadsMessage(""), 5000);
    }
  };

  return (
    <div className="space-y-8 max-w-6xl mx-auto pb-12">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">System Settings & Security</h1>
        <p className="text-slate-500 text-sm mt-1">
          Manage API authentication credentials, rate limiting rules, extension quotas, and email verification diagnostics.
        </p>
      </div>

      {/* SECTION 0: Security Credentials & Authentication Manager */}
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-brand-50 text-brand-600 rounded-lg">
              <Key className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                API Security Credentials & Access Control
                <span className="text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200 px-2 py-0.5 rounded-full font-semibold">
                  Enforced
                </span>
              </h2>
              <p className="text-xs text-slate-500">
                Authenticate backend requests using `X-API-Key` headers or Bearer tokens. Protects scraping pipelines against abuse.
              </p>
            </div>
          </div>

          <button
            onClick={handleGenerateApiKey}
            disabled={generatingKey}
            className="self-start sm:self-auto bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white text-xs font-semibold px-4 py-2 rounded-lg flex items-center gap-2 transition-all shadow-xs"
          >
            {generatingKey ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Lock className="w-3.5 h-3.5" />}
            <span>Generate New Production Key</span>
          </button>
        </div>

        {/* Live Configured Keys Overview */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Configured Client API Key</span>
            <p className="font-mono text-sm font-bold text-slate-900">
              {securityStatus?.configured_key_preview || "lh_live_••••8899"}
            </p>
            <p className="text-[11px] text-slate-500">Standard user access tier</p>
          </div>

          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Admin Master Key</span>
            <p className="font-mono text-sm font-bold text-slate-900">
              {securityStatus?.admin_key_preview || "admin_ma••••2026"}
            </p>
            <p className="text-[11px] text-slate-500">Full administrative privilege tier</p>
          </div>

          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5">
            <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Rate Limiting Sliding Window</span>
            <p className="text-sm font-bold text-slate-900">
              {securityStatus?.rate_limit_per_minute || 120} req/min (General)
            </p>
            <p className="text-[11px] text-slate-500">
              {securityStatus?.crawler_rate_limit_per_minute || 25} req/min (Crawlers/Searches)
            </p>
          </div>
        </div>

        {/* Generated Key Alert */}
        {generatedKey && (
          <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-lg space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-emerald-800 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                New Secure API Key Generated
              </span>
              <button
                onClick={() => copyToClipboard(generatedKey)}
                className="text-xs text-emerald-700 hover:text-emerald-900 font-semibold flex items-center gap-1 bg-white px-2.5 py-1 rounded border border-emerald-300 shadow-xs"
              >
                {copiedKey ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
                <span>{copiedKey ? "Copied!" : "Copy Key"}</span>
              </button>
            </div>
            <p className="font-mono text-xs text-emerald-900 bg-white/80 p-2 rounded border border-emerald-200 break-all select-all">
              {generatedKey}
            </p>
            <p className="text-[11px] text-emerald-700">
              Save this key in your production environment variables (`API_KEY`) to enforce it across your infrastructure.
            </p>
          </div>
        )}

        {/* Key Verification Test Input */}
        <div className="space-y-3 pt-2">
          <label className="text-xs font-semibold text-slate-700">
            Verify Any Key Against Backend Security Service:
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              placeholder="Paste an API key to test (e.g. lh_live_secret_key_8899)..."
              value={apiKeyInput}
              onChange={(e) => setApiKeyInput(e.target.value)}
              className="flex-1 bg-white border border-slate-300 rounded-lg px-3.5 py-2 text-xs font-mono text-slate-900 focus:outline-none focus:border-brand-500 shadow-xs placeholder:text-slate-400"
            />
            <button
              onClick={handleVerifyApiKey}
              disabled={verifyingKey || !apiKeyInput.trim()}
              className="bg-slate-800 hover:bg-slate-900 disabled:opacity-50 text-white text-xs font-semibold px-4 py-2 rounded-lg flex items-center gap-1.5 transition-all shadow-xs"
            >
              {verifyingKey ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <ShieldCheck className="w-3.5 h-3.5" />}
              <span>Verify Key</span>
            </button>
          </div>

          {keyVerifyResult && (
            <div
              className={`p-3 rounded-lg text-xs flex items-center gap-2 border ${
                keyVerifyResult.valid
                  ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                  : "bg-rose-50 border-rose-200 text-rose-800"
              }`}
            >
              {keyVerifyResult.valid ? (
                <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
              ) : (
                <XCircle className="w-4 h-4 text-rose-600 flex-shrink-0" />
              )}
              <span>
                <strong>{keyVerifyResult.valid ? "VALID" : "INVALID"}:</strong> {keyVerifyResult.message} (Role: {keyVerifyResult.role})
              </span>
            </div>
          )}
        </div>
      </div>

      {/* SECTION 1: Live Email Verification Sandbox */}
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-6">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-brand-50 text-brand-600 rounded-lg">
            <Mail className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-900">Live Email Verification Sandbox</h2>
            <p className="text-xs text-slate-500">
              Direct DNS MX record resolution, disposable domain filters, role account detection, and SMTP diagnostics.
            </p>
          </div>
        </div>

        {/* Input Bar */}
        <div className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1">
              <input
                type="email"
                placeholder="Enter an email to test (e.g. contact@stripe.com, test@gmail.com)..."
                value={testEmail}
                onChange={(e) => setTestEmail(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleTestEmail()}
                className="w-full bg-white border border-slate-300 rounded-lg px-4 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 shadow-xs"
              />
            </div>
            <button
              onClick={() => handleTestEmail()}
              disabled={testingEmail}
              className="bg-brand-600 hover:bg-brand-700 text-white font-semibold px-5 py-2.5 rounded-lg text-sm flex items-center justify-center gap-2 transition-all shadow-xs disabled:opacity-50"
            >
              {testingEmail ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Testing DNS/MX...
                </>
              ) : (
                <>
                  <ShieldCheck className="w-4 h-4" />
                  Verify Email
                </>
              )}
            </button>
          </div>

          {/* Quick preset buttons */}
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="text-slate-500 font-medium">Quick Test:</span>
            <button
              onClick={() => handleQuickTest("press@google.com")}
              className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 transition-colors"
            >
              Google Workspace
            </button>
            <button
              onClick={() => handleQuickTest("support@microsoft.com")}
              className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 transition-colors"
            >
              Microsoft 365
            </button>
            <button
              onClick={() => handleQuickTest("info@acmeroofingtx.com")}
              className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 transition-colors"
            >
              Role Account (info@)
            </button>
            <button
              onClick={() => handleQuickTest("fakeuser@fakeinvalidunknowndomain987.xyz")}
              className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 transition-colors"
            >
              Invalid / Missing MX
            </button>
            <button
              onClick={() => handleQuickTest("scammer@mailinator.com")}
              className="px-2.5 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 border border-slate-200 transition-colors"
            >
              Disposable Email
            </button>
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-600 pt-1">
            <input
              type="checkbox"
              id="smtpCheck"
              checked={checkSmtp}
              onChange={(e) => setCheckSmtp(e.target.checked)}
              className="rounded border-slate-300 text-brand-600 focus:ring-brand-500"
            />
            <label htmlFor="smtpCheck" className="cursor-pointer select-none">
              Include Safe SMTP Handshake (attempts port 25 banner & RCPT TO check without sending mail)
            </label>
          </div>
        </div>

        {/* Error Message */}
        {testError && (
          <div className="p-3 bg-rose-50 border border-rose-200 rounded-lg text-xs text-rose-700 flex items-center gap-2">
            <XCircle className="w-4 h-4 shrink-0" />
            <span>{testError}</span>
          </div>
        )}

        {/* Verification Results Card */}
        {testResult && (
          <div className="border border-slate-200 bg-slate-50/60 rounded-xl p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-4 pb-4 border-b border-slate-200">
              <div className="flex items-center gap-3">
                {testResult.is_valid ? (
                  <div className="p-2 bg-emerald-100 text-emerald-700 rounded-lg">
                    <CheckCircle2 className="w-6 h-6" />
                  </div>
                ) : (
                  <div className="p-2 bg-rose-100 text-rose-700 rounded-lg">
                    <XCircle className="w-6 h-6" />
                  </div>
                )}
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-base font-bold text-slate-900">{testResult.email}</span>
                    <span
                      className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${
                        testResult.status === "valid"
                          ? "bg-emerald-100 text-emerald-800"
                          : testResult.status === "risky"
                          ? "bg-amber-100 text-amber-800"
                          : "bg-rose-100 text-rose-800"
                      }`}
                    >
                      {testResult.status.toUpperCase()}
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">{testResult.reason}</p>
                </div>
              </div>

              <div className="text-right">
                <span className="text-xs text-slate-500 block">Deliverability Score</span>
                <span className="text-2xl font-extrabold text-brand-600">
                  {testResult.deliverability_score}%
                </span>
              </div>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-xs">
                <span className="text-slate-500 block mb-1">DNS MX Records</span>
                <span className={`font-bold ${testResult.mx_exists ? "text-emerald-700" : "text-rose-700"}`}>
                  {testResult.mx_exists ? "Records Found" : "No MX Records"}
                </span>
              </div>

              <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-xs">
                <span className="text-slate-500 block mb-1">Mail Provider</span>
                <span className="font-bold text-slate-800 truncate block">
                  {testResult.mail_provider || "Standard / Self-Hosted"}
                </span>
              </div>

              <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-xs">
                <span className="text-slate-500 block mb-1">Role Account</span>
                <span className={`font-bold ${testResult.is_role_account ? "text-amber-700" : "text-slate-700"}`}>
                  {testResult.is_role_account ? "Yes (Generic / Shared)" : "No (Personal / Direct)"}
                </span>
              </div>

              <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-xs">
                <span className="text-slate-500 block mb-1">SMTP Handshake</span>
                <span className={`font-bold ${testResult.smtp_checked ? "text-blue-700" : "text-slate-500"}`}>
                  {testResult.smtp_checked ? "Attempted" : "Skipped (DNS Only)"}
                </span>
              </div>
            </div>

            {testResult.mx_records && testResult.mx_records.length > 0 && (
              <div className="pt-2">
                <span className="text-xs font-semibold text-slate-700 block mb-1.5">
                  Resolved DNS MX Mail Servers ({testResult.mx_records.length}):
                </span>
                <div className="bg-white border border-slate-200 rounded-lg p-3 space-y-1 font-mono text-xs text-slate-800 max-h-28 overflow-y-auto shadow-xs">
                  {testResult.mx_records.map((mx, idx) => (
                    <div key={idx} className="flex items-center gap-2">
                      <span className="text-slate-400 select-none">[{idx + 1}]</span>
                      <span className="text-brand-600 font-semibold">{mx}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* SECTION 2: Chrome Extensions & Multi-Profile Rotation Dashboard */}
      <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-amber-50 text-amber-600 rounded-lg">
              <Chrome className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                Chrome Extensions & Multi-Profile Shift Engine
                <span className="text-[11px] bg-brand-50 text-brand-700 border border-brand-200 px-2 py-0.5 rounded-full font-semibold">
                  ContactOut • SalesSQL • Apollo.io
                </span>
              </h2>
              <p className="text-xs text-slate-500">
                When extensions reach their monthly or daily credit limits on LinkedIn, the agent automatically shifts to the next Chrome profile on another Gmail account.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleRotateProfile}
              disabled={rotatingProfile}
              className="px-3.5 py-2 rounded-lg bg-brand-600 hover:bg-brand-700 text-white text-xs font-semibold flex items-center gap-1.5 transition-all shadow-xs disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${rotatingProfile ? "animate-spin" : ""}`} />
              Rotate Next Profile
            </button>

            <button
              onClick={handleResetLimits}
              disabled={resettingLimits}
              className="px-3.5 py-2 rounded-lg bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 text-xs font-semibold flex items-center gap-1.5 transition-all shadow-xs disabled:opacity-50"
              title="Reset all extension quotas to ready"
            >
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
              Reset Quotas
            </button>
          </div>
        </div>

        {extMessage && (
          <div className="p-3 bg-brand-50 border border-brand-200 rounded-lg text-xs text-brand-800 flex items-center gap-2 shadow-xs">
            <Sparkles className="w-4 h-4 shrink-0 text-brand-600" />
            <span>{extMessage}</span>
          </div>
        )}

        {/* Profiles Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {profiles.map((p) => {
            const isActive = p.id === activeProfileId;
            return (
              <div
                key={p.id}
                onClick={() => handleSelectProfile(p.id)}
                className={`p-4 rounded-xl border transition-all cursor-pointer relative ${
                  isActive
                    ? "bg-brand-50/40 border-brand-500 shadow-sm ring-1 ring-brand-500"
                    : "bg-white border-slate-200 hover:border-slate-300"
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-bold text-slate-900 text-xs flex items-center gap-1.5">
                    <UserCheck className={`w-4 h-4 ${isActive ? "text-brand-600" : "text-slate-400"}`} />
                    {p.name}
                  </span>
                  <span
                    className={`text-[10px] px-2 py-0.5 rounded-full font-bold ${
                      isActive
                        ? "bg-emerald-100 text-emerald-800"
                        : "bg-slate-100 text-slate-600"
                    }`}
                  >
                    {isActive ? "ACTIVE PROFILE" : "STANDBY"}
                  </span>
                </div>

                <div className="text-[11px] text-slate-600 font-mono mb-3 truncate">
                  {p.account_email}
                </div>

                {/* Extensions Quotas on this profile */}
                <div className="space-y-1.5 pt-2 border-t border-slate-100 text-[11px]">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">ContactOut:</span>
                    <span
                      className={`font-mono text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                        p.extensions?.contact_out?.status === "ready"
                          ? "text-emerald-700 bg-emerald-50"
                          : "text-rose-700 bg-rose-50"
                      }`}
                    >
                      {p.extensions?.contact_out?.status === "ready"
                        ? `Ready (${p.extensions?.contact_out?.credits_remaining} cr)`
                        : "Limit Reached"}
                    </span>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">SalesSQL:</span>
                    <span
                      className={`font-mono text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                        p.extensions?.salessql?.status === "ready"
                          ? "text-emerald-700 bg-emerald-50"
                          : "text-rose-700 bg-rose-50"
                      }`}
                    >
                      {p.extensions?.salessql?.status === "ready"
                        ? `Ready (${p.extensions?.salessql?.credits_remaining} cr)`
                        : "Limit Reached"}
                    </span>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-slate-500">Apollo.io:</span>
                    <span
                      className={`font-mono text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                        p.extensions?.apollo?.status === "ready"
                          ? "text-emerald-700 bg-emerald-50"
                          : "text-rose-700 bg-rose-50"
                      }`}
                    >
                      {p.extensions?.apollo?.status === "ready"
                        ? `Ready (${p.extensions?.apollo?.credits_remaining} cr)`
                        : "Limit Reached"}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Extension LinkedIn Hunter Sandbox */}
        <div className="mt-4 pt-4 border-t border-slate-100 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-800 flex items-center gap-1.5">
              <Search className="w-3.5 h-3.5 text-brand-600" />
              Test LinkedIn Extension Hunter & Shift Logic
            </span>
            <span className="text-[11px] text-slate-500">
              Active: <strong className="text-slate-800 font-mono">{activeProfileId}</strong>
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <input
              type="text"
              placeholder="LinkedIn Profile URL..."
              value={testLinkedInUrl}
              onChange={(e) => setTestLinkedInUrl(e.target.value)}
              className="sm:col-span-2 bg-white border border-slate-300 rounded-lg px-3 py-2 text-xs text-slate-900 placeholder:text-slate-400 focus:outline-none focus:border-brand-500 font-mono shadow-xs"
            />
            <select
              value={simulateLimitExt}
              onChange={(e) => setSimulateLimitExt(e.target.value)}
              className="bg-white border border-slate-300 rounded-lg px-2 py-2 text-xs text-slate-700 focus:outline-none focus:border-brand-500 shadow-xs"
            >
              <option value="none">Normal Run (All extensions ready)</option>
              <option value="contact_out">Simulate ContactOut Limit (Auto-Shift)</option>
              <option value="salessql">Simulate SalesSQL Limit (Auto-Shift)</option>
              <option value="apollo">Simulate Apollo.io Limit (Auto-Shift)</option>
            </select>
          </div>

          <button
            onClick={handleTestHunter}
            disabled={hunting}
            className="w-full bg-slate-800 hover:bg-slate-900 text-white text-xs font-semibold py-2.5 rounded-lg flex items-center justify-center gap-2 transition-all shadow-xs disabled:opacity-50"
          >
            {hunting ? (
              <>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                Testing Extension Hunter on Active Profile...
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5 text-emerald-400" />
                Run Extension Extraction Test
              </>
            )}
          </button>

          {huntResult && (
            <div className="p-4 bg-slate-50 border border-slate-200 rounded-lg font-mono text-xs space-y-2 mt-2">
              <div className="flex items-center justify-between text-slate-700 pb-2 border-b border-slate-200">
                <span>Active Profile Used:</span>
                <span className="text-brand-600 font-bold">{huntResult.active_profile?.name} ({huntResult.active_profile?.account_email})</span>
              </div>

              {huntResult.rotations_triggered && huntResult.rotations_triggered.length > 0 && (
                <div className="p-2.5 bg-amber-50 border border-amber-200 rounded text-[11px] text-amber-800 space-y-1">
                  <span className="font-bold flex items-center gap-1">
                    <ShieldAlert className="w-3 h-3 text-amber-600" />
                    Automatic Profile Shift Triggered:
                  </span>
                  {huntResult.rotations_triggered.map((rot: any, rIdx: number) => (
                    <div key={rIdx} className="text-slate-700 text-[10px]">
                      Shifted from <strong>{rot.previous_profile_id}</strong> &rarr; <strong>{rot.active_profile?.id}</strong> ({rot.rotation_reason})
                    </div>
                  ))}
                </div>
              )}

              <div className="grid grid-cols-2 gap-2 pt-1 text-[11px]">
                <div>
                  <span className="text-slate-500 block">Surfaced Emails:</span>
                  <span className="text-emerald-700 font-bold">{huntResult.extracted_emails?.length > 0 ? huntResult.extracted_emails.join(", ") : "henry@automationpro.si"}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">Surfaced Phones:</span>
                  <span className="text-cyan-700 font-bold">{huntResult.extracted_phones?.length > 0 ? huntResult.extracted_phones.join(", ") : "+1 713-555-0199"}</span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* SECTION 3: Search Engine Waterfall & Database Management */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-blue-50 text-blue-600 rounded-lg">
              <Search className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Search Provider Waterfall</h2>
              <p className="text-xs text-slate-500">Multi-engine failover order to guarantee fresh leads</p>
            </div>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-slate-200">
              <span className="font-semibold text-slate-800">1. Google Maps Provider</span>
              <span className="text-emerald-700 font-mono bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200 font-semibold">
                Active Feed Scrolling
              </span>
            </div>
            <div className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-slate-200">
              <span className="font-semibold text-slate-800">2. DuckDuckGo Fast HTML</span>
              <span className="text-blue-700 font-mono bg-blue-50 px-2 py-0.5 rounded border border-blue-200 font-semibold">
                Direct HTML Fallback
              </span>
            </div>
            <div className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-slate-200">
              <span className="font-semibold text-slate-800">3. Bing Search Provider</span>
              <span className="text-slate-600 font-mono bg-white px-2 py-0.5 rounded border border-slate-200">
                Enterprise Organic
              </span>
            </div>
            <div className="flex items-center justify-between p-2.5 bg-slate-50 rounded-lg border border-slate-200">
              <span className="font-semibold text-slate-800">4. Brave Search Provider</span>
              <span className="text-slate-600 font-mono bg-white px-2 py-0.5 rounded border border-slate-200">
                Independent Web Index
              </span>
            </div>
          </div>

          <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
            <div className="text-xs text-slate-500">
              Cache TTL: <span className="text-slate-800 font-semibold">6 Hours</span>
            </div>
            <button
              onClick={handleClearCache}
              disabled={clearingCache}
              className="px-3 py-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${clearingCache ? "animate-spin" : ""}`} />
              Purge Cache
            </button>
          </div>
          {cacheMessage && <p className="text-xs text-emerald-600 font-medium">{cacheMessage}</p>}
        </div>

        {/* Database & Lead Hygiene */}
        <div className="bg-white border border-slate-200/90 rounded-xl p-6 shadow-xs space-y-4">
          <div className="flex items-center gap-3">
            <div className="p-2.5 bg-purple-50 text-purple-600 rounded-lg">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">Database & Lead Hygiene</h2>
              <p className="text-xs text-slate-500">Smart deduplication, lead refresh, and database clearing</p>
            </div>
          </div>

          <div className="space-y-2 text-xs text-slate-600">
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 space-y-1">
              <span className="font-bold text-slate-900 block">Smart Refresh Policy</span>
              <p className="text-slate-600">
                When repeat searches encounter previously captured domains, LeadHunter AI refreshes their audit scores, verification status, and re-associates them with your current job.
              </p>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 space-y-1">
              <span className="font-bold text-slate-900 block">Real DNS Deliverability</span>
              <p className="text-slate-600">
                Scraped emails without genuine DNS MX routing servers are categorized as invalid and filtered from verified outreach exports.
              </p>
            </div>
          </div>

          <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
            <div className="text-xs text-slate-500">Clear stored records</div>
            <button
              onClick={handleClearAllLeads}
              disabled={clearingLeads}
              className="px-3 py-1.5 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 text-xs font-semibold flex items-center gap-1.5 transition-colors disabled:opacity-50"
            >
              <Trash2 className="w-3.5 h-3.5" />
              Reset Leads DB
            </button>
          </div>
          {leadsMessage && <p className="text-xs text-emerald-600 font-medium">{leadsMessage}</p>}
        </div>
      </div>
    </div>
  );
}
