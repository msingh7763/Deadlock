"use client";

import Link from "next/link";
import { Activity, ShieldAlert, Cpu } from "lucide-react";

export function Navbar() {
  return (
    <header className="border-b border-[#1e1e2e] bg-[#12121a]/80 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 text-xl font-bold tracking-wider text-white">
          <ShieldAlert className="w-6 h-6 text-indigo-500" />
          <span>DEADLOCK</span>
        </Link>

        <nav className="flex items-center gap-6">
          <Link
            href="/workspace"
            className="flex items-center gap-2 text-sm text-gray-300 hover:text-white transition-colors"
          >
            <Activity className="w-4 h-4 text-indigo-400" />
            Dashboard
          </Link>
          <Link
            href="/evaluation"
            className="flex items-center gap-2 text-sm text-gray-300 hover:text-white transition-colors"
          >
            <Cpu className="w-4 h-4 text-emerald-400" />
            Eval Harness
          </Link>
          <Link
            href="/observability"
            className="flex items-center gap-2 text-sm text-gray-300 hover:text-white transition-colors"
          >
            Observability
          </Link>
        </nav>
      </div>
    </header>
  );
}
