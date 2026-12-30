import Link from "next/link";
import { redirect } from "next/navigation";
import { me, labStatus } from "@/lib/supabase";

async function ativar(fd: FormData) {
  "use server";
  const { s, user } = await me();
  if (!user) redirect("/entrar?next=/ativar");
  if (!fd.get("consent")) redirect("/ativar?e=consent");
  const { data } = await s.rpc("activate_kit", {
    p_code: String(fd.get("code")), p_first: String(fd.get("first")), p_last: String(fd.get("last")),
    p_age: Number(fd.get("age")), p_sex: String(fd.get("sex")), p_test: String(fd.get("test")),
  });
  if (data === "ok") {
    await s.from("consents").insert([{ user_id: user.id, type: "saude" }, { user_id: user.id, type: "termos" }]);
    redirect("/conta?ativado=1");
  }
  redirect(`/ativar?e=${data ?? "erro"}`);
}

const ERROS: Record<string, string> = {
  invalid_code: "Este código não existe. Confirma as letras e números que estão no tubo.",
  already_used: "Este código já foi ativado.",
  wrong_test: "O teste escolhido não corresponde a este kit.",
  lab_closed: "O laboratório está fechado e não aceita ativações agora. Guarda o kit, volta quando reabrir.",
  consent: "Precisamos do teu consentimento para tratar os teus dados de saúde.",
  erro: "Algo correu mal. Tenta outra vez.",
};

export default async function Ativar({ searchParams }: { searchParams: Promise<Record<string, string>> }) {
  const q = await searchParams;
  const { user } = await me();
  const lab = await labStatus();
  const { sb } = await import("@/lib/supabase");
  const { data: tests } = await (await sb()).from("tests").select("code,name").eq("active", true).order("sort");
  if (!user) return (<div><h1>Ativar kit</h1><p>Primeiro entra com o teu email.</p><Link className="btn" href="/entrar?next=/ativar">Entrar</Link></div>);
  return (<div style={{ maxWidth: 480 }}>
    <h1>Ativar kit</h1>
    {lab.closed && <div className="err">{lab.message}{lab.resume_date ? ` Retomamos a ${lab.resume_date}.` : ""}</div>}
    {q.e && <div className="err">{ERROS[q.e] ?? ERROS.erro}</div>}
    <form action={ativar}>
      <label htmlFor="first">Nome</label><input id="first" name="first" required />
      <label htmlFor="last">Apelido</label><input id="last" name="last" required />
      <label htmlFor="age">Idade</label><input id="age" name="age" type="number" min={18} max={120} required />
      <label htmlFor="sex">Sexo</label>
      <select id="sex" name="sex" required><option value="feminino">Feminino</option><option value="masculino">Masculino</option></select>
      <label htmlFor="code">Código do kit</label><input id="code" name="code" required autoCapitalize="characters" />
      <label htmlFor="test">Teste</label>
      <select id="test" name="test" required>{tests?.map((t) => <option key={t.code} value={t.code}>{t.name}</option>)}</select>
      <label style={{ display: "flex", gap: 8, fontWeight: 400 }}><input type="checkbox" name="consent" style={{ width: 24, minHeight: 24 }} />
        <span>Autorizo o tratamento dos meus dados de saúde para realizar a análise e mostrar-me os resultados, e aceito os <Link href="/legal">termos</Link>. Posso retirar o consentimento na minha conta.</span></label>
      <p className="sm">Tens de ter 18 anos ou mais.</p>
      <button type="submit" disabled={lab.closed}>Ativar</button>
    </form>
  </div>);
}
