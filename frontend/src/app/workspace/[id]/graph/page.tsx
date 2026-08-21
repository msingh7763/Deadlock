"use client";
import { use } from "react";
import StubComponent from "../StubComponent";
export default function GraphPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <StubComponent title="Coordination Graph" id={id} />;
}
