"use client";
import { use } from "react";
import StubComponent from "../StubComponent";
export default function PipelinePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <StubComponent title="Live Pipeline Progress" id={id} />;
}
