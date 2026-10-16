"use client";

import { Download, FileText, Share2, Database, ShieldCheck, CheckCircle2 } from "lucide-react";

export default function ExportsPage() {
  return (
    <div className="space-y-8 max-w-6xl mx-auto pb-12">
      <div>
        <h2 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5 tracking-tight">
          <div className="p-2 bg-brand-50 text-brand-600 rounded-lg">
            <Download className="w-5 h-5" />
          </div>
          Lead Exports Manager
        </h2>
        <p className="text-slate-500 text-sm mt-0.5">
          Export validated leads into standard formats or direct cold outreach platform schemas.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Outreach Platform Export */}
        <div className="bg-white border-2 border-brand-500/30 hover:border-brand-500 rounded-xl p-6 space-y-5 relative flex flex-col justify-between shadow-xs hover:shadow-card transition-all group">
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="p-2.5 bg-brand-50 text-brand-600 rounded-lg group-hover:scale-105 transition-transform">
                <Share2 className="w-5 h-5" />
              </span>
              <span className="text-[11px] bg-emerald-50 text-emerald-700 font-bold px-2.5 py-0.5 rounded-full border border-emerald-200">
                Recommended
              </span>
            </div>
            <h3 className="text-lg font-bold text-slate-900">Outreach Platform CSV</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Formatted specifically for instant import into <strong>Instantly.ai</strong>, <strong>Smartlead</strong>, or <strong>Outreach.io</strong> with pre-mapped columns.
            </p>
          </div>
          <a
            href="http://localhost:8000/api/v1/exports/outreach"
            download
            className="w-full text-center bg-brand-600 hover:bg-brand-700 text-white font-semibold py-2.5 rounded-lg text-xs transition-all shadow-xs block"
          >
            Download Outreach CSV
          </a>
        </div>

        {/* Standard CSV */}
        <div className="bg-white border border-slate-200/90 hover:border-slate-300 rounded-xl p-6 space-y-5 flex flex-col justify-between shadow-xs hover:shadow-card transition-all group">
          <div className="space-y-3">
            <div className="p-2.5 bg-emerald-50 text-emerald-600 rounded-lg w-fit group-hover:scale-105 transition-transform">
              <FileText className="w-5 h-5" />
            </div>
            <h3 className="text-lg font-bold text-slate-900">Standard CSV</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Full structured table containing all LeadHunter AI attributes for Excel, Google Sheets, or custom CRM imports.
            </p>
          </div>
          <a
            href="http://localhost:8000/api/v1/exports/csv"
            download
            className="w-full text-center bg-white hover:bg-slate-50 text-slate-800 font-semibold py-2.5 rounded-lg text-xs transition-all border border-slate-200 shadow-xs block"
          >
            Download Standard CSV
          </a>
        </div>

        {/* JSON Export */}
        <div className="bg-white border border-slate-200/90 hover:border-slate-300 rounded-xl p-6 space-y-5 flex flex-col justify-between shadow-xs hover:shadow-card transition-all group">
          <div className="space-y-3">
            <div className="p-2.5 bg-cyan-50 text-cyan-600 rounded-lg w-fit group-hover:scale-105 transition-transform">
              <Database className="w-5 h-5" />
            </div>
            <h3 className="text-lg font-bold text-slate-900">Raw JSON Payload</h3>
            <p className="text-xs text-slate-500 leading-relaxed">
              Complete raw JSON array of leads including nested decision makers, social handles, and verification diagnostics.
            </p>
          </div>
          <a
            href="http://localhost:8000/api/v1/exports/json"
            download
            className="w-full text-center bg-white hover:bg-slate-50 text-slate-800 font-semibold py-2.5 rounded-lg text-xs transition-all border border-slate-200 shadow-xs block"
          >
            Download Raw JSON
          </a>
        </div>
      </div>
    </div>
  );
}
