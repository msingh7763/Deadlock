"use client";
import { use } from "react";
import StubComponent from "../StubComponent";
export default function InterventionsPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <StubComponent title="Minimum Information Interventions" id={id} />;
}
