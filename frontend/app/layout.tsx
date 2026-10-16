import "./globals.css";
import Sidebar from "@/components/Sidebar";

export const metadata = {
  title: "LeadHunter AI - Automated Lead Generation",
  description: "Production-ready open-source lead generation automation desktop/web app",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-900 flex min-h-screen selection:bg-brand-500 selection:text-white">
        <Sidebar />
        <main className="flex-1 overflow-y-auto p-8 bg-slate-50 min-h-screen">{children}</main>
      </body>
    </html>
  );
}
