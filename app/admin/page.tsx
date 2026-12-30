import { redirect } from "next/navigation";
import { revalidatePath } from "next/cache";
import { me } from "@/lib/supabase";

async function guard() {
  const { s, user } = await me();
  if (!user) redirect("/entrar?next=/admin");
  const { data } = await s.from("admins").select("user_id").maybeSingle();
  if (!data) redirect("/");
  return s;
}
async function labToggle(fd: FormData) {
  "use server"; const s = await guard();
  await s.from("settings").upsert({ key: "lab_status", value: { closed: fd.get("closed") === "on", message: String(fd.get("message")), resume_date: String(fd.get("resume")) || null } });
  revalidatePath("/", "layout");
}
async function criarKits(fd: FormData) {
  "use server"; const s = await guard();
  const codes = String(fd.get("codes")).split(/\s+/).map((c) => c.trim().toUpperCase()).filter(Boolean);
  if (codes.length) await s.from("kits").insert(codes.map((kit_code) => ({ kit_code, test_code: String(fd.get("test")) })));
  revalidatePath("/admin");
}
async function estado(fd: FormData) {
  "use server"; const s = await guard();
  await s.from("kits").update({ status: String(fd.get("status")) }).eq("id", String(fd.get("id")));
  revalidatePath("/admin");
}
async function resultados(fd: FormData) {
  "use server"; const s = await guard();
  const id = String(fd.get("id"));
  const rows = String(fd.get("rows")).split("\n").map((l) => l.split(",").map((x) => x.trim())).filter((r) => r.length >= 2 && r[0])
    .map(([marker_key, value, unit, lo, hi]) => ({ kit_id: id, marker_key, value: Number(value), unit: unit || null, ref_low: lo ? Number(lo) : null, ref_high: hi ? Number(hi) : null }));
  if (rows.length) await s.from("results").upsert(rows, { onConflict: "kit_id,marker_key" });
  await s.from("reports").upsert({ kit_id: id, action_text: String(fd.get("text")) });
  revalidatePath("/admin");
}
async function publicar(fd: FormData) {
  "use server"; const s = await guard();
  const id = String(fd.get("id"));
  await s.from("reports").upsert({ kit_id: id, published: true, published_at: new Date().toISOString() }, { onConflict: "kit_id" });
  await s.from("kits").update({ status: "ready" }).eq("id", id);
  revalidatePath("/admin");
}

export default async function Admin() {
  const s = await guard();
  const { data: lab } = await s.from("settings").select("value").eq("key", "lab_status").single();
  const { data: tests } = await s.from("tests").select("code,name").order("sort");
  const { data: kits } = await s.from("kits").select("*").order("created_at", { ascending: false }).limit(100);
  const { data: orders } = await s.from("orders").select("*").order("created_at", { ascending: false }).limit(50);
  const v = lab?.value as any;
  return (<>
    <h1>Admin</h1>
    <h2>Laboratório</h2>
    <form action={labToggle} className="card">
      <label style={{ display: "flex", gap: 8 }}><input type="checkbox" name="closed" defaultChecked={v?.closed} style={{ width: 24, minHeight: 24 }} /> Laboratório fechado (bloqueia ativações)</label>
      <label htmlFor="message">Mensagem</label><input id="message" name="message" defaultValue={v?.message} />
      <label htmlFor="resume">Data de regresso</label><input id="resume" name="resume" defaultValue={v?.resume_date ?? ""} placeholder="4 de janeiro de 2027" />
      <p><button type="submit">Guardar</button></p>
    </form>
    <h2>Criar kits</h2>
    <form action={criarKits} className="card">
      <label htmlFor="test">Teste</label><select id="test" name="test">{tests?.map((t) => <option key={t.code} value={t.code}>{t.name}</option>)}</select>
      <label htmlFor="codes">Códigos (um por linha)</label><textarea id="codes" name="codes" rows={4} />
      <p><button type="submit">Criar</button></p>
    </form>
    <h2>Encomendas</h2>
    <table><thead><tr><th>Data</th><th>Teste</th><th>Estado</th><th>Morada</th></tr></thead><tbody>
      {orders?.map((o) => <tr key={o.id}><td>{o.created_at.slice(0, 10)}</td><td>{o.test_code}</td><td>{o.status}</td><td>{o.ship_name}, {o.ship_address}, {o.ship_postal} {o.ship_city}</td></tr>)}
    </tbody></table>
    <h2>Kits</h2>
    {kits?.map((k) => (<div className="card" key={k.id} style={{ marginBottom: 12 }}>
      <b>{k.kit_code}</b> · {k.test_code} · <span className="pill">{k.status}</span> {k.user_id ? "· ativado" : ""}
      <form action={estado} style={{ marginTop: 8 }}><input type="hidden" name="id" value={k.id} />
        <select name="status" defaultValue={k.status} style={{ width: "auto" }}>{["in_stock", "sent", "activated", "at_lab", "analysing", "insufficient"].map((x) => <option key={x}>{x}</option>)}</select>{" "}
        <button type="submit">Mudar estado</button></form>
      {k.user_id && <form action={resultados} style={{ marginTop: 8 }}><input type="hidden" name="id" value={k.id} />
        <label htmlFor={`r${k.id}`}>Resultados (chave,valor,unidade,min,max)</label><textarea id={`r${k.id}`} name="rows" rows={4} />
        <label htmlFor={`t${k.id}`}>Texto de ação</label><textarea id={`t${k.id}`} name="text" rows={3} />
        <p><button type="submit">Guardar rascunho</button></p></form>}
      {k.user_id && <form action={publicar}><input type="hidden" name="id" value={k.id} /><button className="btn lime" type="submit">Publicar resultados</button></form>}
    </div>))}
  </>);
}
