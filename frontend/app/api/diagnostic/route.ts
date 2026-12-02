import { NextResponse } from "next/server";

export async function POST() {
  return NextResponse.json(
    { error: "Endpoint desativado conforme especificação D1. Utilize /api/checkup." },
    { status: 410 }
  );
}

export async function GET() {
  return NextResponse.json(
    { error: "Endpoint desativado conforme especificação D1. Utilize /api/checkup." },
    { status: 410 }
  );
}
