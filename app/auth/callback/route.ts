import { NextResponse } from "next/server";
import { sb } from "@/lib/supabase";

export async function GET(req: Request) {
  const url = new URL(req.url);
  const code = url.searchParams.get("code");
  const next = url.searchParams.get("next") ?? "/conta";
  if (code) {
    const s = await sb();
    const { error } = await s.auth.exchangeCodeForSession(code);
    if (!error) return NextResponse.redirect(new URL(next.startsWith("/") ? next : "/conta", url.origin));
  }
  return NextResponse.redirect(new URL("/entrar?expirou=1", url.origin));
}
