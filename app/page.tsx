import Link from "next/link";
import { sb } from "@/lib/supabase";

export default async function Home() {
  const s = await sb();
  const { data: tests } = await s.from("tests").select("*").eq("active", true).order("sort");
  return (<>
    <h1>Sentes-te cansado? Vê o que o teu corpo diz.</h1>
    <p style={{ maxWidth: 560 }}>Colheita em casa, uma gota de sangue, resultados na tua conta. Começa pelo sintoma e diz-nos o que sentes.</p>
    <div className="notice">Informação de saúde, não diagnóstico. Os resultados são orientações para falares com o teu médico.</div>
    <h2 style={{ marginTop: 32 }}>Testes</h2>
    <div className="grid">{tests?.map((t) => (
      <div className="card" key={t.code}><h3>{t.name}</h3><p>{t.tagline}</p>
        <Link className="btn" href={`/testes/${t.code}`}>Ver teste</Link></div>))}
    </div>
    <p className="sm" style={{ marginTop: 24 }}>Entregas em Portugal continental. Madeira e Açores: em breve. Saúde sexual: em breve.</p>
  </>);
}
