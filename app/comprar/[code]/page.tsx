import { redirect, notFound } from "next/navigation";
import { headers } from "next/headers";
import Stripe from "stripe";
import { me } from "@/lib/supabase";

async function pagar(fd: FormData) {
  "use server";
  const { s, user } = await me();
  const code = String(fd.get("code"));
  if (!user) redirect(`/entrar?next=/comprar/${code}`);
  const { data: t } = await s.from("tests").select("*").eq("code", code).single();
  if (!t?.price_cents) redirect(`/comprar/${code}?e=preco`);
  if (String(fd.get("postal")).trim().startsWith("9")) redirect(`/comprar/${code}?e=ilhas`);
  if (!process.env.STRIPE_SECRET_KEY) redirect(`/comprar/${code}?e=stripe`);
  const { data: order } = await s.from("orders").insert({
    user_id: user.id, test_code: code, amount_cents: t.price_cents, status: "pending",
    ship_name: String(fd.get("name")), ship_address: String(fd.get("address")), ship_postal: String(fd.get("postal")),
    ship_city: String(fd.get("city")), phone: String(fd.get("phone")), subscription_6m: fd.get("sub") === "on",
  }).select().single();
  const h = await headers(); const origin = h.get("origin") ?? `https://${h.get("host")}`;
  const stripe = new Stripe(process.env.STRIPE_SECRET_KEY);
  const session = await stripe.checkout.sessions.create({
    mode: "payment", currency: "eur", customer_email: user.email!,
    payment_method_types: ["card", "mb_way", "multibanco", "paypal"] as any,
    line_items: [{ quantity: 1, price_data: { currency: "eur", unit_amount: t.price_cents, product_data: { name: `human. ${t.name}` } } }],
    metadata: { order_id: order!.id },
    success_url: `${origin}/conta?pago=1`, cancel_url: `${origin}/comprar/${code}?e=cancelado`,
  });
  await s.from("orders").update({ stripe_session_id: session.id }).eq("id", order!.id);
  redirect(session.url!);
}

const E: Record<string, string> = { ilhas: "Infelizmente ainda não entregamos na Madeira nem nos Açores.", preco: "Este teste ainda não tem preço definido.", stripe: "Os pagamentos ainda estão em preparação. Volta em breve.", cancelado: "O pagamento foi cancelado. Não cobrámos nada." };

export default async function Comprar({ params, searchParams }: { params: Promise<{ code: string }>; searchParams: Promise<Record<string, string>> }) {
  const { code } = await params; const q = await searchParams;
  const { s } = await me();
  const { data: t } = await s.from("tests").select("*").eq("code", code).single();
  if (!t) notFound();
  return (<div style={{ maxWidth: 480 }}>
    <h1>Comprar {t.name}</h1>
    {q.e && <div className="err">{E[q.e]}</div>}
    <p className="sm">Podes pagar com cartão, MB WAY, Multibanco ou PayPal.</p>
    <form action={pagar}><input type="hidden" name="code" value={code} />
      <label htmlFor="name">Nome</label><input id="name" name="name" required />
      <label htmlFor="address">Morada</label><input id="address" name="address" required />
      <label htmlFor="postal">Código postal</label><input id="postal" name="postal" pattern="\d{4}-\d{3}" placeholder="1000-001" required />
      <label htmlFor="city">Cidade</label><input id="city" name="city" required />
      <label htmlFor="phone">Telemóvel</label><input id="phone" name="phone" type="tel" required />
      <label style={{ display: "flex", gap: 8, fontWeight: 400 }}><input type="checkbox" name="sub" style={{ width: 24, minHeight: 24 }} /><span>Quero repetir o teste ao fim de 6 meses (10% de desconto, cancelas quando quiseres).</span></label>
      <p className="sm">Direito de livre resolução de 14 dias só para kits fechados. Ver <a href="/legal">termos</a>.</p>
      <button type="submit">Pagar</button>
    </form>
  </div>);
}
