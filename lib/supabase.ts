import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

export async function sb() {
  const store = await cookies();
  return createServerClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!, {
    cookies: {
      getAll: () => store.getAll(),
      setAll: (list) => { try { list.forEach(({ name, value, options }) => store.set(name, value, options)); } catch {} },
    },
  });
}
export async function me() {
  const s = await sb();
  const { data } = await s.auth.getUser();
  return { s, user: data.user };
}
export async function labStatus() {
  const s = await sb();
  const { data } = await s.from("settings").select("value").eq("key", "lab_status").single();
  return (data?.value ?? { closed: false }) as { closed: boolean; message?: string; resume_date?: string | null };
}
