import { headers } from "next/headers";
import { sb } from "@/lib/supabase";

async function enviar(fd: FormData) {
  "use server";
  const h = await headers();
  const origin = h.get("origin") ?? `https://${h.get("host")}`;
  const s = await sb();
  const next = String(fd.get("next") || "/conta");
  const { error } = await s.auth.signInWithOtp({ email: String(fd.get("email")), options: { emailRedirectTo: `${origin}/auth/callback?next=${encodeURIComponent(next)}` } });
  const { redirect } = await import("next/navigation");
  redirect(error ? `/entrar?erro=1` : `/entrar?enviado=1`);
}

export default async function Entrar({ searchParams }: { searchParams: Promise<Record<string, string>> }) {
  const q = await searchParams;
  return (<div style={{ maxWidth: 420 }}>
    <h1>Entrar</h1>
    {q.enviado ? <div className="ok">Enviámos um link para o teu email. Abre-o neste dispositivo. Se não chegar em 2 minutos, vê o spam.</div> : null}
    {q.erro ? <div className="err">Não conseguimos enviar o link. Confirma o email e tenta outra vez.</div> : null}
    {q.expirou ? <div className="err">O link expirou. Pede um novo abaixo.</div> : null}
    <form action={enviar}>
      <input type="hidden" name="next" value={q.next ?? "/conta"} />
      <label htmlFor="email">Email</label><input id="email" name="email" type="email" required autoComplete="email" />
      <p className="sm">Sem palavra-passe: enviamos-te um link de acesso.</p>
      <button type="submit">Enviar link</button>
    </form>
  </div>);
}
