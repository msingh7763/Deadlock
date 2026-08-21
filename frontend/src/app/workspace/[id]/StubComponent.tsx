"use client";
import { use } from "react";
export default function StubPage({ title, id }: { title: string; id: string }) {
  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-white mb-2">{title}</h1>
      <p className="text-sm text-gray-400 mb-6">Workspace ID: {id}</p>
      <div className="p-8 border border-[#1e1e2e] bg-[#12121a] rounded-xl text-center text-gray-400">
        Component placeholder ready for Phase integration.
      </div>
    </div>
  );
}
