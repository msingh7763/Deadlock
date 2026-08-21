"use client";
import { use } from "react";
import StubComponent from "../StubComponent";
export default function MismatchesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <StubComponent title="Mismatch Investigation" id={id} />;
}
