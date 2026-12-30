import Stripe from "stripe";
import { createClient } from "@supabase/supabase-js";

export async function POST(req: Request) {
  const key = process.env.STRIPE_SECRET_KEY, wh = process.env.STRIPE_WEBHOOK_SECRET, sr = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!key || !wh || !sr) return new Response("not configured", { status: 503 });
  const stripe = new Stripe(key);
  let event: Stripe.Event;
  try { event = stripe.webhooks.constructEvent(await req.text(), req.headers.get("stripe-signature")!, wh); }
  catch { return new Response("bad signature", { status: 400 }); }
  if (event.type === "checkout.session.completed" || event.type === "checkout.session.async_payment_succeeded") {
    const session = event.data.object as Stripe.Checkout.Session;
    if (session.payment_status === "paid") {
      const db = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, sr);
      await db.from("orders").update({ status: "paid" }).eq("id", session.metadata?.order_id);
    }
  }
  return new Response("ok");
}
