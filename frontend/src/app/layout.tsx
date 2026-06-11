import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AI Enterprise OS",
  description: "Workforce console for AI employees",
};

const NAV_ZONES = [
  { label: "Missions", active: true },
  { label: "AI Employees", active: false },
  { label: "Workflows", active: false },
  { label: "Knowledge", active: false },
  { label: "Observability", active: false },
  { label: "Quality", active: false },
  { label: "Cost Center", active: false },
  { label: "Admin", active: false },
];

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <div className="flex min-h-screen">
          <aside className="w-56 border-r border-slate-800 p-4">
            <div className="mb-6 text-sm font-semibold tracking-wide text-slate-200">
              AI ENTERPRISE OS
            </div>
            <nav className="space-y-1 text-sm">
              {NAV_ZONES.map((z) => (
                <div
                  key={z.label}
                  className={
                    z.active
                      ? "rounded px-2 py-1 text-slate-100 bg-slate-800"
                      : "rounded px-2 py-1 text-slate-500"
                  }
                >
                  {z.label}
                </div>
              ))}
            </nav>
          </aside>
          <main className="flex-1 p-8">{children}</main>
        </div>
      </body>
    </html>
  );
}
