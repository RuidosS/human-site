import Link from "next/link";
import { notFound } from "next/navigation";
import { sb } from "@/lib/supabase";

export default async function Test({ params }: { params: Promise<{ code: string }> }) {
  const { code } = await params;
  const s = await sb();
  const { data: t } = await s.from("tests").select("*").eq("code", code).single();
  if (!t) notFound();
  const { data: markers } = await s.from("markers").select("*").eq("test_code", code).order("sort");
  return (<>
    <h1>{t.name}</h1><p>{t.tagline}</p>
    <div className="notice">Este teste dá informação, não diagnóstico. O relatório oficial vem assinado pelo laboratório.</div>
    <h2>O que medimos</h2>
    {markers?.length ? <ul>{markers.map((m) => <li key={m.id}>{m.name}</li>)}</ul> : <p className="sm">Lista de marcadores a confirmar com o laboratório.</p>}
    <p>{t.price_cents ? `${(t.price_cents / 100).toFixed(2)} €` : "Preço a definir"}</p>
    <Link className="btn lime" href={`/comprar/${t.code}`}>Comprar</Link>
  </>);
}
