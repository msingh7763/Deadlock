"use client";
import { use } from "react";
import StubComponent from "../StubComponent";
export default function ReviewPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <StubComponent title="Human Review Queue" id={id} />;
}
