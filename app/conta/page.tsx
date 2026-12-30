import { redirect } from "next/navigation";
import { me } from "@/lib/supabase";
import { createClient } from "@supabase/supabase-js";

const ESTADO: Record<string, string> = { in_stock: "Preparado", sent: "A caminho", activated: "Ativado: envia a amostra", at_lab: "Recebido no laboratório", analysing: "Em análise", ready: "Resultados prontos", insufficient: "Amostra insuficiente" };

async function apagar() {
  "use server";
  const { user } = await me();
  if (!user || !process.env.SUPABASE_SERVICE_ROLE_KEY) redirect("/conta?e=apagar");
  const admin = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.SUPABASE_SERVICE_ROLE_KEY!);
  await admin.auth.admin.deleteUser(user.id);
  redirect("/");
}
async function sair() { "use server"; const { s } = await me(); await s.auth.signOut(); redirect("/"); }
async function retirar() {
  "use server";
  const { s, user } = await me();
  if (user) await s.from("consents").update({ withdrawn_at: new Date().toISOString() }).eq("user_id", user.id).is("withdrawn_at", null);
  redirect("/conta?retirado=1");
}

export default async function Conta({ searchParams }: { searchParams: Promise<Record<string, string>> }) {
  const q = await searchParams;
  const { s, user } = await me();
  if (!user) redirect("/entrar?next=/conta");
  const { data: kits } = await s.from("kits").select("*, tests(name)").order("created_at", { ascending: false });
  const ready = (kits ?? []).filter((k) => k.status === "ready").map((k) => k.id);
  const { data: results } = ready.length ? await s.from("results").select("*").in("kit_id", ready) : { data: [] };
  const { data: names } = await s.from("markers").select("test_code,key,name");
  const { data: reports } = ready.length ? await s.from("reports").select("*").in("kit_id", ready) : { data: [] };
  const { data: admin } = await s.from("admins").select("user_id").maybeSingle();
  return (<>
    <h1>A minha conta</h1><p className="sm">{user.email}</p>
    {q.ativado && <div className="ok">Kit ativado. Segue as instruções do kit e envia a amostra.</div>}
    {q.retirado && <div className="ok">Consentimento retirado. Não vamos tratar novos dados de saúde.</div>}
    {q.e && <div className="err">Não foi possível apagar a conta agora. Escreve-nos e apagamos manualmente.</div>}
    {admin && <p><a className="btn lime" href="/admin">Painel admin</a></p>}
    <h2>Os meus kits</h2>
    {!kits?.length && <p>Ainda não tens kits. <a href="/ativar">Ativar um kit</a></p>}
    {kits?.map((k) => {
      const rs = (results ?? []).filter((r) => r.kit_id === k.id);
      const rep = (reports ?? []).find((r) => r.kit_id === k.id);
      return (<div className="card" key={k.id} style={{ marginBottom: 16 }}>
        <h3>{k.tests?.name} <span className="pill">{ESTADO[k.status]}</span></h3>
        <p className="sm">Código {k.kit_code}</p>
        {k.status === "insufficient" && <div className="err">A amostra não foi suficiente. Podemos enviar um novo kit (custo a confirmar).</div>}
        {rs.length > 0 && <table><thead><tr><th>Marcador</th><th>Valor</th><th>Referência</th><th></th></tr></thead><tbody>
          {rs.map((r) => <tr key={r.id}><td>{names?.find((n) => n.key === r.marker_key && n.test_code === k.test_code)?.name ?? r.marker_key}</td>
            <td>{r.value} {r.unit}</td><td>{r.ref_low ?? "–"} a {r.ref_high ?? "–"}</td><td className={`flag-${r.flag}`}>{r.flag}</td></tr>)}
        </tbody></table>}
        {rep?.action_text && <p>{rep.action_text}</p>}
        {rs.length > 0 && <div className="notice">Informação de saúde, não diagnóstico. Fala com o teu médico sobre estes valores.</div>}
      </div>);
    })}
    <h2>Dados e privacidade</h2>
    <form action={retirar} style={{ display: "inline" }}><button className="ghost btn" type="submit">Retirar consentimento</button></form>{" "}
    <form action={apagar} style={{ display: "inline" }}><button className="ghost btn" type="submit">Apagar a minha conta</button></form>{" "}
    <form action={sair} style={{ display: "inline" }}><button className="ghost btn" type="submit">Sair</button></form>
  </>);
}
