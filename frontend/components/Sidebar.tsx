"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Search,
  ListTodo,
  Users,
  Globe,
  Download,
  Terminal,
  Settings,
  Sparkles,
  ShieldCheck,
  Zap,
} from "lucide-react";

const NAV_ITEMS = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Live Search", href: "/search", icon: Search },
  { name: "Scrape Jobs", href: "/jobs", icon: ListTodo },
  { name: "Leads Database", href: "/leads", icon: Users },
  { name: "Live Browser", href: "/browser", icon: Globe },
  { name: "Exports Engine", href: "/exports", icon: Download },
  { name: "System Logs", href: "/logs", icon: Terminal },
  { name: "Settings & Auth", href: "/settings", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-white border-r border-slate-200 flex flex-col h-screen sticky top-0 shadow-subtle select-none z-30">
      {/* Brand Header */}
      <div className="p-6 border-b border-slate-100 flex items-center space-x-3.5">
        <div className="w-10 h-10 bg-gradient-to-tr from-brand-700 to-brand-500 rounded-xl flex items-center justify-center text-white shadow-md shadow-brand-500/20">
          <Sparkles className="w-5 h-5" />
        </div>
        <div>
          <div className="flex items-center gap-1.5">
            <h1 className="font-bold text-base text-slate-900 tracking-tight">LeadHunter AI</h1>
            <span className="text-[10px] bg-brand-50 text-brand-700 font-bold px-1.5 py-0.5 rounded border border-brand-200">
              PRO
            </span>
          </div>
          <p className="text-[11px] text-slate-500 font-medium">B2B Harvester & Intelligence</p>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 p-3.5 space-y-1 overflow-y-auto">
        <div className="px-3 py-1.5 text-[11px] font-semibold tracking-wider text-slate-400 uppercase">
          Main Menu
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center space-x-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all ${
                isActive
                  ? "bg-brand-50 text-brand-700 font-semibold shadow-xs"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/70"
              }`}
            >
              <Icon
                className={`w-4 h-4 transition-colors ${
                  isActive ? "text-brand-600" : "text-slate-400"
                }`}
              />
              <span className="truncate">{item.name}</span>
            </Link>
          );
        })}
      </nav>

      {/* Footer Security & Engine Telemetry Status */}
      <div className="p-3.5 border-t border-slate-100 bg-slate-50/70 space-y-2">
        <div className="bg-white p-2.5 rounded-lg border border-slate-200/80 shadow-xs flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <ShieldCheck className="w-4 h-4 text-emerald-600 flex-shrink-0" />
            <div className="text-left">
              <p className="text-xs font-semibold text-slate-800 leading-tight">API Key Guard</p>
              <p className="text-[10px] text-slate-500">Rate Limit: 120 req/m</p>
            </div>
          </div>
          <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
        </div>

        <div className="flex items-center justify-between px-1 text-[11px] text-slate-500">
          <span className="flex items-center gap-1">
            <Zap className="w-3 h-3 text-amber-500" />
            Stealth Engine
          </span>
          <span className="font-mono text-[10px] text-slate-600 bg-slate-200/60 px-1.5 py-0.5 rounded">
            v1.0.0
          </span>
        </div>
      </div>
    </aside>
  );
}
